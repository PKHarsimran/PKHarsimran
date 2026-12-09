"""Build repository-owned navigation and action buttons, then update their README slots."""
from html import escape
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
from profile_theme import apply_theme

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'profile/buttons'
MINT,VIOLET,PINK,BLUE='#43E6C5','#A995FF','#F36BAA','#69B9FF'

# label, width, accent, treatment, icon
BUTTONS={
    'website':('Visit website',136,MINT,'primary','globe'),
    'linkedin':('LinkedIn',136,VIOLET,'secondary','linkedin'),
    'contact':("Let's connect",148,VIOLET,'primary','chat'),
    'projects-tab':('Projects',91,MINT,'nav','folder'),
    'homelab-tab':('Homelab',94,VIOLET,'nav','server'),
    'arcade-tab':('Arcade',83,BLUE,'nav','gamepad'),
    'dashboard':('Dashboard',140,MINT,'primary','play'),
    'quick-start':('Quick start',140,VIOLET,'primary','bolt'),
    'field-guide':('Field guide',140,PINK,'primary','book'),
    'source':('View source',134,MINT,'secondary','code'),
    'source-inspector':('View source',134,VIOLET,'secondary','code'),
    'source-downloader':('View source',134,PINK,'secondary','code'),
    'snapshot':('Snapshot',140,MINT,'secondary','report'),
    'workflow':('Workflow',134,VIOLET,'secondary','flow'),
    'docker':('Container images',188,BLUE,'secondary','cube'),
    'live-lab':('Enter live lab',176,MINT,'primary','play'),
    'back-top-tab':('Back to top',116,MINT,'nav','up'),
}
GROUPS={
    'hero':[('website','https://harsim.ca'),('linkedin','https://www.linkedin.com/in/harsimransidhu/')],
    'navigation':[('projects-tab','#user-content-selected-builds'),('homelab-tab','#user-content-inside-the-lab'),('arcade-tab','#user-content-after-hours-the-arcade')],
    'swift':[('dashboard','https://harsim.ca/SwiftIOC-Automated-Threat-Intelligence-Collector/'),('source','https://github.com/PKHarsimran/SwiftIOC-Automated-Threat-Intelligence-Collector')],
    'inspector':[('quick-start','https://github.com/PKHarsimran/IOC-Inspector#-quick-start'),('source-inspector','https://github.com/PKHarsimran/IOC-Inspector')],
    'downloader':[('field-guide','https://github.com/PKHarsimran/website-downloader/wiki'),('source-downloader','https://github.com/PKHarsimran/website-downloader')],
    'containers':[('docker','https://hub.docker.com/u/pkvirus')],
    'live-lab':[('live-lab','https://harsim.ca/lab/')],
    'radar':[('snapshot','./profile/public-pulse.md'),('workflow','https://github.com/PKHarsimran/PKHarsimran/actions/workflows/profile-lab.yml')],
    'footer':[('contact','https://www.linkedin.com/in/harsimransidhu/'),('back-top-tab','#user-content-mission-control')],
}
ICONS={
    'globe':'<circle cx="0" cy="0" r="8"/><ellipse cx="0" cy="0" rx="3.5" ry="8"/><path d="M-7-3H7M-7 3H7"/>',
    'chat':'<path d="M-8-7H8V5H-2L-7 9V5H-8Z"/><path d="M-4-2H4M-4 1H2"/>',
    'linkedin':'<rect x="-8" y="-8" width="16" height="16" rx="2"/><path d="M-4-1V5M0 5V-1M0 1C0-2 5-2 5 1V5M-4-4H-3.9"/>',
    'play':'<path d="M-5-8L8 0L-5 8Z"/>',
    'bolt':'<path d="M2-9L-6 2H0L-2 9L7-3H1Z"/>',
    'book':'<path d="M0-6C-4-9-8-8-9-7V7C-5 5-2 6 0 8C2 6 5 5 9 7V-7C5-9 2-8 0-6ZM0-6V8"/>',
    'code':'<path d="M-4-6L-10 0L-4 6M4-6L10 0L4 6M2-8L-2 8"/>',
    'report':'<path d="M-6-9H3L7-5V9H-6ZM3-9V-5H7M-3-1H3M-3 3H3M-3 6H1"/>',
    'flow':'<rect x="-3" y="-9" width="6" height="5" rx="1"/><rect x="-10" y="4" width="6" height="5" rx="1"/><rect x="4" y="4" width="6" height="5" rx="1"/><path d="M0-4V0M-7 4V0H7V4"/>',
    'cube':'<path d="M0-9L8-4V5L0 10L-8 5V-4ZM-8-4L0 1L8-4M0 1V10M-4-6L4-1"/>',
    'up':'<path d="M-6 0L0-6L6 0M0-6V7"/>',
    'folder':'<path d="M-8-5H-2L0-3H8V7H-8Z"/>',
    'server':'<rect x="-7" y="-8" width="14" height="6" rx="1.4"/><rect x="-7" y="2" width="14" height="6" rx="1.4"/><path d="M-4-5H-3M1-5H4M-4 5H-3M1 5H4"/>',
    'gamepad':'<path d="M-4-5H4Q7-5 8 5Q8 8 5 6L3 4H-3L-5 6Q-8 8-8 5Q-7-5-4-5ZM-4-1V3M-6 1H-2M3 0H3.01M5 2H5.01"/>',
}


@lru_cache(maxsize=1)
def font_metrics():
    metrics=json.loads((ROOT/'fonts/button-metrics.json').read_text(encoding='utf-8'))
    font_path=ROOT/'fonts/space-grotesk-buttons-600.woff2'
    if hashlib.sha256(font_path.read_bytes()).hexdigest()!=metrics['font_sha256']:
        raise ValueError('Button font changed; regenerate its metrics with subset_profile_fonts.write_button_metrics()')
    return metrics


def text_width(value,size):
    metrics=font_metrics()
    return sum(metrics['advances'][character] for character in value)*size/metrics['units_per_em']


def button_height(name):
    return 48 if name in ('website','linkedin') else 44


def shade(color,factor):
    return '#'+''.join(f'{round(int(color[i:i+2],16)*factor):02X}' for i in (1,3,5))


def button(name):
    label,width,color,variant,icon=BUTTONS[name]
    height=button_height(name)
    radius=14 if height==48 else 10 if variant=='nav' else 12
    foreground='#0D1117' if variant=='primary' else '#EFF4FC'
    border=color
    icon_color=foreground if variant=='primary' else color
    label_size=13 if variant=='nav' else 14
    leading_width=12 if variant=='nav' else 16
    gap=6 if variant=='nav' else 8
    content_width=leading_width+gap+text_width(label,label_size)
    inset=(width-content_width)/2
    if inset<10:
        raise ValueError(f'Button {name!r} needs at least 10px of side padding; got {inset:.2f}px')
    icon_x=inset+leading_width/2
    label_x=inset+leading_width+gap
    top,bottom=(color,shade(color,.9)) if variant=='primary' else ('#1C293B','#101824')
    p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">',f'<title>{escape(label)}</title>',
       f'<defs><linearGradient id="button-fill" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>',
       f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="{radius}" fill="url(#button-fill)" stroke="{border}" stroke-opacity="{1 if variant=="primary" else .4}"/>']
    if variant=='primary':
        delay=-(sum(map(ord,name))%7)
        p += [f'<defs><clipPath id="button-surface"><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="{radius}"/></clipPath><linearGradient id="button-glint"><stop stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".28"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient></defs>',
              '<style>.cta-icon{animation:invite 9s ease-in-out infinite}.cta-glint{opacity:0;animation:cta-glint 16s ease-in-out infinite}@keyframes invite{0%,75%,100%{transform:translateX(0)}82%,91%{transform:translateX(2px)}86%{transform:translateX(0)}}@keyframes cta-glint{0%,72%{opacity:0;transform:translateX(0)}74%{opacity:.9}91%{opacity:.9;transform:translateX(var(--travel))}94%,100%{opacity:0;transform:translateX(var(--travel))}}@media(prefers-reduced-motion:reduce){.cta-icon,.cta-glint{animation:none}.cta-glint{display:none}}</style>',
              f'<g clip-path="url(#button-surface)"><path class="cta-glint" style="--travel:{width+70}px;animation-delay:{delay}s" d="M-55 0H-20L-40 {height}H-75Z" fill="url(#button-glint)"/></g>']
        p += [f'<path d="M13 2H{width-13}" stroke="#FFFFFF" stroke-opacity=".35"/>']
    else:
        p += [f'<path d="M13 2H{width-13}" stroke="#FFFFFF" stroke-opacity=".06"/>']
    if variant=='nav':
        p += [f'<circle cx="{icon_x:.2f}" cy="{height/2}" r="9" fill="{color}" fill-opacity=".08"/>']
    p += [f'<g class="{"cta-icon" if variant=="primary" else "icon"}"><g transform="translate({icon_x:.2f} {height/2}) scale({.7 if variant=="nav" else .8})" fill="none" stroke="{icon_color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g></g>']
    p += [f'<text id="button-label" x="{label_x:.2f}" y="{height/2+(4.5 if variant=="nav" else 5)}" font-size="{label_size}" font-weight="600" fill="{foreground}">{escape(label)}</text>','</svg>\n']
    return apply_theme(''.join(p),'button')


def group(name):
    align='center' if name in ('hero','navigation','footer') else 'left'
    links=[]
    if name in ('hero','navigation'):
        row_width=sum(BUTTONS[asset][1] for asset,_ in GROUPS[name])+4*(len(GROUPS[name])-1)
        if row_width>276:
            raise ValueError(f'Button row {name!r} exceeds the mobile width budget: {row_width}px')
    for asset,url in GROUPS[name]:
        label,width,_,variant,_=BUTTONS[asset]
        height=button_height(asset)
        links.append(f'  <a href="{escape(url,quote=True)}"><img src="./profile/buttons/{asset}.svg?v=button-deck-3" alt="{escape(label)}" width="{width}" height="{height}" align="middle" /></a>')
    return '<p align="'+align+'">\n'+'\n'.join(links)+'\n</p>'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if not args.check:OUT.mkdir(exist_ok=True)
    for name in BUTTONS:
        path=OUT/(name+'.svg')
        content=button(name)
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8')!=content:
                parser.exit(1,'Rebuild with python scripts/build_profile_design.py: '+name+'\n')
        else:path.write_text(content,encoding='utf-8')
    path=ROOT/'README.md'
    original=path.read_text(encoding='utf-8')
    source=original
    for name in GROUPS:
        pattern=rf'<!-- buttons:{name}:start -->.*?<!-- buttons:{name}:end -->'
        source,count=re.subn(pattern,f'<!-- buttons:{name}:start -->\n'+group(name)+f'\n<!-- buttons:{name}:end -->',source,flags=re.S)
        if count<1: raise ValueError('Missing README button slot: '+name)
    if args.check:
        if source!=original:parser.exit(1,'Rebuild README button slots with python scripts/build_profile_design.py\n')
    else:path.write_text(source,encoding='utf-8')
    print(('Verified' if args.check else 'Built')+f' {len(BUTTONS)} action buttons and their README slots.')
