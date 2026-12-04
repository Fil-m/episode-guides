# -*- coding: utf-8 -*-
"""Додає 12 нових постів (6 STF + 6 DW) у posts.json і копіює картинки."""
import json
import os
import shutil

SITE = '/root/episode-guides'
IMG = f'{SITE}/img'

STF = [
    dict(slug='friends-thanksgiving', src='friends', title='Every Friends Thanksgiving episode',
         kicker='Friends', hook='Every Friends Thanksgiving episode — all 9 classics in order.',
         arc='The Thanksgiving collection', big='9', listed=9,
         seasons=[['S1', '9'], ['S3', '9'], ['S4', '8'], ['S5', '8'], ['S6', '9'], ['S7', '8'],
                  ['S8', '9'], ['S9', '8'], ['S10', '8']],
         caption='Every Friends Thanksgiving episode — all 9 classics in order. No season 2 filler, because there is none. Save this for the holiday binge.\n\n#friends #thanksgiving #episodeguide #watchlist #sitcom'),
    dict(slug='community-paintball', src='community', title='Every Community paintball and war episode',
         kicker='Community', hook='Every paintball and war episode — 6 pure action classics.',
         arc='The Paintball & War saga', big='6', listed=6,
         seasons=[['S1', '23'], ['S2', '23, 24'], ['S3', '14'], ['S5', '5'], ['S6', '11']],
         caption='Every Community paintball and war episode — 6 pure action classics, zero campus drama.\n\n#community #paintball #episodeguide #watchlist #sitcom'),
    dict(slug='bobs-burgers-halloween', src='bobs-burgers', title="Every Bob's Burgers Halloween episode",
         kicker="Bob's Burgers", hook="Every Bob's Burgers Halloween episode — 11 spooky classics in order.",
         arc='The Halloween marathon', big='11', listed=11,
         seasons=[['S3', '2'], ['S4', '2'], ['S5', '2'], ['S6', '3'], ['S7', '3'], ['S8', '3'],
                  ['S9', '4'], ['S10', '4'], ['S11', '4'], ['S12', '3'], ['S13', '6']],
         caption="Every Bob's Burgers Halloween episode — 11 spooky classics in order. Save it for October.\n\n#bobsburgers #halloween #episodeguide #watchlist #animation"),
    dict(slug='supernatural-trickster', src='supernatural', title='Every Trickster and Gabriel episode in Supernatural',
         kicker='Supernatural', hook='Every Trickster & Gabriel episode — 11 chaotic masterpieces.',
         arc='The Trickster (Gabriel) arc', big='11', listed=11,
         seasons=[['S2', '15'], ['S3', '11'], ['S5', '8, 19'], ['S9', '18'], ['S13', '13, 17, 18, 20, 21, 22']],
         caption='Every Trickster and Gabriel episode in Supernatural — 11 chaotic masterpieces, from Tall Tales to his last stand.\n\n#supernatural #gabriel #trickster #episodeguide #watchlist'),
    dict(slug='black-mirror-cookie', src='black-mirror', title='The Black Mirror Cookie universe',
         kicker='Black Mirror', hook='The "Cookie" universe — 6 episodes, one dark tech.',
         arc='The Consciousness-Copy timeline', big='6', listed=6,
         seasons=[['2014', 'White Christmas (special)'], ['S3', '4  San Junipero'], ['S4', '1  USS Callister'],
                  ['S4', '6  Black Museum'], ['S5', '3  Rachel, Jack & Ashley Too'], ['S7', '6  Into Infinity']],
         caption='The Black Mirror Cookie universe — 6 episodes connected by one idea: copying a human mind. Watch in this order.\n\n#blackmirror #scifi #episodeguide #watchlist #netflix'),
    dict(slug='modern-family-clive', src='modern-family', title='Clive Bixby and Juliana: every Valentine episode',
         kicker='Modern Family', hook="Clive Bixby & Juliana — all 5 Valentine's episodes.",
         arc='The Clive Bixby & Juliana saga', big='5', listed=5,
         seasons=[['S1', '15'], ['S2', '14'], ['S4', '15'], ['S6', '14'], ['S8', '12']],
         caption="Phil and Claire as Clive Bixby and Juliana — all 5 Valentine's episodes. The funniest running gag in Modern Family.\n\n#modernfamily #valentines #episodeguide #watchlist #sitcom"),
]

DW = [
    dict(slug='dw-angels', title='Every Weeping Angels episode in Doctor Who',
         kicker='Doctor Who', hook='Every Weeping Angels episode — 9 horror classics in order.',
         arc='The Weeping Angels saga', big='9', listed=9,
         seasons=[['S3', '10  Blink'], ['S5', '4, 5'], ['S6', '11  (cameo)'], ['S7', '5'], ['S13', '1, 3, 4, 5']],
         caption="Doctor Who: every Weeping Angel episode — 9 in order. Blink, the Byzantium two-parter, the Flux return. Save this before your rewatch.\n\n#doctorwho #weepingangels #blink #bbcdoctorwho #watchlist"),
    dict(slug='dw-missy', title="Missy's entire arc in Doctor Who",
         kicker='Doctor Who', hook="Missy's entire arc — 15 episodes, from cameo to the fall.",
         arc='The Missy timeline', big='15', listed=15,
         seasons=[['S8', '1, 2, 6, 9, 10, 11, 12'], ['S9', '1, 2'], ['S10', '5, 6, 8, 9, 11, 12']],
         caption="Missy's whole arc in 15 episodes — from the Deep Breath cameo to the Doctor Falls.\n\n#doctorwho #missy #themaster #bbcdoctorwho #watchlist"),
    dict(slug='dw-jack', title='Captain Jack Harkness: every Doctor Who appearance',
         kicker='Doctor Who', hook='Captain Jack Harkness — all 13 appearances in order.',
         arc='Captain Jack Harkness arc', big='13', listed=13,
         seasons=[['S1', '9, 10, 11, 12, 13'], ['S3', '11, 12, 13'], ['S4', '12, 13'],
                  ['S12', '5  Fugitive of the Judoon'], ['SP', 'End of Time, part 2 (cameo)'],
                  ['SP', 'Revolution of the Daleks']],
         caption='Captain Jack Harkness, all 13 appearances in order — from The Empty Child to Revolution of the Daleks.\n\n#doctorwho #captainjack #torchwood #bbcdoctorwho #watchlist'),
    dict(slug='dw-badwolf', title='The Bad Wolf mystery in Doctor Who',
         kicker='Doctor Who', hook='The Bad Wolf mystery — 11 episodes that solve the clue.',
         arc='The Bad Wolf arc', big='11', listed=11,
         seasons=[['S1', '1, 2, 3, 7, 11, 12, 13'], ['S4', '1, 11, 12, 13']],
         caption='The Bad Wolf mystery: 11 episodes that hide the clue and then solve it.\n\n#doctorwho #badwolf #rose #bbcdoctorwho #watchlist'),
    dict(slug='dw-timewar', title='The Time War and the fall of Gallifrey',
         kicker='Doctor Who', hook='The Time War & the fall of Gallifrey — 9 lore episodes.',
         arc='The Time War & Gallifrey saga', big='9', listed=9,
         seasons=[['S1', '6  Dalek'], ['SP', 'End of Time, parts 1 & 2'], ['SP', 'Night of the Doctor (mini)'],
                  ['SP', 'Day of the Doctor'], ['SP', 'Time of the Doctor'], ['S9', '11, 12'],
                  ['S12', '10  The Timeless Children']],
         caption='The Time War and the fall of Gallifrey — 9 episodes of core lore, in order.\n\n#doctorwho #gallifrey #timewar #bbcdoctorwho #watchlist'),
    dict(slug='dw-silence', title='The Silence and Trenzalore mystery',
         kicker='Doctor Who', hook='The Silence & Trenzalore — 11 episodes that solve the puzzle.',
         arc='The Cracks in Time & The Silence', big='11', listed=11,
         seasons=[['S5', '1, 5, 12, 13'], ['S6', '1, 2, 7, 8, 13'], ['S7', '13'], ['SP', 'The Time of the Doctor']],
         caption="The Silence and Trenzalore — 11 episodes that solve the 11th Doctor's whole arc.\n\n#doctorwho #thesilence #trenzalore #bbcdoctorwho #watchlist"),
]


def add_source(post, folder):
    for i in (1, 2, 3):
        src = f"{folder}/{post.get('src') or post['slug']}-{i}.jpg"
        dst = f"{IMG}/{post['slug']}-{i}.jpg"
        shutil.copyfile(src, dst)
        post[f'img{i}'] = f"img/{post['slug']}-{i}.jpg"
    post['caption_safe'] = post['caption']
    post['shots'] = 3
    return post


def main():
    os.makedirs(IMG, exist_ok=True)
    posts = json.load(open(f'{SITE}/posts.json'))
    have = {p['slug'] for p in posts}
    new = []
    for p in STF:
        if p['slug'] not in have:
            new.append(add_source(dict(p), '/root/series_cards/out_filler'))
    for p in DW:
        if p['slug'] not in have:
            new.append(add_source(dict(p), '/root/series_cards/out_dw'))
    # у наявних постів добити title з hook, якщо не було
    for p in posts:
        if not p.get('title'):
            p['title'] = p.get('hook', '').rstrip('.')
        if not p.get('shots'):
            p['shots'] = 2
    allp = new + posts
    json.dump(allp, open(f'{SITE}/posts.json', 'w'), ensure_ascii=False, indent=1)
    print('додано', len(new), 'усього', len(allp))


if __name__ == '__main__':
    main()
