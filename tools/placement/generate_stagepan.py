"""Validate the conductor-view layout and reproduce the StagePan 0.4 banks."""

import argparse
import base64
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'resources/placement/symphonic-modern'
SHIPPED = ROOT / 'jsfx/stagepan/presets'
GROUPS = ('strings', 'woodwinds', 'brass', 'percussion', 'keys', 'plucked', 'choir')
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


def validate(group, data, ids, names):
    header = dict(schema=2, layout=SOURCE.name, perspective='conductor', group=group)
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
        name = f"Modern - {group.title()} - {row['name']}"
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


def libraries():
    ids, names, rows = set(), set(), []
    require({p.stem for p in SOURCE.glob('*.yaml')} == set(GROUPS), SOURCE)
    for group in GROUPS:
        data = yaml.load((SOURCE / f'{group}.yaml').read_text(encoding='utf-8'), Loader=Loader)
        rows.extend(validate(group, data, ids, names))
    require(len(ids) == 113, '0.4 inventory')
    return {'StagePan-Orchestra-Modern.RPL': render(rows)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Write a new directory instead of checking shipped files')
    args = parser.parse_args()
    banks = libraries()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for filename, payload in banks.items():
            (args.output / filename).write_bytes(payload)
    else:
        for filename, payload in banks.items():
            require((SHIPPED / filename).read_bytes() == payload, filename)
    print('Validated 113 placements in one Modern library.')
