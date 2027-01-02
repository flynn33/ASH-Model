"""Conditional endpoint tests on the two saved Kylver 17 junction readings."""
from fractions import Fraction
from math import isqrt


def _dot(v, w):
    return v[0]*w[0] + v[1]*w[1]


def _ceil_length(v):
    n = _dot(v, v)
    return isqrt(n - 1) + 1


def analyze(case):
    """Move the common apex alone for witnesses. Bound all endpoints for guarantees."""
    g, radii = case["geometry"], case["radii"]
    ids = ("s1", "s2", "s3")  # stem, left arm, right arm in E and F
    if (case["source"] != "atlas.json" or case["status"] != "recorded"
            or case["axes"] != "x right, y down" or g["units"] != "px"
            or g["gaps"] or len(g["contacts"]) != 1 or len(g["segments"]) != 3
            or radii.keys() != set(ids) or {s["id"] for s in g["segments"]} != set(ids)):
        raise ValueError("expected a complete three-run Kylver reading")
    contact = g["contacts"][0]
    apex = contact["point"]
    if (apex != [43, 22] or contact["alternatives"] != ["junction"]
            or sorted(contact["segments"]) != list(ids)):
        raise ValueError("expected the Kylver 17 junction")

    tips, limits, tip_limits = {}, {}, {}
    for segment in g["segments"]:
        key, ends = segment["id"], segment["ends"]
        if (len(ends) != 2 or ends.count(apex) != 1 or len(radii[key]) != 2
                or any(type(r) is not int or r < 0 for r in radii[key])):
            raise ValueError("expected two supported endpoints including the apex")
        i = ends.index(apex)
        tips[key] = ends[1-i].copy()
        limits[key] = radii[key][i]
        tip_limits[key] = radii[key][1-i]
    if [tips[key] for key in ids] != [[25, 181], [23, 49], [63, 43]]:
        raise ValueError("unexpected Kylver 17 tips")

    def vectors(point, ends):
        return [(ends[k][0]-point[0], ends[k][1]-point[1]) for k in ids]

    def measure(point, ends):
        dx, dy = point[0]-apex[0], point[1]-apex[1]
        if any(dx*dx + dy*dy > r*r for r in limits.values()):
            raise ValueError("apex displacement outside an incident disk")
        for sid in ids:
            dx, dy = (a-b for a, b in zip(ends[sid], tips[sid], strict=True))
            if dx*dx + dy*dy > tip_limits[sid]**2:
                raise ValueError("tip displacement outside its disk")
        _, left, right = vectors(point, ends)
        return dict(apex=point, left_squared=_dot(left, left),
                    right_squared=_dot(right, right), arm_dot=_dot(left, right))

    scenarios = dict(recorded=measure(apex.copy(), tips), left_shift=measure([39, 22], tips),
                     down_shift=measure([43, 26], tips))
    moved_tips = dict(s1=tips["s1"].copy(), s2=[23, 47], s3=[64, 43])
    joint = dict(tips=moved_tips, **measure([41, 25], moved_tips))
    stem, left, right = vectors(apex, tips)
    ds = sum(radii["s1"])
    minimum = isqrt(_dot(stem, stem)) - ds
    bounds = {"stem_min_length": minimum}
    for role, key, arm in (("left", "s2", left), ("right", "s3", right)):
        da = sum(radii[key])
        # Bilinearity and Cauchy-Schwarz give one bound for dot and determinant.
        error = da*_ceil_length(stem) + ds*_ceil_length(arm) + ds*da
        bounds[role] = dict(length_upper=_ceil_length(arm) + da, error_upper=error,
                            dot=_dot(stem, arm), det=stem[0]*arm[1] - stem[1]*arm[0])
    a, b = bounds["left"], bounds["right"]
    bounds.update(stem_longest=minimum > max(a["length_upper"], b["length_upper"]),
                  opposite_sides=a["det"] > a["error_upper"] and -b["det"] > b["error_upper"],
                  forward_projections=all(t["dot"] > t["error_upper"] for t in (a, b)))
    # With the tips held fixed, equal arms lie on a line and right angles on a circle.
    delta = _dot(left, left) - _dot(right, right)
    normal = [2*(r-l) for l, r in zip(left, right, strict=True)]
    n2 = _dot(normal, normal)
    midpoint = [(l+r)//2 for l, r in zip(tips["s2"], tips["s3"], strict=True)]
    center = [m-x for m, x in zip(midpoint, apex, strict=True)]
    # The two boundary intersections are the midpoint plus or minus
    # the half-chord rotated through 90 degrees. Check the supporting normals.
    tangent = [normal[1]//4, -normal[0]//4]
    candidates = [[c + sign*t for c, t in zip(center, tangent, strict=True)] for sign in (-1, 1)]
    joint_shift = min(candidates, key=lambda p: _dot(p, p))
    radial = [x-c for x, c in zip(joint_shift, center, strict=True)]
    if _dot(normal, joint_shift) > 0 or _dot(radial, joint_shift) > 0:
        raise ValueError("the two supporting planes do not certify a simultaneous limit")
    boundaries = dict(
        equal_arms_shift=[str(Fraction(-delta*n, n2)) for n in normal],
        equal_arms_distance_squared=str(Fraction(delta*delta, n2)),
        right_angle_center=midpoint, right_angle_radius_squared=n2//16,
        distance_to_center=isqrt(_dot(center, center)),
        simultaneous_limit_shift=joint_shift,
        simultaneous_limit_squared=_dot(joint_shift, joint_shift))
    return dict(fixed_tips=tips, scenarios=scenarios, certificates=bounds,
                fixed_tip_boundaries=boundaries, moving_tips=joint)
