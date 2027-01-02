"""Compare the paired star reconstructions under a common search budget."""
from .arg07 import CALIBRATION, cube_edges, fit, reconstruct, targets


def audit():
    drawings = targets()
    results = {}
    for d, planar in ((8, False), (9, False), (10, False), (9, True)):
        learned = fit(CALIBRATION, d, planar=planar)
        cases = {key: reconstruct(learned, lines) for key, lines in drawings.items()}
        failed = [key for key, c in cases.items() if c["failure"]]
        loss = sum(c["loss"] for c in cases.values()) if not failed else None
        results[learned["model"]] = dict(
            training=learned, vertices=None if planar else 1 << d,
            edges=None if planar else sum(1 for _ in cube_edges(d)), admissible=d,
            cases=cases, failures=failed, exact=sum(c.get("loss") == 0 for c in cases.values()),
            loss=loss, penalized=None if failed else loss+learned["parameters"],
            trials=sum(c["trials"] for c in cases.values()))
    for name in drawings:
        model, plane = [results[m]["cases"][name] for m in ("Q9", "plane")]
        if any(model[k] != plane[k] for k in model if k != "cube_edges"):
            raise ValueError("planar equivalence check failed")
    return results
