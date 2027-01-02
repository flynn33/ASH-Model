"""Audit a finite list of joint witnesses. No historical map or continuous solver."""
import argparse
from dataclasses import dataclass
from fractions import Fraction

from .arg02 import payload


@dataclass(frozen=True)
class Witness:
    key: str
    bits: str | None = None
    rejected: str | None = None
    unknown: str | None = None

    def __post_init__(self):
        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("missing witness ID")
        outcomes = [x for x in (self.bits, self.rejected, self.unknown) if x is not None]
        if len(outcomes) != 1 or not isinstance(outcomes[0], str) or not outcomes[0].strip():
            raise ValueError("provide exactly one payload, rejection reason or unknown reason")
        if self.bits is not None:
            payload(self.bits)


def audit(cases, *, exhaustive=False):
    """A claim of exhaustive coverage applies only to the caller's finite domain."""
    if type(exhaustive) is not bool:
        raise ValueError("exhaustive must be boolean")
    seen, states, rejected, unknown = set(), {}, {}, {}
    for case in cases:
        if not isinstance(case, Witness) or case.key in seen:
            raise ValueError("distinct witnesses required")
        seen.add(case.key)
        if case.bits is not None:
            states.setdefault(payload(case.bits), []).append(case.key)
        elif case.rejected is not None:
            rejected[case.key] = case.rejected
        else:
            unknown[case.key] = case.unknown

    flags = []
    if len(states) > 1:
        flags.append("variable")
    if states and rejected:
        flags.append("acceptance varies")
    if not exhaustive or unknown or not seen:
        flags.append("unresolved")
    if not flags:
        flags.append("stable" if states else "always rejected")
    varying = [i+1 for i in range(8) if len({s[i] for s in states}) > 1]
    return dict(flags=flags, varying_bits=varying, states=states, rejected=rejected,
                unknown=unknown, exhaustive=exhaustive)


def shared_point(unit=1):
    """Toy labelled intervals share a single movable point. Only three sites exist."""
    if type(unit) not in (int, Fraction) or unit <= 0:
        raise ValueError("positive rational unit required")
    radius = unit
    for name, x in (("left", -radius), ("middle", 0), ("right", radius)):
        left, right = x - (-2*unit), 2*unit - x
        bits = "".join("1" if length > 2*unit else "0" for length in (left, right))
        yield Witness(name, bits=bits+"000000")


def check():
    expected = {"010000001": ["left"], "000000000": ["middle"], "100000001": ["right"]}
    for unit in (Fraction(1, 7), 1, 13):
        result = audit(shared_point(unit), exhaustive=True)
        if result["states"] != expected or result["varying_bits"] != [1, 2]:
            raise ValueError("inconsistent shared endpoint")
    for n in range(256):
        case = Witness(str(n), bits=f"{n:08b}")
        row = audit([case], exhaustive=True)
        expected_state = f"{(n << 1) + n.bit_count() % 2:09b}"
        if row["flags"] != ["stable"] or row["states"] != {expected_state: [case.key]}:
            raise ValueError("singleton parity mismatch")
    rejected = Witness("no-run", rejected="zero-length interval")
    if audit([rejected], exhaustive=True)["flags"] != ["always rejected"]:
        raise ValueError("rejection not preserved")
    if audit([], exhaustive=True)["flags"] != ["unresolved"]:
        raise ValueError("empty domain accepted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.parse_args()
    check()
    print("Verified finite witnesses, shared endpoint at three scales and 256 parity extensions")
