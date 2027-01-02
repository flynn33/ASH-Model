# ARG-19 · Can an orbit select a missing ray?

**2 January 2027 · Exact feasibility check on the synthetic grid · Prediction study open**

[Study plan](../../plans/ARG-19.md) · [All candidate sets](orbit-check.csv) · [Python](../../../../tools/runic/arg19.py) · [Independent checks](../../../../tests/runic/test_arg19.py)

**An independently supplied orbit permits at most one missing ray. Using the visible fragment's own orbit rejects every candidate.** This calculation uses the existing [eight-ray convention](../controls/protocol.md) only. It needs neither a hidden answer nor an empirical choice of features.

## Derivation

Keep a nonempty proper subset of the eight rays. Generate each possible completion by adding one absent ray and recomputing parity. It differs from the visible state at two coordinates, the added ray and bit 9. Two different completions also differ at exactly two coordinates, the two candidate rays, because their parity agrees.

Two distinct members of a single ASH orbit must differ at four or more coordinates by the [minimum distance of the code](../../MATHEMATICS.md). Consequently all of these completions occupy different orbits and none occupies the visible orbit. An external orbit constraint can leave zero or one candidate. Deriving the required orbit from the hidden target would give the predictor information it is supposed to recover.

## Exhaustive check

Each row gives one visible state, its own orbit representative and the number of absent rays. Each of the 16 remaining columns supplies a possible orbit. The cell contains the restored ray index, from 1 to 8, or a dash for no admissible candidate. Read binary strings as text.

| Quantity | Count |
|---|---:|
| Nonempty, incomplete visible drawings | 254 |
| Visible drawing and supplied orbit combinations | 4,064 |
| Combinations admitting one ray | 1,016 |
| Combinations admitting none | 3,048 |
| Combinations admitting two or more | 0 |

For each choice of missing ray, the other seven slots allow $2^7-1$ nonempty subsets. This gives $8(2^7-1)=1,016$ distinct feasible cells. The resulting one-quarter fraction describes an exhaustive table with equal weight per cell. It has no observed answers and gives no prediction accuracy.

## Consequence for a blind challenge

Require evidence for any external orbit assignment from permitted inputs alone. Keep the predictions from the same generator without filtering, the nearest-form comparison and every abstention. This finite check leaves the original ARG-14 submissions untouched. A historical challenge still requires an approved map, a frozen model, an independent custodian and unused cases.

~~~sh
python3.12 -m tools.runic.arg19 --check
python3.12 -m pytest tests/runic/test_arg19.py
~~~

The generator compares minimum orbit representatives. The tests independently check the syndrome of each completed state and all 16 column labels. No learned threshold or numerical tolerance is involved.
