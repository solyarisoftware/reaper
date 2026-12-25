"""Reproduce the shipped StagePan libraries or export a separate catalog."""

import argparse
import base64
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'resources/placement/symphonic-modern'
CHAMBER_SOURCE = ROOT / 'resources/placement/chamber-orchestra'
SHIPPED = ROOT / 'jsfx/stagepan/presets'
GROUPS = ('strings', 'woodwinds', 'brass', 'percussion', 'keys', 'plucked', 'choir')
CHAMBER_GROUPS = ('strings', 'woodwinds', 'brass', 'percussion', 'keys', 'plucked')
ROLES = {'section', 'principal', 'divisi', 'player', 'pair', 'instrument', 'combined-source', 'featured-soloist'}


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError(f'Duplicate key at {node.start_mark}')
        return mapping


def require(ok, context):
    if not ok:
        raise ValueError(f'Invalid placement: {context}')


def validate(group, data, ids, names, *, layout=SOURCE.name, prefix='Modern'):
    header = dict(schema=2, layout=layout, perspective='conductor', group=group)
    require(isinstance(data, dict) and set(data) == set(header) | {'entries'}, group)
    require(all(data[k] == v for k, v in header.items()), group)
    entries = data['entries']
    require(isinstance(entries, list) and entries, group)
    spans = {}
    fields = {'id', 'name', 'family', 'role', 'source', 'rationale'}
    for row in entries:
        require(isinstance(row, dict) and set(row) - {'members'} == fields | {'stereo'}, group)
        require(all(isinstance(row[k], str) and row[k].strip() for k in fields), group)
        key = row['id']
        require(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', key) and key not in ids, key)
        ids.add(key)
        require(row['role'] in ROLES, key)
        families = {'keys': {'keyboards', 'free-reeds'}, 'plucked': {'harps', 'guitars', 'mandolins', 'lutes'}}.get(group, {group})
        require(row['family'] in families, key)
        name = f"{prefix} - {group.title()} - {row['name']}"
        require(name.casefold() not in names and re.fullmatch(r'[ -~]+', name)
                and not set(name).intersection('"`\\<>'), key)
        names.add(name.casefold())
        stereo = row['stereo']
        require(isinstance(stereo, dict) and set(stereo) == {'center', 'half_width'}, key)
        c, w = stereo['center'], stereo['half_width']
        require(all(type(x) in (float, int) and -100 <= x <= 100 for x in (c, w)), key)
        require(w >= 0 and abs(c) + w <= 100, key)
        pair = c - w, c + w
        if 'members' in row or row['role'] == 'combined-source':
            members = row.get('members')
            require(isinstance(members, list) and len(members) >= 2
                    and all(isinstance(m, str) and m in spans for m in members)
                    and len(set(members)) == len(members), key)
            envelope = min(spans[m][0] for m in members), max(spans[m][1] for m in members)
            require(pair == envelope, key)
        spans[key] = pair
        yield name, pair


def render(rows):
    # Use the ReaPack FX identity and the native 64-slot state.
    lines = ['<REAPER_PRESET_LIBRARY "JS: StagePan [solyarisoftware reaper/jsfx/stagepan/stagepan.jsfx]"']
    for name, pair in rows:
        slots = [format(x, '.17g') if x else '0' for x in pair] + ['-'] * 62
        state = ' '.join(slots) + f' "{name}"'
        encoded = base64.b64encode(state.encode('ascii')).decode('ascii')
        lines.append(f'  <PRESET `{name}`')
        lines.extend('    ' + encoded[i:i + 128] for i in range(0, len(encoded), 128))
        lines.append('  >')
    return ('\n'.join(lines + ['>']) + '\n').encode('ascii')


def catalog_rows(source, prefix, *, required_groups=None):
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', source.name), source)
    require(re.fullmatch(r'[A-Za-z0-9]+(?:[ -][A-Za-z0-9]+)*', prefix), 'layout prefix')
    groups = {path.stem for path in source.glob('*.yaml')}
    require(groups and groups <= set(GROUPS), source)
    if required_groups is not None:
        require(groups == set(required_groups), source)
    ids, names, rows = set(), set(), []
    for group in GROUPS:
        if group in groups:
            data = yaml.load((source / f'{group}.yaml').read_text(encoding='utf-8'), Loader=Loader)
            rows.extend(validate(group, data, ids, names, layout=source.name, prefix=prefix))
    return rows


def libraries():
    rows = catalog_rows(SOURCE, 'Modern', required_groups=GROUPS)
    require(len(rows) == 113, '0.4 inventory')
    chamber_rows = catalog_rows(CHAMBER_SOURCE, 'Chamber', required_groups=CHAMBER_GROUPS)
    require(len(chamber_rows) == 15, '0.6 chamber inventory')
    moved = {f'{level} {family}' for family in ('Strings', 'Woodwinds', 'Brass')
             for level in ('High', 'Low', 'All')}
    aliases = {'Flutes', 'Oboes', 'Clarinets', 'Bassoons', 'Horns', 'Trumpets', 'Trombones', 'Harps',
               'Pitched Percussion', 'Unpitched Percussion', 'Full Percussion',
               "Women's Choir", "Men's Choir", 'Full Choir'}
    modern, ensembles = [], []
    for name, pair in rows:
        instrument = name.rsplit(' - ', 1)[-1]
        if instrument not in moved:
            modern.append((name, pair))
        if instrument in moved or instrument in aliases:
            ensembles.append((name.replace('Modern - ', 'Ensembles - ', 1), pair))
    require(len(modern) == 104 and len(ensembles) == 23, '0.6.3 inventory')
    return {'StagePan-Orchestra-Modern.RPL': render(modern),
            'StagePan-Orchestra-Chamber.RPL': render(chamber_rows),
            'StagePan-Orchestra-Ensembles.RPL': render(ensembles),
            'stagepan.jsfx.rpl': render(modern + chamber_rows + ensembles)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, help='Custom schema 2 directory (name matches the layout ID)')
    parser.add_argument('--prefix', help='Display prefix for a custom catalog, e.g. Chamber')
    parser.add_argument('--output', type=Path, help='Write a new directory instead of checking shipped files')
    args = parser.parse_args()
    if args.catalog is not None:
        if args.prefix is None or args.output is None:
            parser.error('--catalog requires --prefix and --output')
        if args.prefix.casefold() == 'modern':
            parser.error('Modern is reserved for the shipped library')
        rows = catalog_rows(args.catalog, args.prefix)
        filename = f"StagePan-Orchestra-{args.prefix.replace(' ', '-')}.RPL"
        banks = {filename: render(rows)}
        summary = f'Validated {len(rows)} placements in {filename}.'
    else:
        if args.prefix is not None:
            parser.error('--prefix requires --catalog')
        banks = libraries()
        summary = 'Validated 104 Modern, 15 Chamber and 23 Ensembles presets in three libraries and the factory bank.'
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for filename, payload in banks.items():
            (args.output / filename).write_bytes(payload)
    else:
        for filename, payload in banks.items():
            folder = SHIPPED.parent if filename == 'stagepan.jsfx.rpl' else SHIPPED
            require((folder / filename).read_bytes() == payload, filename)
    print(summary)


if __name__ == '__main__':
    main()
