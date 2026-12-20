"""Keep the three highest numeric releases per package without rewriting CDATA."""
from pathlib import Path
import re
from xml.parsers import expat


def trim(data):
    parser = expat.ParserCreate()
    stack, versions, cuts = [], [], []

    def start(tag, attrs):
        if tag == 'version' and stack[-1:] == ['reapack']:
            name = attrs['name']
            if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)*', name):
                raise ValueError(f'Review retention before publishing non-numeric version {name}')
            versions.append([tuple(map(int, name.split('.'))), parser.CurrentByteIndex])
        stack.append(tag)

    def end(tag):
        stack.pop()
        if tag == 'version' and stack[-1:] == ['reapack']:
            pos = parser.CurrentByteIndex
            if not data.startswith(b'</version>', pos):
                raise ValueError('Unexpected version closing tag')
            versions[-1].append(pos + len(b'</version>'))
        elif tag == 'reapack':
            for _, first, last in sorted(versions)[:-3]:
                line = data.rfind(b'\n', 0, first) + 1
                if not data[line:first].strip() and data[last:last+1] == b'\n':
                    first, last = line, last + 1
                cuts.append((first, last))
            versions.clear()

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.Parse(data, True)
    for first, last in sorted(cuts, reverse=True):
        data = data[:first] + data[last:]
    expat.ParserCreate().Parse(data, True)
    return data


if __name__ == '__main__':
    path = Path('index.xml')
    original = path.read_bytes()
    result = trim(original)
    if result != original:
        path.write_bytes(result)
