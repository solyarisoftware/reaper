"""Draw stereo destination spans, not stage depth. Run after editing the layout."""

import argparse
from html import escape
from pathlib import Path

if __package__:
    from . import generate_stagepan as catalog
else:
    import generate_stagepan as catalog

OUT = catalog.SHIPPED.parent
COLORS = {'strings': '#f6bc74', 'woodwinds': '#5bdbbd', 'brass': '#ff907e',
          'percussion': '#b4a1ff', 'keys': '#8ecbff', 'plucked': '#e7dc85', 'choir': '#fdacd3'}
FOCUS = set('''violins-1-section violins-2-section violas-section cellos-section double-basses-section
flutes-section oboes-section clarinets-section bassoons-section horns-section trumpets-section
trombones-section tuba timpani bass-drum crash-cymbals snare-drum piano-orchestral harps-section
choir-sopranos choir-altos choir-tenors choir-basses'''.split())


def draw(overview):
    groups = []
    seen = set()
    for group in catalog.GROUPS:
        text = (catalog.SOURCE / f'{group}.yaml').read_text(encoding='utf-8')
        rows = catalog.yaml.load(text, Loader=catalog.Loader)['entries']
        if overview:
            rows = [r for r in rows if r['id'] in FOCUS]
        seen.update(r['id'] for r in rows)
        groups.append((group, [(r['name'], *destinations(r['stereo'])) for r in rows]))
    if not FOCUS <= seen:
        raise ValueError(FOCUS - seen)
    title = 'Orchestra at a glance' if overview else 'All stereo placements'
    return render_chart(groups, title, 'STAGEPAN   /   MODERN + ENSEMBLES',
                        'Modern American seating. Rows show alternatives, not depth.')


def destinations(stereo):
    center, half_width = stereo['center'], stereo['half_width']
    return center - half_width, center + half_width, center


def draw_catalog(source, prefix):
    groups = {}
    for name, (left, right) in catalog.catalog_rows(source, prefix):
        _, group, name = name.split(' - ', 2)
        groups.setdefault(group.lower(), []).append((name, left, right, (left + right) / 2))
    count = sum(map(len, groups.values()))
    return render_chart(groups.items(), f'{prefix} stereo placements', f'STAGEPAN   /   {prefix.upper()}',
                        f'{count} presets, not depth or chairs.')


def render_chart(groups, title, badge, context):
    height = 152 + sum(54 + 31 * len(rows) for _, rows in groups)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="{height}" viewBox="0 0 1160 {height}" font-family="DejaVu Sans, sans-serif">',
           f'<title>{title} — StagePan</title>', '<rect width="100%" height="100%" fill="#101824"/>']

    def label(x, y, value, size=16, color='#e8eef8', anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(value)}</text>')

    label(26, 43, title, 30)
    label(1132, 41, badge, 15, '#9db1cd', 'end')
    label(26, 78, f'Conductor view   /   Bar = input destinations   •   Dot = midpoint   /   {context}', 17)
    y = 100
    for group, rows in groups:
        color = COLORS[group]
        svg.append(f'<rect y="{y}" width="1160" height="36" fill="#1e2b3c"/>')
        label(26, y + 24, group.upper(), 16, color)
        label(1132, y + 24, 'L   /   R', 14, color, 'end')
        for i, tick in enumerate(['100L', '50L', 'C', '50R', '100R']):
            x = 340 + 165 * i
            label(x, y + 24, tick, 14, '#c2d2e8', 'middle')
            svg.append(f'<path d="M{x} {y+36}v{len(rows)*31+8}" stroke="{("#6b829d" if i == 2 else "#2d4056")}"/>')
        y += 54
        for name, left, right, c in rows:
            label(26, y + 6, name)
            svg.append(f'<path d="M{670+3.3*left:g} {y}H{670+3.3*right:g}" stroke="{color}" stroke-width="8" stroke-linecap="round"/>')
            svg.append(f'<circle cx="{670+3.3*c:g}" cy="{y}" r="5" fill="#101824" stroke="{color}" stroke-width="2"/>')
            label(1132, y + 5, f'{left:g} / {right:g}', 15, '#c2d2e8', 'end')
            y += 31
    label(26, y + 19, 'Stereo targets only   /   Compare with bypass before repositioning recorded ensembles.', 15, '#9db1cd')
    return '\n'.join(svg + ['</svg>', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, help='Custom schema 2 directory')
    parser.add_argument('--prefix', help='Display prefix for the custom catalog')
    parser.add_argument('--output', type=Path, help='Path to a new custom SVG')
    args = parser.parse_args()
    if args.catalog is not None:
        if args.prefix is None or args.output is None or args.output.suffix.lower() != '.svg':
            parser.error('--catalog requires --prefix and an --output path ending in .svg')
        svg = draw_catalog(args.catalog, args.prefix)
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(svg)
    else:
        if args.prefix is not None or args.output is not None:
            parser.error('--prefix and --output require --catalog')
        catalog.libraries()
        for overview, filename in [(True, 'placement.svg'), (False, 'placement-all.svg')]:
            (OUT / filename).write_text(draw(overview), encoding='utf-8')
        (OUT / 'placement-chamber.svg').write_text(
            draw_catalog(catalog.CHAMBER_SOURCE, 'Chamber'), encoding='utf-8')


if __name__ == '__main__':
    main()
