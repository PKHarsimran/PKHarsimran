"""Responsive toolkit cards using the profile's locally vendored tool icons."""
from html import escape
from math import ceil
from pathlib import Path
import xml.etree.ElementTree as ET

from profile_theme import apply_theme
from vendor_tool_icons import ICONS

ROOT = Path(__file__).resolve().parents[1]
TOOLS = (
    ('Code & scripts', '#43E6C5', ('Python', 'Bash', 'C++'), 'Small scripts. Useful shortcuts.'),
    ('Security & detection', '#A995FF', ('Splunk', 'Cortex XDR', 'Kibana', 'F5 BIG-IP'), 'Read signals. Keep the context.'),
    ('Automation & infrastructure', '#F36BAA', ('Docker', 'Ansible', 'Raspberry Pi'), 'Connect services. Make it repeatable.'),
    ('Observability', '#69B9FF', ('Grafana', 'InfluxDB', 'MQTT'), 'Metrics, messages, and a clearer picture.'),
)


def text(x, y, value, size, color='#EFF4FC', weight=400, extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(value)}</text>'


def toolkit(mobile=False):
    w, h = (600, 856) if mobile else (1000, 454)
    cw, ch = (544, 180) if mobile else (468, 176)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc" font-family="Segoe UI,Arial,sans-serif">',
         '<title id="title">The toolkit behind the builds</title>',
         '<desc id="desc">Code: Python, Bash, C++. Security: Splunk, Cortex XDR, Kibana, F5 BIG-IP. Infrastructure: Docker, Ansible, Raspberry Pi. Observability: Grafana, InfluxDB, MQTT. Decorative lights highlight each card in turn; they do not represent live status.</desc>',
         '<defs><linearGradient id="toolkit-surface" x2="1" y2="1"><stop stop-color="#141E2F"/><stop offset="1" stop-color="#0C111A"/></linearGradient></defs>',
         '<style>.tool-light{opacity:.3;animation:tool-light 16s ease-in-out infinite}.tool-trace{opacity:.15;animation:tool-trace 16s ease-in-out infinite}@keyframes tool-light{0%,5%,25%,100%{opacity:.3}10%,20%{opacity:1}}@keyframes tool-trace{0%,5%,25%,100%{opacity:.15}10%,20%{opacity:.65}}@media(prefers-reduced-motion:reduce){.tool-light,.tool-trace{animation:none}.tool-light{opacity:.8}.tool-trace{opacity:.3}}</style>',
         f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="24" fill="url(#toolkit-surface)" stroke="#29364B"/>',
         text(28, 35, 'TOOLKIT / EQUIPPED TO BUILD', 22 if mobile else 13, '#43E6C5', 500, 'font-family="Consolas,monospace"')]
    for i, (label, color, tools, purpose) in enumerate(TOOLS):
        x, y = (28, 60+i*196) if mobile else (24+(i % 2)*484, 58+(i // 2)*192)
        p += [f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="#111A27" stroke="#2B394F"/>',
              f'<path class="tool-trace" style="animation-delay:{i*4}s" d="M{x+18} {y+1}H{x+cw-18}" stroke="{color}" stroke-width="1.5"/>',
              f'<circle class="tool-light" style="animation-delay:{i*4}s" cx="{x+cw-18}" cy="{y+22}" r="2.5" fill="{color}"/>',
              text(x+18, y+35, label, 30 if mobile else 24, '#EFF4FC', 700)]
        px, py = x+18, y+56
        font_size, chip_h, gap = (28, 44, 10) if mobile else (18, 36, 8)
        for tool in tools:
            chip_w = ceil(len(tool)*font_size*.64 + (66 if mobile else 54))
            if px+chip_w > x+cw-18:
                px, py = x+18, py+chip_h+gap
            root = ET.parse(ROOT/'profile/icons'/(ICONS[tool]+'.svg')).getroot()
            paths = ''.join(ET.tostring(node, encoding='unicode') for node in root if node.tag.endswith('}path'))
            if tool == 'Splunk':
                paths = '<path d="M7 4L18 12L7 20" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            icon_size = 26 if mobile else 19
            p += [f'<rect x="{px}" y="{py}" width="{chip_w}" height="{chip_h}" rx="9" fill="{color}" fill-opacity=".07" stroke="{color}" stroke-opacity=".24"/>',
                  f'<g transform="translate({px+12} {py+(chip_h-icon_size)/2}) scale({icon_size/24})" fill="{color}" color="{color}" aria-hidden="true">{paths}</g>',
                  text(px+(48 if mobile else 38), py+(32 if mobile else 25), tool, font_size, color, 500)]
            px += chip_w+gap
        if py+chip_h > y+ch-16:
            raise ValueError(f'Toolkit card overflow: {label}')
        if not mobile:
            p.append(text(x+18, y+155, purpose, 16, '#B8C6DB'))
    p.append('</svg>')
    return apply_theme(''.join(p))
