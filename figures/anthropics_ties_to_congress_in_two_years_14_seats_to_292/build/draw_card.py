"""draw_card.py [OUT.png] : the card, two fields of one square a seat, every square from tables/. The same tables always give the same picture."""
import csv, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
W, L, R = 3000, 110, 2890
PAPER, INK, SEC, RUST, LIGHT, GRAY = '#faf9f5', '#141413', '#4a4843', '#9a3e20', '#dba443', '#d3cec1'
COLS, PITCH, SQ = 24, 54, 45


@lru_cache(None)
def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def table(n):
    return list(csv.DictReader(open(ROOT/'tables'/n, encoding='utf8'), delimiter='\t'))


def main(out):
    new, old = table('all_535_seats.tsv'), table('the_congress_of_january_2025.tsv')
    im = Image.new('RGB', (W, 3400), PAPER)
    d = ImageDraw.Draw(im)
    ties = [sum(r['tie'] == 'yes' for r in t) for t in (old, new)]
    solo = sum(r['only_through_one_person'] == 'yes' for r in new)
    y = 92
    f = font(196, 600, True)
    d.text((L-6, y), 'Anthropic\u2019s ties to Congress', font=f, fill=INK)
    y += 204
    a = 'in two years: '
    d.text((L-6, y), a, font=f, fill=INK)
    d.text((L-6+d.textlength(a, font=f), y), f'{ties[0]} seats to {ties[1]}', font=f, fill=RUST)
    y += 262
    for s in ('One square is one seat. Colored: at least one of three ties. Money from people who',
              'list Anthropic as their employer, money from its PAC, or a former aide on its side.'):
        d.text((L, y), s, font=font(66, 450), fill=SEC)
        y += 86
    top = y+66
    ends = []
    for x, rows, n, head in ((L, old, ties[0], 'January 2025'), (R-COLS*PITCH+PITCH-SQ, new, ties[1], 'The new Congress')):
        y = top
        d.text((x, y), head, font=font(84, 650), fill=INK)
        y += 112
        for name, side in (('Democrats', False), ('Republicans', True)):
            g = [r for r in rows if (r['party'] == 'R') == side]
            k = {'yes': 0, 'one': 1, 'no': 2}
            g = sorted(k['one' if r.get('only_through_one_person') == 'yes' else r['tie']] for r in g)
            t = sum(v < 2 for v in g)
            b, m = font(112, 600, True), font(66, 550)
            d.text((x-3, y+112), str(t), font=b, fill=RUST if t else INK, anchor='ls')
            d.text((x+d.textlength(str(t), font=b)+22, y+112), f'of {len(g)} {name}', font=m, fill=INK, anchor='ls')
            y += 146
            for i, v in enumerate(g):
                a, c = x+i % COLS*PITCH, y+i//COLS*PITCH
                d.rectangle((a, c, a+SQ-1, c+SQ-1), fill=(RUST, LIGHT, GRAY)[v])
            y += -(-len(g)//COLS)*PITCH+22
        ends.append(y)
    y = max(ends)+34
    d.rectangle((L, y+8, L+SQ-1, y+8+SQ-1), fill=LIGHT)
    d.text((L+66, y), f'{solo} seats where one person\u2019s gifts of a single day are the only tie.', font=font(66, 550), fill=INK)
    y += 104
    for s in ('A tie is contact, not a vote. The people\u2019s gifts are their own money.',
              'Two independents count with the Democrats. Two seats were empty on January 3, 2025.',
              'Counted through November 23, 2026. Sources: FEC, lobbying reports, Anthropic.'):
        d.text((L, y), s, font=font(64, 450), fill=SEC)
        assert L+d.textlength(s, font=font(64, 450)) <= R, s
        y += 84
    im = im.crop((0, 0, W, y+60))
    im.save(out)
    print(im.size, ties, solo)
    return im


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT/'CARD.png')
