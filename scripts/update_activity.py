#!/usr/bin/env python3
"""Generate GitHub profile art from the official contribution-calendar API.
Only aggregate daily contribution counts and levels are published. No PAT needed.
"""
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
import argparse
import json
import math
import os
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    'light': dict(bg='#f8f7fd', panel='#ffffff', border='#ddd9ee', text='#252338', muted='#625c75', accent='#7855b4', mint='#287b69', grid='#e9e5f0', dots=['#e9e6ef','#d7d0f0','#b8a8e1','#987ccf','#7351ad'], cat='#9a77d1', catlight='#e7d8fa', laptop='#d8f0e9', shadow='#ddd6f0'),
    'dark': dict(bg='#14151e', panel='#1c1e2a', border='#303143', text='#edeaf8', muted='#b0a9c5', accent='#c6a9ff', mint='#8bd7bf', grid='#303141', dots=['#252735','#3f365c','#5c487e','#896abd','#c1a6f1'], cat='#b391e6', catlight='#e5d6fa', laptop='#29463f', shadow='#242333'),
}
LEVELS = {'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
FONT = 'system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif'


def svg_start(w, h, title, description, t):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>
<style>text{{font-family:{FONT};}} .spark{{animation:sparkle 4s ease-in-out infinite;transform-box:fill-box;transform-origin:center;}} .blink{{animation:blink 6s linear infinite;transform-box:fill-box;transform-origin:center;}} @keyframes sparkle{{0%,100%{{opacity:.45;transform:scale(.8)}}50%{{opacity:1;transform:scale(1.12)}}}} @keyframes blink{{0%,44%,48%,100%{{transform:scaleY(1)}}46%{{transform:scaleY(.12)}}}} @media(prefers-reduced-motion:reduce){{.spark,.blink{{animation:none}}}}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="17" fill="{t['bg']}" stroke="{t['border']}"/>
'''


def text(x,y,value,size,t,fill='text',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{t[fill]}">{escape(str(value))}</text>'


def rect(x,y,w,h,fill,rx=0,stroke=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>'


def star(x,y,r,fill,delay=0):
    return f'<g class="spark" style="animation-delay:{delay}s"><path d="M{x} {y-r} Q{x+2} {y-2} {x+r} {y} Q{x+2} {y+2} {x} {y+r} Q{x-2} {y+2} {x-r} {y} Q{x-2} {y-2} {x} {y-r}Z" fill="{fill}"/></g>'


def header(t):
    s=[svg_start(800,216,'Mohammad Fallah — Software Developer','A little pixel cat at a laptop, with the greeting: I like building useful things and learning along the way.',t)]
    s += [text(34,44,'hello, i\'m',15,t,'accent',600),text(32,88,'Mohammad Fallah',38,t,'text',700),text(34,118,'Software Developer',20,t,'muted',500),text(34,160,'I like building useful things',16,t,'text'),text(34,183,'and learning along the way.',16,t,'text')]
    # Original pixel-style artwork; no external image files or fonts.
    s += [f'<circle cx="666" cy="107" r="82" fill="{t["shadow"]}"/>',f'<path d="M565 182 H768" stroke="{t["border"]}" stroke-width="2" stroke-linecap="round"/>']
    s += [star(571,49,10,t['accent'],0),star(752,42,8,t['mint'],1.2),star(757,133,5,t['accent'],2.1),star(596,103,5,t['mint'],.6)]
    # Pixel cat silhouette, ears, cheeks, eyes and paws.
    s += [f'<path d="M615 139 V127 H608 V81 H616 V61 H627 V68 H638 V80 H673 V68 H684 V61 H695 V82 H703 V128 H696 V143 H680 V151 H631 V143 Z" fill="{t["cat"]}"/>',f'<path d="M621 75 V84 H631 V75 Z M680 75 V84 H690 V75 Z" fill="{t["catlight"]}"/>',f'<path d="M624 103 H690 V128 H682 V136 H632 V128 H624 Z" fill="{t["catlight"]}"/>',f'<g class="blink" fill="#30253f"><rect x="638" y="107" width="6" height="9" rx="1"/><rect x="673" y="107" width="6" height="9" rx="1"/></g>',f'<rect x="654" y="119" width="8" height="4" rx="1" fill="#a16a96"/><path d="M658 123 V127 M653 127 H663" stroke="#70516e" stroke-width="1.5" stroke-linecap="round"/>',f'<path d="M629 120 H635 M681 120 H687" stroke="#d991ad" stroke-width="3" stroke-linecap="round"/>']
    s += [f'<path d="M697 143 H711 V132 H721 V119 H731 V110 H739 V130 H730 V141 H721 V152 H697 Z" fill="{t["cat"]}"/>',rect(613,143,23,12,t['catlight'],3),rect(681,143,23,12,t['catlight'],3)]
    # Laptop in front of the cat.
    s += [f'<path d="M624 144 H701 L711 174 H614 Z" fill="{t["laptop"]}" stroke="{t["mint"]}" stroke-width="1.5" stroke-linejoin="round"/>',rect(606,174,113,8,t['mint'],3),f'<path d="M650 153 L645 158 L650 163 M674 153 L679 158 L674 163 M665 152 L659 165" fill="none" stroke="{t["mint"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>']
    s += [text(666,204,'little steps, good things.',11,t,'muted',500,'middle'),'</svg>']
    return '\n'.join(s)


def fetch_calendar(username, start, end):
    token=os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('GITHUB_TOKEN is required; run the workflow on GitHub.')
    query='''query($login:String!, $from:DateTime!, $to:DateTime!) { user(login:$login) { contributionsCollection(from:$from,to:$to) { contributionCalendar { weeks { contributionDays { date contributionCount contributionLevel } } } } } }'''
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':username,'from':start.isoformat()+'T00:00:00Z','to':end.isoformat()+'T23:59:59Z'}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'profile-activity-art'},method='POST')
    with urllib.request.urlopen(req,timeout=40) as response:
        data=json.load(response)
    if data.get('errors') or not (data.get('data') or {}).get('user'):
        raise RuntimeError('GitHub did not return a readable contribution calendar.')
    weeks=data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    result={}
    for week in weeks:
        for item in week['contributionDays']:
            day=date.fromisoformat(item['date'])
            if start<=day<=end:
                count=item['contributionCount']
                level=LEVELS[item['contributionLevel']]
                if not isinstance(count,int) or count<0:
                    raise RuntimeError('Unexpected contribution count.')
                result[day]=(count,level)
    expected={start+timedelta(days=i) for i in range((end-start).days+1)}
    if set(result)!=expected:
        raise RuntimeError('Calendar was incomplete; keeping previous images rather than guessing.')
    return result


def activity(t, data=None, end=None):
    s=[svg_start(800,288,'GitHub activity','Contribution totals, active days, and a 30-day contribution chart.' if data is not None else 'Waiting for first GitHub Actions refresh; no sample statistics are displayed.',t)]
    s += [text(26,31,'little things add up.',19,t,'text',650),text(774,31,'GITHUB ACTIVITY',11,t,'accent',650,'end')]
    if data is None:
        metrics=[('365-day contributions','—'),('Active days / 365','—'),('30-day contributions','—')]
    else:
        values=[data[end-timedelta(days=i)][0] for i in range(29,-1,-1)]
        metrics=[('365-day contributions',f'{sum(v[0] for v in data.values()):,}'),('Active days / 365',str(sum(v[0]>0 for v in data.values()))),('30-day contributions',f'{sum(values):,}')]
    for i,(label,value) in enumerate(metrics):
        x=25+i*253
        s += [rect(x,47,244,64,t['panel'],10,t['border']),text(x+15,67,label,11.5,t,'muted',500),text(x+15,96,value,25,t,'accent',650)]
    s += [text(26,135,'Last 30 complete days',13,t,'text',600)]
    if data is None:
        s += [rect(25,148,750,98,t['panel'],10,t['border']),text(400,187,'Your activity will grow here.',17,t,'muted',550,'middle'),text(400,210,'Run Profile activity in GitHub Actions to get started.',12,t,'muted',400,'middle')]
    else:
        left,right,top,bottom=62,759,150,241
        maxv=max(values)
        rough=max(1,maxv/3)
        power=10**math.floor(math.log10(rough))
        step=next(k*power for k in (1,2,5,10) if k*power>=rough)
        ceiling=max(3*step,1)
        for i in range(4):
            y=bottom-i*(bottom-top)/3
            s += [f'<path d="M{left} {y:.2f}H{right}" stroke="{t["grid"]}" stroke-width="1"/>',text(left-10,y+4,f'{i*step:,.0f}',10,t,'muted',400,'end')]
        points=[(left+i*(right-left)/29,bottom-v/ceiling*(bottom-top)) for i,v in enumerate(values)]
        line=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        s += [f'<polygon points="{left},{bottom} {line} {right},{bottom}" fill="{t["accent"]}" opacity=".12"/>',f'<polyline points="{line}" fill="none" stroke="{t["accent"]}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>']
        for i in (0,7,14,21,29):
            x,y=points[i]; d=end-timedelta(days=29-i)
            s += [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="{t["accent"]}"/>',text(x,257,d.strftime('%b %d'),10,t,'muted',400,'middle')]
    s += [text(26,275,'GitHub contributions, not a measure of skill.',11,t,'muted'),text(774,275,('Through '+end.isoformat()+' UTC') if end else 'Awaiting first refresh',11,t,'muted',400,'end'),'</svg>']
    return '\n'.join(s)


def garden(t, data=None, end=None):
    s=[svg_start(800,196,'Contribution garden','A calendar heatmap of the last 365 complete days of GitHub contributions.' if data is not None else 'Contribution calendar waiting for its first refresh.',t),text(26,32,'contribution garden',19,t,'text',650),text(774,32,'365 DAYS',11,t,'mint',650,'end')]
    if data is None:
        s += [rect(25,48,750,113,t['panel'],10,t['border']),text(400,99,'A little garden of contributions.',17,t,'muted',550,'middle'),text(400,121,'Actual activity will appear after the first refresh.',12,t,'muted',400,'middle')]
    else:
        start=end-timedelta(days=364)
        sunday=start-timedelta(days=(start.weekday()+1)%7)
        cell,step,x0,y0=10,13.2,56,66
        last_label=-99
        for i in range(365):
            d=start+timedelta(days=i); offset=(d-sunday).days; col,row=divmod(offset,7)
            x,y=x0+step*col,y0+step*row
            count,level=data[d]
            s += [f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{t["dots"][level]}"><title>{d.isoformat()}: {count} contributions</title></rect>']
            if (i==0 or d.day==1) and col-last_label>=3:
                s += [text(x,58,d.strftime('%b'),10,t,'muted')];last_label=col
        for row,label in ((1,'Mon'),(3,'Wed'),(5,'Fri')):
            s += [text(48,y0+step*row+8,label,9,t,'muted',400,'end')]
    s += [text(26,180,'One day at a time.',11,t,'muted')]
    if data is not None:
        s += [text(643,180,'Less',10,t,'muted',400,'end')]
        for i,color in enumerate(t['dots']):s += [rect(650+i*13,171,10,10,color,2)]
        s += [text(722,180,'More',10,t,'muted')]
    s += ['</svg>']
    return '\n'.join(s)


def write_art(directory, data=None, end=None, include_header=False):
    directory.mkdir(parents=True,exist_ok=True)
    rendered={}
    for mode,t in THEMES.items():
        if include_header: rendered[f'hello-{mode}.svg']=header(t)
        rendered[f'activity-{mode}.svg']=activity(t,data,end)
        rendered[f'garden-{mode}.svg']=garden(t,data,end)
    # Render all documents before writing; an API failure cannot overwrite older images.
    for name,value in rendered.items():
        target=directory/name
        tmp=target.with_suffix('.tmp')
        tmp.write_text(value+'\n',encoding='utf-8');tmp.replace(target)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--username',default=os.environ.get('GITHUB_REPOSITORY_OWNER','mohamad-fallah'))
    parser.add_argument('--initial-assets',action='store_true',help='Create header and empty placeholders; intended only for initial setup.')
    args=parser.parse_args()
    if args.initial_assets:
        write_art(ROOT/'assets',include_header=True)
        return
    end=datetime.now(timezone.utc).date()-timedelta(days=1)
    start=end-timedelta(days=364)
    try:
        data=fetch_calendar(args.username,start,end)
        write_art(ROOT/'assets',data,end)
    except (RuntimeError,ValueError,KeyError,TypeError,urllib.error.URLError,TimeoutError) as err:
        # Do not log request headers, tokens or response payloads.
        print(f'Activity refresh failed: {err.__class__.__name__}. Previous images kept.',file=sys.stderr)
        sys.exit(1)
    print(f'Updated contribution art for {args.username}, through {end.isoformat()} UTC.')

if __name__=='__main__':
    main()
