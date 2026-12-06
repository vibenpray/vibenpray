"""Rebuild the small profile UI assets using Python's standard library."""

from pathlib import Path
import html
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'ui'
OUT.mkdir(exist_ok=True)
ET.register_namespace('', 'http://www.w3.org/2000/svg')

STYLE = '''<style>
.panel{fill:#faf9fc;stroke:#d8d1e1}.tile{fill:#fff;stroke:#d8d1e1}
.label{fill:#eee6f7}.labelText{fill:#694990}.text{fill:#24292f}.muted{fill:#57606a}
.accent{fill:#b45b67}.tag{fill:#f6e8ec}.line{stroke:#d8d1e1}
@media(prefers-color-scheme:dark){
.panel{fill:#13151f;stroke:#484454}.tile{fill:#161824;stroke:#484454}
.label{fill:#352a44}.labelText{fill:#d4bcec}.text{fill:#e6edf3}.muted{fill:#b4afc1}
.accent{fill:#E6A0A5}.tag{fill:#35262e}.line{stroke:#484454}}
</style>'''

def save(name, width, height, title, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title, quote=True)}">'
        f'<title>{html.escape(title)}</title>{STYLE}{body}</svg>\n'
    )

def text(x, y, value, size=14, cls='text', weight=400):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-family="Arial,sans-serif" '
            f'font-size="{size}" font-weight="{weight}">{html.escape(value)}</text>')

patterns = {
    'wrench': [
        '..........##....', '.........###..##', '........###..###', '........##..####',
        '........#..#####', '........########', '.......########.', '......######....',
        '.....####.......', '....####........', '...####.........', '..####..........',
        '.####...........', '####............', '###.............', '.#..............',
    ],
    'rocket': [
        '............###.', '..........#####.', '........#######.', '.......###..###.',
        '......####..##..', '...###########..', '..###########...', '.#####.#####....',
        '.###..#####.....', '..#..#####......', '.....####.......', '..##.###........',
        '.###..#.........', '.##.............', '##..............', '................',
    ],
    'briefcase': [
        '......####......', '.....######.....', '.....##..##.....', '...##########...',
        '..############..', '..##........##..', '..##........##..', '..############..',
        '..#####..#####..', '..#####..#####..', '..##........##..', '..##........##..',
        '..##........##..', '..############..', '...##########...', '................',
    ],
}
for name, rows in patterns.items():
    pixels = ''.join(f'<rect x="{x}" y="{y}" width="1" height="1"/>'
                     for y, row in enumerate(rows) for x, value in enumerate(row) if value == '#')
    save(f'{name}.svg', 24, 24, '', f'<g class="accent" transform="scale(1.5)" shape-rendering="crispEdges">{pixels}</g>')

save('arrow.svg', 20, 20, '', '<path d="M4 16 16 4M5 4h11v11" fill="none" stroke="#b45b67" stroke-width="2" stroke-linecap="square"/><style>@media(prefers-color-scheme:dark){path{stroke:#E6A0A5}}</style>')

for i in range(1, 5):
    save(f'index-{i:02}.svg', 32, 24, f'{i:02}',
         '<rect class="tag" width="32" height="24" rx="5"/>' + text(7, 17, f'{i:02}', 13, 'accent', 700))

for name in ['RESEARCH', 'TEACHING']:
    save(f'{name.lower()}.svg', 90, 28, name,
         '<rect class="label" width="90" height="28" rx="5"/>' + text(9, 19, name, 12, 'labelText', 600))

groups = [
    ('stack-vision.svg', 'Vision & Data', [('Python', 'python'), ('PyTorch', 'pytorch'),
     ('TensorFlow', 'tensorflow'), ('OpenCV', 'opencv'), ('pandas', 'pandas'), ('MySQL', 'mysql')]),
    ('stack-apps.svg', 'Apps & Tools', [('Unity', 'unity'), ('C#', 'csharp'),
     ('Flutter', 'flutter'), ('Firebase', 'firebase'), ('Git', 'git'), ('Linux', 'linux')]),
]
for filename, title, tools in groups:
    body = '<rect class="panel" x=".5" y=".5" width="379" height="231" rx="12"/>'
    body += '<rect class="label" x="20" y="16" width="145" height="28" rx="5"/>'
    body += text(32, 35, title, 14, 'labelText', 600)
    for i, (name, slug) in enumerate(tools):
        x, y = 20 + (i % 2) * 176, 60 + (i // 2) * 54
        body += f'<rect class="tile" x="{x}" y="{y}" width="164" height="44" rx="7"/>'
        logo = ET.fromstring((ROOT / 'assets' / 'icons' / f'{slug}.svg').read_text())
        logo.attrib.update(x=str(x + 12), y=str(y + 10), width='24', height='24', **{'class': slug + '-logo'})
        for element in logo.iter():
            if element.tag.endswith('style') and element.text:
                element.text = element.text.replace('{path', '{.' + slug + '-logo path')
        body += ET.tostring(logo, encoding='unicode')
        body += text(x + 48, y + 27, name, 14, 'text', 500)
    save(filename, 380, 232, title + ': ' + ', '.join(name for name, _ in tools), body)

save('exploring.svg', 960, 74, 'Currently exploring: Rust, Zig, and ML integration',
     '<rect class="label" x=".5" y=".5" width="959" height="73" rx="10"/>'
     + text(24, 44, 'Currently exploring', 18, 'labelText', 600)
     + '<path class="line" d="M254 18v38" fill="none"/>'
     + text(284, 44, 'Rust · Zig · ML integration', 17, 'text'))
save('exploring-mobile.svg', 500, 110, 'Currently exploring: Rust, Zig, and ML integration',
     '<rect class="label" width="500" height="110" rx="10"/>'
     + text(24, 42, 'Currently exploring', 21, 'labelText', 600)
     + text(24, 78, 'Rust · Zig · ML integration', 20, 'text'))

print(f'Generated {len(list(OUT.glob("*.svg")))} profile UI assets.')
