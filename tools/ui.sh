#!/data/data/com.termux/files/usr/bin/bash
# ui.sh — керування цим самим телефоном через adb (Termux, без root)
# Використання:
#   ui.sh connect 41235        # порт з екрана «Бездротове налагодження»
#   ui.sh dump                 # показати все, що видно на екрані: текст + координати
#   ui.sh tap "Veröffentlichen"  # натиснути елемент за текстом (підрядок)
#   ui.sh tapxy 540 1700       # натиснути за координатами
#   ui.sh text "hello world"   # ввести ASCII-текст у фокус
#   ui.sh key BACK|HOME|ENTER
#   ui.sh swipe 540 1600 540 600
#   ui.sh shot                 # скріншот у ~/shots/
#   ui.sh open com.zhiliaoapp.musically   # відкрити застосунок
set -uo pipefail
ADB="${ADB:-adb}"
PORTFILE="$HOME/.adb_port"

die(){ echo "✗ $*" >&2; exit 1; }

ensure(){
  command -v "$ADB" >/dev/null 2>&1 || die "нема adb: pkg install android-tools"
  local port="${1:-$(cat "$PORTFILE" 2>/dev/null || true)}"
  [ -n "$port" ] || die "спочатку: ui.sh connect <порт>"
  if ! $ADB devices | grep -q ":$port"; then
    $ADB connect "127.0.0.1:$port" >/dev/null 2>&1 || true
  fi
  $ADB devices | grep -q ":$port" || die "нема з'єднання на порту $port — увімкни «Бездротове налагодження» і візьми новий порт"
}

case "${1:-}" in
  connect)
    [ -n "${2:-}" ] || die "ui.sh connect <порт>"
    echo "$2" > "$PORTFILE"
    $ADB connect "127.0.0.1:$2"
    $ADB devices
    ;;
  pair)
    [ -n "${3:-}" ] || die "ui.sh pair <порт_спарювання> <6-значний_код>"
    $ADB pair "127.0.0.1:$2" "$3"
    ;;
  dump)
    ensure "${2:-}"
    $ADB shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 || die "uiautomator не дав дамп (екран заблокований?)"
    $ADB shell cat /sdcard/ui.xml > "$HOME/.ui.xml"
    python3 - "$HOME/.ui.xml" <<'PY'
import re,sys
x=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
for m in re.finditer(r'<node[^>]*>',x):
    tag=m.group(0)
    def g(k):
        mm=re.search(k+r'="([^"]*)"',tag); return mm.group(1) if mm else ''
    t=g('text') or g('content-desc')
    b=g('bounds')
    if not t or not b: continue
    xy=re.findall(r'-?\d+',b)
    if len(xy)<4: continue
    cx=(int(xy[0])+int(xy[2]))//2; cy=(int(xy[1])+int(xy[3]))//2
    clickable='✓' if g('clickable')=='true' else ' '
    print(f"{clickable} {t[:60]:<60} @ {cx},{cy}")
PY
    ;;
  tap)
    ensure
    [ -n "${2:-}" ] || die "ui.sh tap \"текст\""
    $ADB shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1
    $ADB shell cat /sdcard/ui.xml > "$HOME/.ui.xml"
    coords=$(python3 - "$HOME/.ui.xml" "$2" <<'PY'
import re,sys
x=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
needle=sys.argv[2].lower()
best=None
for m in re.finditer(r'<node[^>]*>',x):
    tag=m.group(0)
    def g(k):
        mm=re.search(k+r'="([^"]*)"',tag); return mm.group(1) if mm else ''
    t=(g('text') or g('content-desc'))
    b=g('bounds')
    if not t or needle not in t.lower() or not b: continue
    xy=re.findall(r'-?\d+',b)
    if len(xy)<4: continue
    cx=(int(xy[0])+int(xy[2]))//2; cy=(int(xy[1])+int(xy[3]))//2
    best=f"{cx} {cy}"; break
print(best or '')
PY
)
    [ -n "$coords" ] || die "не знайшов «$2» на екрані (запусти ui.sh dump)"
    set -- $coords
    echo "→ tap $1,$2"
    $ADB shell input tap "$1" "$2"
    ;;
  tapxy) ensure; $ADB shell input tap "$2" "$3" ;;
  text)  ensure; $ADB shell input text "$(printf '%s' "$2" | sed 's/ /%%s/g')" ;;
  key)   ensure; $ADB shell input keyevent "KEYCODE_${2:-BACK}" ;;
  swipe) ensure; $ADB shell input swipe "$2" "$3" "$4" "$5" "${6:-300}" ;;
  open)  ensure; $ADB shell monkey -p "$2" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1 && echo "→ $2" ;;
  shot)
    ensure
    mkdir -p "$HOME/shots"
    f="$HOME/shots/$(date +%H%M%S).png"
    $ADB shell screencap -p /sdcard/s.png && $ADB pull /sdcard/s.png "$f" >/dev/null && echo "$f"
    ;;
  wake) ensure; $ADB shell input keyevent KEYCODE_WAKEUP; $ADB shell input keyevent KEYCODE_MENU ;;
  *) sed -n '2,14p' "$0" ;;
esac
