"""Cross-check uniform scaling directly against each saved straight-line reading."""
from copy import deepcopy
from fractions import Fraction
from itertools import combinations_with_replacement
import json

from tools.runic.scale_geometry import DATA, scale


def readings():
    result = {}
    for name in ("machine", "atlas", "illustrations", "grumpan", "lundberg"):
        data = json.loads((DATA / f"{name}.json").read_bytes())
        for label, reader in data.get("readers", data).items():
            for case in reader["cases"]:
                key = label, case["form_id"]
                assert key not in result
                result[key] = case["geometry"]
    assert len(result) == 52
    return result


def test_endpoint_equations_preserve_every_gap_and_contact():
    center = (Fraction(-7, 3), Fraction(13, 11))
    for key, geometry in readings().items():
        original = deepcopy(geometry)
        for n, d in ((2, 17), (37, 5)):
            new = scale(geometry, Fraction(n, d), origin=center)
            assert geometry == original and new is not geometry, key
            assert new.keys() == original.keys() and new["units"] == original["units"], key
            for group in ("segments", "gaps", "contacts"):
                field = "point" if group == "contacts" else "ends"
                for before, after in zip(original[group], new[group], strict=True):
                    # Everything except coordinates must survive, including both graph alternatives.
                    assert {**after, field: before[field]} == before, key
                    points = [(before[field], after[field])] if field == "point" else zip(
                        before[field], after[field], strict=True)
                    for p, q in points:
                        if p is None:
                            assert q is None, key
                            continue
                        for x, y, c in zip(p, q, center, strict=True):
                            assert d*y + (n-d)*c == n*Fraction(str(x)), key


def test_segment_pairs_keep_angles_and_signed_area_about_an_endpoint():
    def vectors(geometry):
        for segment in geometry["segments"]:
            (x, y), (u, v) = segment["ends"]
            yield u-x, v-y

    n, d = 31, 23
    for key, geometry in readings().items():
        center = tuple(geometry["segments"][0]["ends"][0])
        new = scale(geometry, Fraction(n, d), origin=center)
        assert tuple(new["segments"][0]["ends"][0]) == center, key
        paired = zip(vectors(geometry), vectors(new), strict=True)
        for ((x, y), (a, b)), ((u, v), (c, e)) in combinations_with_replacement(paired, 2):
            # The common positive multiplier preserves atan2(det, dot), including handedness.
            assert d*d*(a*c + b*e) == n*n*(x*u + y*v), key
            assert d*d*(a*e - b*c) == n*n*(x*v - y*u), key
