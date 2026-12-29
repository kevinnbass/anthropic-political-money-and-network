"""Generate README context from the same source rows as the card."""
from collections import Counter
from xml.sax.saxutils import escape
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import draw_card as d

def supplement():
    groups=[]
    for r in d.bills:
        for k in r['technet_source'].split(', '):
            rows=[e for e in d.selected(r) if e['source']==k]
            labels=Counter(e['position'] for e in rows)
            tag=r['bill']+(' · '+rows[0]['period'].split(',')[0] if r==d.C else '')
            groups.append((tag,k,labels))
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1310" height="365" viewBox="0 0 1310 365">',
         '<rect width="1310" height="365" fill="#faf9f5"/>',
         '<g font-family="Inter, sans-serif" font-size="24" fill="#141413">']
    colors={'Support':'#2f6b4a','Opposition':'#9a3e20','Oppose Unless Amended':'#d98666','neutral':'#bbb6ac'}
    mapping={'support':'Support','proponent':'Support','opponent':'Opposition','oppose':'Opposition','opposition':'Opposition','No Position On Merits':'neutral'}
    for i,(group,key,counts) in enumerate(groups):
        y=42+56*i
        svg.append(f'<text x="17" y="{y}" font-weight="600">{escape(group)}</text>')
        values={mapping.get(k,mapping.get(k.lower(),k)):v for k,v in counts.items()}
        total=sum(counts.values())
        assert set(values)<=colors.keys() and sum(values.values())==total
        left=264
        done=0
        for label,color in colors.items():
            done+=values.get(label,0)
            right=264+round(340*done/total)
            if right>left:svg.append(f'<rect x="{left}" y="{y-20}" width="{right-left}" height="21" fill="{color}"/>')
            left=right
        terms={mapping.get(k,mapping.get(k.lower(),k)):k.lower() for k in counts}
        labels=' · '.join(str(values[k])+' '+terms[k] for k in colors if k in terms)
        svg.append(f'<text x="630" y="{y}" font-size="21">{escape(labels)} ({key})</text>')
    svg+=['</g>','</svg>']
    return '\n'.join(svg)+'\n'

def lists():
    lines=[]
    for r in (d.A,d.D):
        lines.append('**'+r['bill']+'** ('+r['anthropic_source']+')\n')
        for st in dict.fromkeys(e['position'] for e in d.selected(r)):
            orgs=[e['organization'] for e in d.selected(r) if e['position']==st]
            lines.append(f'- **{st} ({len(orgs)})** — '+' · '.join(orgs))
        lines.append('')
    return '\n'.join(lines)

if __name__=='__main__':
    (d.T/'counts.svg').write_text(supplement())
    print(lists())
