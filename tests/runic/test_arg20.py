"""Independent bearings, exact witness checks and controls for ARG-20."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations
import json
from math import atan2, degrees

import pytest

from tools.runic.angles import arg20, controls, feasibility, sectors
from tools.runic.scale_geometry import FACTORS, cases, scaled_radii, transform


def test_replay():
    for name, data in arg20.outputs().items():
        assert (arg20.BASE/name).read_bytes() == data
    assert arg20.inventory() == (arg20.BASE/'manifest.json').read_bytes()


def test_all_angles_from_independent_bearings():
    saved = json.loads((arg20.BASE/'contacts.json').read_bytes())
    _, readings = arg20.inputs()
    assert saved.keys() == readings.keys() and len(saved) == 15
    counts = [0, 0, 0]
    for key, item in readings.items():
        assert saved[key]['alternatives'] == item['alternatives']
        g = item['placement']
        for c, row in zip(g['contacts'], saved[key]['contacts'], strict=True):
            p, q = map(Q, c['point'])
            bearings = []
            for s in g['segments']:
                if s['id'] in c['segments']:
                    for i, (x, y) in enumerate(s['ends']):
                        u, v = Q(x)-p, Q(y)-q
                        if u or v:
                            bearings.append((degrees(atan2(v, u)) % 360, f"{s['id']}.{i}"))
            values, rays = zip(*sorted(bearings))
            assert list(rays) == row['rays']
            for i, (dot, det) in enumerate(row['sectors']):
                delta = (values[(i+1) % len(rays)] - values[i]) % 360
                assert abs(degrees(atan2(det, dot)) % 360 - delta) < 1e-10
                assert abs(float(row['degrees'][i]) - delta) <= .0005
            counts[0] += 1
            counts[1] += len(rays)
            counts[2] += row['subdivision']
    assert counts == [26, 70, 4]


def test_proposals_fit_original_disks_and_angles():
    data = json.loads((arg20.BASE/'bounds.json').read_bytes())
    source = cases()[0]
    for group in ('straight_x', 'common'):
        for sample in data[group]:
            t = Q(sample['tangent'])
            repeated = []
            for key, item in sample['placements'].items():
                raw = source[key]
                moves, lines = {}, {}
                for old in raw['geometry']['segments']:
                    name = old['id']
                    lines[name] = [tuple(map(Q, p)) for p in item['ends'][name]]
                    for a, b, r, cost in zip(old['ends'], lines[name], raw['radii'][name],
                                             item['squared_fractions'][name], strict=True):
                        assert moves.setdefault(tuple(a), b) == b
                        assert ((a[0]-b[0])**2+(a[1]-b[1])**2)/r**2 == Q(cost) <= 1
                assert len(set(moves.values())) == len(moves)
                for c, row in zip(raw['geometry']['contacts'], item['contacts'], strict=True):
                    p = tuple(c['point'])
                    x, y = map(Q, row['point'])
                    assert (x, y) == moves.get(p, p)
                    for k in c['segments']:
                        (a, b), (u, v) = lines[k]
                        assert (x-a)*(v-b) == (y-b)*(u-a)
                        assert (x-a)*(x-u)+(y-b)*(y-v) <= 0
                if key.endswith('07'):
                    # Sorted by y, the two end pairs must pass through the same center.
                    tips = sorted(set(moves.values()), key=lambda p: p[1])
                    assert tips[-3] == (39, 116)
                    u, v = [(a-39)/(b-116) for a, b in tips[:2]]
                    assert all(a-39 == v*(b-116) for a, b in tips[2:-1])
                    assert tips[-1][0]-39 == u*(tips[-1][1]-116)
                    assert (u-v)/(1+u*v) == t
                    repeated.append(tips[:2]+tips[-3:])
                else:
                    if key.endswith('09'):
                        repeated.append(lines)
                    pairs = {'09': [('s1', 's3'), ('s2', 's3')], '10': [('s1', 's2')],
                             '24': [('s5', 's6')]}
                    for a, b in pairs[key[-2:]]:
                        first, second = [lines[k] for k in (a, b)]
                        u, v = [(y2-y1)/(x2-x1) for ((x1, y1), (x2, y2)) in (first, second)]
                        assert abs((u-v)/(1+u*v)) == t
            assert len(repeated) == (4 if group == 'straight_x' else 2)
            assert all(x == repeated[0] for x in repeated)


def test_strict_gap_and_compatible_intervals():
    records, _ = arg20.inputs()
    _, cap, joint = feasibility.bounds(records)
    assert cap == Q(4785, 5909) < Q(13, 16)
    # An independent separating half-plane for each line at C09.
    lines = records['C/G88-A-09']['geometry']['segments']
    for s, (i, j) in zip(lines, [(-11, 2), (-11, 2), (6, -7)], strict=True):
        (x, y), (u, v) = s['ends']
        r = sum(records['C/G88-A-09']['radii'][s['id']])
        d = i*(u-x)+j*(v-y)
        assert min(u-x, v-y) > r and d > 0 and d*d > r*r*(i*i+j*j)
    for name, (lo, hi) in joint.items():
        if name != '07':
            assert cap < lo < Q(7, 5) < Q(5, 3) < hi
    for factor in FACTORS:
        scaled = {k: dict(v, geometry=transform(v['geometry'], factor, (17, -33)),
                          radii=scaled_radii(v['radii'], factor)) for k, v in records.items()}
        assert feasibility.bounds(scaled) == feasibility.bounds(records)
    assert len(feasibility.common(records, Q(3, 2))['placements']) == 4
    with pytest.raises(ValueError, match="unsupported endpoint"):
        feasibility.common(records, Q(1))


def test_sector_invariance_and_invalid_contacts():
    _, readings = arg20.inputs()
    for item in readings.values():
        g = item['placement']
        expected = [sectors.cycle(c['sectors']) for c in sectors.contacts(g)]
        for factor in FACTORS:
            moved = transform(g, factor, (11, -50))
            for s in moved['segments']:
                s['ends'].reverse()
            for p in [p for s in moved['segments'] for p in s['ends']] + [c['point'] for c in moved['contacts']]:
                x, y = p
                p[:] = [(3*x-4*y)/5, (4*x+3*y)/5]
            before = [c['sectors'] for c in sectors.contacts(g)]
            for keys, c in zip(before, sectors.contacts(moved), strict=True):
                assert any(keys[i:]+keys[:i] == c['sectors'] for i in range(len(keys)))
            for p in [p for s in moved['segments'] for p in s['ends']] + [c['point'] for c in moved['contacts']]:
                p[1] *= -1
            assert [sectors.cycle(c['sectors']) for c in sectors.contacts(moved)] == expected
    with pytest.raises(ValueError, match="zero ray"):
        sectors.sectors({1: (1, 2), 2: (0, 0)})
    with pytest.raises(ValueError, match="overlapping"):
        sectors.sectors({1: (1, 2), 2: (2, 4)})
    with pytest.raises(ValueError, match="collinear"):
        g = deepcopy(readings['D/G88-A-10']['placement'])
        g['contacts'][0]['point'][0] += 1
        sectors.contacts(g)
    # Subdividing a ray away from the contact preserves its bearing.
    before = {1: (-3, 5), 2: (3, -5), 3: (-4, -1)}
    after = {**before, 3: (-1, Q(-1, 4))}
    assert sectors.sectors(before) == sectors.sectors(after)
    assert sectors.sectors({1: (1, 0), 2: (-1, 0)})[1] == ((-1, 0), (-1, 0))


def test_control_counts_and_distinct_sector_sequences():
    report = controls.audit()
    assert report['one']['pairs'] == 6307 and report['several']['pairs'] == 7140
    for family, same, false in (
        ('one', 759, dict(baseline=1152, all_pairs=64, unordered=440, cyclic=0)),
        ('several', 56, dict(baseline=7084, pooled=7084, unsigned=348, directed=0))):
        assert report[family]['similar'] == same
        assert report[family]['false_separations'] == 0
        assert report[family]['ties'] == {k: dict(total=same+v, false=v) for k, v in false.items()}
    assert report['steps'] == dict(pairs=3, false_ties=2)
    a = {(4, 3), (3, 4), (-3, 4), (-3, -4)}
    b = {(4, 3), (3, 4), (-4, 3), (-4, -3)}
    stars = {frozenset(v): row for v, row in
             zip(combinations(controls.INNER, 4), controls._stars(4), strict=True)}
    left, right = stars[frozenset(a)], stars[frozenset(b)]
    assert left['baseline'] == right['baseline'] == (Q(1047, 2144), 1, 9)
    assert left['all_pairs'] == right['all_pairs'] and left['unordered'] == right['unordered']
    assert left['cyclic'] != right['cyclic'] and left['similar'] != right['similar']


def test_control_counts_by_unit_chords_and_reflections():
    # Chord distances determine smaller angles. All adjacent gaps here are at most
    # 90 degrees. Use the known circular order of the twelve possible rays.
    tips = [(5, 0), (4, 3), (3, 4), (0, 5), (-3, 4), (-4, 3),
            (-5, 0), (-4, -3), (-3, -4), (0, -5), (3, -4), (4, -3)]
    short = [i for i in range(12) if i % 3]
    counts = [0]*5
    for n in range(9):
        cases_by_size = []
        for added in combinations(short, n):
            ids = sorted([0, 3, 6, 9, *added])
            xy = [tips[i] for i in ids]
            weights = [1 if i % 3 else 2 for i in ids]
            # D from pair contributions. The hull and length depend only on n.
            dot, cross, chords = 25*sum(w*w for w in weights), 0, {}
            for i, j in combinations(range(len(xy)), 2):
                (u, v), (x, y) = xy[i], xy[j]
                chords[i, j] = (u-x)**2+(v-y)**2
                factor = 2*weights[i]*weights[j]
                dot += factor*abs(x*u+y*v)
                cross += factor*abs(x*v-y*u)
            lengths = [chords[i, i+1] for i in range(len(xy)-1)] + [chords[0, len(xy)-1]]
            # Enumerate sequences starting at each possible pivot in either sense.
            circular = min(tuple(lengths[(i+j*s) % len(xy)] for j in range(len(xy)))
                           for i in range(len(xy)) for s in (1, -1))
            symmetry = min(sorted((i*s+j) % 12 for i in added)
                           for s in (1, -1) for j in (0, 3, 6, 9))
            cases_by_size.append((Q(cross, cross+dot), sorted(chords.values()),
                                  sorted(lengths), circular, symmetry))
        for a, b in combinations(cases_by_size, 2):
            for i in range(5):
                counts[i] += a[0] == b[0] and a[i] == b[i]
    assert counts == [1911, 823, 1199, 759, 759]

    # Reverse the full rectangle once. A branch tip's signed height relative
    # to its base fixes its horizontal displacement since its length is one.
    from itertools import permutations
    rows = []
    for pattern in permutations((0, 3, -3, 4, -4)):
        unsigned = tuple(map(abs, pattern))
        bends = tuple(10*(i+1)+y for i, y in enumerate(pattern))
        rows.append((min(unsigned, unsigned[::-1]), min(bends, tuple(60-y for y in bends[::-1]))))
    assert [sum(a[i] == b[i] for a, b in combinations(rows, 2)) for i in (0, 1)] == [404, 56]
