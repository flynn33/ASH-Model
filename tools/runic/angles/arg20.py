"""Replay the registered angle study and verify its separate release inventory."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from .. import arg15_kylver
from ..scale_geometry import DATA
from . import controls, feasibility, figure, sectors

ROOT = Path(__file__).resolve().parents[3]
BASE = DATA.parent / 'ARG-20'
PROTOCOL = '485c59beb70476c20468ce2dd6531600df0f5437a09347dbb0e156737d8f6a77'
REVISION = 'af0dbd8287e7ad63f3898b9d2bc781696b6f8d60'


def inputs():
    raw = (BASE/'protocol.md').read_bytes()
    if sha256(raw).hexdigest() != PROTOCOL:
        raise ValueError("ARG-20 protocol changed")
    files = {}
    for digest, name in re.findall(r"^    ([a-f0-9]{64})  (ARG-\d+/[\w.-]+)$", raw.decode(), re.M):
        data = (BASE.parent/name).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"input changed: {name}")
        files[name] = json.loads(data)
    readings = files['ARG-15/witnesses.json']['readings']
    records = {}
    for source in ('machine.json', 'atlas.json'):
        data = files['ARG-01/'+source]
        for reader, packet in data.get('readers', data).items():
            for case in packet['cases']:
                key = reader+'/'+case['form_id']
                if key in readings:
                    radii = {s['id']: s['radii_px'] for s in case['support']}
                    records[key] = dict(source=source, axes="x right, y down", status=case['status'],
                                        geometry=case['geometry'], radii=radii)
    if records.keys() != readings.keys():
        raise ValueError("missing Kylver source")
    return records, readings


def _encode(data):
    return (json.dumps(data, indent=2, default=str)+"\n").encode()


def outputs():
    records, readings = inputs()
    result = {}
    for key, item in readings.items():
        g = item['placement']
        arg15_kylver.validate(records[key], g)
        result[key] = dict(contacts=sectors.contacts(g), alternatives=item['alternatives'])
    return {'contacts.json': _encode(result),
            'bounds.json': _encode(feasibility.analyze(records)),
            'controls.json': _encode(controls.audit()), 'openings.svg': figure.render(records)}


def inventory():
    files = [ROOT/'tests/runic/test_arg20.py', DATA.parent.parent/'plans/ARG-20.md',
             DATA/'machine.json', DATA/'atlas.json', BASE.parent/'ARG-15/witnesses.json']
    files.extend(p for p in BASE.iterdir() if p.is_file() and p.name != 'manifest.json')
    files.extend(Path(__file__).parent.glob('*.py'))
    # Pin the previous inventory, which lists the reused geometry modules.
    files.append(BASE.parent/'followup-manifest.json')
    return _encode(dict(registration=REVISION, sha256={
        path.relative_to(ROOT).as_posix(): sha256(path.read_bytes()).hexdigest()
        for path in sorted(files)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--rebuild', type=Path)
    mode.add_argument('--inventory', action='store_true')
    args = parser.parse_args()
    if args.inventory:
        print(inventory().decode(), end='')
        return
    files = outputs()
    if args.rebuild:
        args.rebuild.mkdir(exist_ok=False)
        for name, content in files.items():
            (args.rebuild/name).write_bytes(content)
    else:
        from ..followup import verify
        verify()
        for name, content in {**files, 'manifest.json': inventory()}.items():
            if (BASE/name).read_bytes() != content:
                raise SystemExit(f"ARG-20 replay differs: {name}")
    print(json.loads(files['bounds.json'])['comparisons'])


if __name__ == '__main__':
    main()
