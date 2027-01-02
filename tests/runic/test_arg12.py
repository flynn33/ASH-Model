from tools.runic import arg12


def test_paired_costs():
    data = arg12.audit()
    for d in (8, 9, 10):
        r = data[f"Q{d}"]
        assert r["vertices"] == 2**d and r["edges"] == d * 2**(d-1)
        assert r["trials"] == 8*d + 10*d*(d-1) + 8*d*(d-1)*(d-2)
        assert r["exact"] == 16+d
        assert r["loss"] == 10-d and r["penalized"] == 10+d
        assert not r["failures"]
    for key, case in data["plane"]["cases"].items():
        assert data["Q9"]["cases"][key]["loss"] == case["loss"]
        assert case["cube_edges"] is None
