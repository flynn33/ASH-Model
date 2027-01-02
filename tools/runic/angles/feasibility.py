"""Constructions inside the reported endpoint disks and outer bounds on line angles."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations

from .. import arg15_kylver, tiwaz_sensitivity
from ..endpoint_model import sqrt_up
from ..junction_order import distance2, point
from .sectors import angle, contacts, display, vector


def _propose(case, edges):
    """Keep every source occurrence. An endpoint move also moves its contact marker."""
    result = deepcopy(case['geometry'])
    moves, displacements = {}, {}
    for segment, edge in zip(result['segments'], edges, strict=True):
        name = segment['id']
        costs = []
        for p, q, radius in zip(segment['ends'], edge, case['radii'][name], strict=True):
            old, new = point(p), point(q)
            if moves.setdefault(old, new) != new:
                raise ValueError("inconsistent shared endpoint")
            costs.append(Q(distance2(old, new), radius**2))
        displacements[name] = costs
        segment['ends'] = edge
    for mark in result['contacts']:
        p = point(mark['point'])
        mark['point'] = moves.get(p, p)
    lines = arg15_kylver.validate(case, result)
    return dict(ends=lines, squared_fractions=displacements, contacts=contacts(result))


def _tangent(u, v):
    d, s = angle(u, v)
    if not d:
        raise ValueError("expected acute line opening")
    return abs(Q(s, d))


def straight_x(cases, m, n):
    """One joint geometry. Only the intermediate support points differ by reader."""
    center = (39, 116)

    def tip(slope, y):
        return 39+slope*(y-116), y

    nw, se = tip(m, 27), tip(m, 199)
    ne, sw = tip(-n, 34), tip(-n, 196)
    tangent = _tangent(vector(nw, se), vector(ne, sw))
    results = {}
    for reader in "ABCD":
        name = reader+"/G88-A-07"
        edges = [(nw, center), (center, se), (ne, center), (center, sw)]
        if reader == 'A':
            edges = [edges[i] for i in (0, 2, 3, 1)]
        elif reader in 'BC':
            between = tip(-n, 49 if reader == 'B' else 60)
            edges[2:3] = [(ne, between), (between, center)]
        candidate = _propose(cases[name], edges)
        fan, *extra = candidate['contacts']
        if (any(not p['subdivision'] for p in extra)
                or len(fan['sectors']) != 4
                or any(abs(Q(s, d)) != tangent for d, s in fan['sectors'])):
            raise ValueError("inconsistent straight X")
        results[name] = candidate
    return dict(tangent=tangent, slopes=(m, n), placements=results)


def common(cases, tangent):
    """Two staves and a crossbar at 09, two through lines at each of 10 and 24."""
    k = Q(1, 10)
    m = (1-k*tangent)/(k+tangent)
    a = (Q(191, 20), Q(193, 2))
    run = (Q(171, 4)-8*k)/(1-k*m)
    b = (a[0]+run, a[1]+m*run)
    nine = [((3, 31), (Q(183, 10), 184)), ((Q(183, 4), 39), (Q(241, 4), 184)), (a, b)]
    h = Q(3, 25)
    slope = (1-h*tangent)/(h+tangent)
    ten = [((34-73*h, 40), (34+74*h, 187)), ((9, 113-25*slope), (59, 113+25*slope))]
    n = (tangent-Q(1, 3))/(1+tangent/3)
    joint = (45-15*n, 96)
    last = [s['ends'] for s in cases["E/G88-A-24"]['geometry']['segments'][:3]]
    last.extend([((12, 64), joint), (joint, (45+35*n, 146)), ((Q(175, 3), 71), (25, 171))])
    results = {}
    for name, edges in (("C/G88-A-09", nine), ("D/G88-A-09", nine),
                        ("D/G88-A-10", ten), ("E/G88-A-24", last)):
        proposal = _propose(cases[name], edges)
        lines = proposal['ends']
        contact_pairs = {'09': (('s1', 's3'), ('s2', 's3')),
                         '10': (('s1', 's2'),), '24': (('s5', 's6'),)}
        for i, j in contact_pairs[name[-2:]]:
            if _tangent(vector(*lines[i]), vector(*lines[j])) != tangent:
                raise ValueError("angle mismatch")
        results[name] = proposal
    return dict(tangent=tangent, slopes=(m, slope, n), placements=results)


def _rotation(v, radius):
    """Upper bound on tan of the direction error of a vector in a closed disk."""
    norm2 = v[0]**2 + v[1]**2
    if norm2 <= radius**2:
        raise ValueError("direction not bounded")
    return sqrt_up(Q(radius**2, norm2-radius**2), 1)


def enclosure(first, second):
    (u, r), (v, s) = first, second
    t = _tangent(u, v)
    a, b = _rotation(u, r), _rotation(v, s)
    if a*b >= 1:
        raise ValueError("rotation bound too wide")
    error = (a+b)/(1-a*b)
    if error >= t or error*t >= 1:
        raise ValueError("bound reaches an angle boundary")
    return (t-error)/(1+t*error), (t+error)/(1-t*error)


def _segments(case):
    return {s['id']: (*map(point, s['ends']), *case['radii'][s['id']])
            for s in case['geometry']['segments']}


def _x_chords(case):
    """Extract the four outer tips of a proposed continuous X by quadrant."""
    g = case['geometry']
    center = point(g['contacts'][0]['point'])
    inner = {point(c['point']) for c in g['contacts']}
    lines = _segments(case)
    radius = min(r for a, b, i, j in lines.values() for p, r in ((a, i), (b, j)) if p == center)
    tips = {}
    for a, b, i, j in lines.values():
        for p, r in ((a, i), (b, j)):
            if p in inner:
                continue
            x, y = vector(center, p)
            if min(abs(x), abs(y)) <= r+radius:
                raise ValueError("tip quadrant ambiguous")
            tips[x > 0, y > 0] = p, r

    def diagonal(right):
        a, i = tips[right, False]
        b, j = tips[not right, True]
        return vector(a, b), i+j

    return (diagonal(False), diagonal(True)), tips, center, radius


def _joint_cap(cases):
    """The same center must fit B and the two left tips must fit A."""
    _, tips, _, _ = _x_chords(cases['A/G88-A-07'])
    _, _, (x, y), r = _x_chords(cases['B/G88-A-07'])
    (u, top), i = tips[False, False]
    (v, bottom), j = tips[False, True]
    width = x+r-min(u-i, v-j)
    high, low = top+i, bottom-j
    if not high < y-r <= y+r < low:
        raise ValueError("overlapping vertical intervals")
    product = min((h-high)*(low-h) for h in (y-r, y+r))
    if product <= width**2:
        raise ValueError("opening may reach a right angle")
    return width*(low-high)/(product-width**2)


def bounds(cases):
    independent = {}
    for name, case in cases.items():
        if name.endswith('07'):
            independent[name] = enclosure(*_x_chords(case)[0])
        if name.endswith(('09', '10', '24')):
            lines = {k: (vector(p, q), i+j) for k, (p, q, i, j) in _segments(case).items()}
            if name.endswith('09'):
                for s in ('s1', 's2'):
                    independent[name+'-'+s] = enclosure(lines[s], lines['s3'])
            else:
                independent[name] = enclosure(*list(lines.values())[-2:])
    cap = _joint_cap(cases)
    joint = {}
    for target in ('07', '09-s1', '09-s2', '10', '24'):
        ranges = [interval for k, interval in independent.items() if k.endswith(target)]
        lo = max(a for a, _ in ranges)
        hi = min(b for _, b in ranges)
        joint[target] = (lo, min(hi, cap) if target == '07' else hi)
    return independent, cap, joint


def analyze(cases):
    independent, cap, joint = bounds(cases)
    xs = [straight_x(cases, Q(19, 60), Q(29, 82)), straight_x(cases, Q(10, 31), Q(29, 80))]
    others = [common(cases, t) for t in (Q(7, 5), Q(5, 3))]
    for name, (lo, hi) in joint.items():
        if not all(lo <= w['tangent'] <= hi for w in (xs if name == "07" else others)):
            raise ValueError("angle witness outside bounds")
    decisions = {}
    for i, j in combinations(joint, 2):
        if joint[i][1] < joint[j][0] or joint[j][1] < joint[i][0]:
            result = "separated"
        elif '07' not in (i, j):
            result = "common construction"
        else:
            result = "unresolved"
        decisions[i+'/'+j] = result
    stem = {}
    for reader in "EF":
        name = reader+"/G88-A-17"
        c = tiwaz_sensitivity.analyze(cases[name])['certificates']
        if not (c['opposite_sides'] and c['forward_projections']):
            raise ValueError("missing stem certificate")
        stem[name] = c
    return dict(per_reading=independent, joint_x_cap=cap, joint_tangents=joint,
                degrees={k: [f"{display((1, t)):.4f}" for t in pair] for k, pair in joint.items()},
                comparisons=decisions, straight_x=xs, common=others, stem=stem)
