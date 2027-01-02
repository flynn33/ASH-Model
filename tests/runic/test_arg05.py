from collections import Counter

from tools.runic import arg02, arg05


def test_overlay_parity_and_empty_result():
    a, b = arg02.controls()["S09"], arg02.controls()["S10"]
    assert arg05.combine(a, b, cancel=False)["remeasured"] == "111000001"
    assert arg05.combine(a, b, cancel=True)["remeasured"] == "101000000"
    empty = arg05.combine(a, a, cancel=True)
    assert empty["remeasured"] is None and empty["failure"] == "empty drawing"


def test_all_paths_and_errors():
    data = arg05.audit()
    states = {k: arg02.encode(v) for k, v in arg02.controls().items()}
    assert Counter(r["rule"] for r in data["overlays"]) == {"union": 276, "cancel": 276}
    history = {(k, "root"): v for k, v in states.items()}
    for row in data["paths"]:
        k = row["root"]
        parent = history[k, row["parent"]]
        assert int(parent, 2) ^ int(row["mask"], 2) == int(row["state"], 2)
        if row["parent"].endswith(row["message"]):
            assert states[k] == row["state"]
        history[k, row["path"]] = row["state"]
    assert len(history) == 24*21
    for key, state in states.items():
        raw = [row for row in data["damage"] if row["root"] == key and row["channel"] == "stored"]
        assert {int(r["received"], 2) ^ int(state, 2) for r in raw} == {1 << i for i in range(9)}
        assert all(r["outcome"] == "unique" for r in raw)
        assert arg05.recover(state, state, {state: [key, "copy"]}) == "state only"
    assert sum(r["channel"] != "stored" for r in data["damage"]) == 8*24+48


def test_edit_input_order_and_coordinate_storage():
    single = [((0, 0), (0, 2))]
    for lines in ([((0, 2), (0, 0))], [[[0, 0], [0, 2]]]):
        assert list(arg05.edits(lines)) == list(arg05.edits(single))
