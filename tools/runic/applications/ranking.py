"""ARG-26 C. A fixed operator pool with training on the register and disjoint test families."""
from dataclasses import dataclass
from itertools import pairwise, product
import json
from statistics import median
from time import perf_counter

import numpy as np

from ash_model.bits import bits_to_int
from ash_model.branching import generate_branch_tree, leaf_nodes
from ash_model.pipeline import map_patch
from ash_model.reconstruction import block_mean_downsample
from tools.runic.geometry.release import STUDIES, table


def diagrams():
    drawings = json.loads((STUDIES.parent / "register/v1/drawings.json").read_bytes())
    for i in range(1, 26):
        key = f"I{i:02}"
        yield "register", key, drawings[key]["coordinates"]

    for i, (m, n, skew) in enumerate(product((3, 4, 5), (2, 3), (0, 1)), 1):
        mesh = [((4*x, 0), (4*x + skew*(n-1), 4*(n-1))) for x in range(m)]
        mesh.extend(((skew*y, 4*y), (4*(m-1) + skew*y, 4*y)) for y in range(n))
        yield "mesh", f"M{i:02}", mesh

    for i, (n, width) in enumerate(product(range(3, 7), (2, 3, 4)), 1):
        points = [(width*((k+1)//2), 3*(k//2)) for k in range(2*n+1)]
        yield "stairs", f"S{i:02}", list(pairwise(points))

    for i, (a, b, c) in enumerate(product((3, 4, 5), (2, 3), (1, 2)), 1):
        tree = [((0, 4), (0, 0))]
        for side in (-a, a):
            tree.append(((0, 0), (side, -b)))
            tree.extend(((side, -b), (side + delta, -b-3)) for delta in (-c, c))
        yield "tree", f"T{i:02}", tree


def render(lines, width, offset):
    """Center the complete drawing on a 40-pixel span, sampling round-ended strokes."""
    xy = np.array(lines, dtype=float)
    lo, hi = xy.min(axis=(0, 1)), xy.max(axis=(0, 1))
    xy = (xy - (lo + hi)/2) * (40 / max(hi-lo)) + 24 + offset
    y, x = (np.indices((192, 192)) + 0.5) / 4
    image = np.zeros_like(x, dtype=bool)
    for a, b in xy:
        dx, dy = b - a
        u, v = x-a[0], y-a[1]
        t = np.clip((u*dx + v*dy)/(dx*dx + dy*dy), 0, 1)
        image |= (u-t*dx)**2 + (v-t*dy)**2 <= (width/2)**2 + 1e-12
    return image.reshape(48, 4, 48, 4).mean(axis=(1, 3))


def ring(mask):
    padded = np.pad(mask, 1)
    h, w = mask.shape
    return np.stack([padded[y:y+h, x:x+w] for y, x in
                     ((0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0), (0, 0))])


def contacts(source):
    """Approximate turns by two occupied ring groups without a diametric pair."""
    ink = source >= 0.25
    neighbors = ring(ink)
    groups = (neighbors & ~np.roll(neighbors, 1, axis=0)).sum(axis=0)
    opposite = (neighbors[:4] & neighbors[4:]).any(axis=0)
    turn = ink & (groups == 2) & ~opposite
    joint = ink & (groups >= 3)
    masks = (ink & (groups == 1), ink & (groups == 2) & opposite, turn, joint,
             joint & ring(joint).any(axis=0))
    ratios = [m.sum()/max(1, ink.sum()) for m in masks]
    density = np.array([t.sum()/max(1, k.sum()) for t, k in
                        zip(np.split(turn, 4), np.split(ink, 4), strict=True)])
    return ratios, density


def path_prior(leaves, q):
    totals = np.zeros(16)
    for node in leaves:
        weight = node.weight
        for action, value in zip(node.path, q, strict=True):
            weight *= 2 - value if action == "0" else 1 + value
        totals[bits_to_int(node.message)] += weight
    return totals / totals.sum()


@dataclass(frozen=True)
class Observation:
    family: str
    source: str
    width: float
    offset: float
    patch: np.ndarray
    candidates: tuple
    truth: np.ndarray

    @property
    def case(self):
        return dict(family=self.family, source=self.source, width=self.width, offset=self.offset)

    def errors(self):
        return np.array([np.mean((c.reconstruction - self.truth)**2) for c in self.candidates])


def observations():
    for family, name, lines in diagrams():
        for width, offset in product((1.5, 3.0), (0, 0.5)):
            target = render(lines, width, offset)
            patch = block_mean_downsample(target)
            mapped = map_patch(patch)
            pool = sorted(mapped.candidates, key=lambda c: c.message)
            top = int(np.argmax([c.total_score for c in pool]))
            if pool[top].message != mapped.selected[0].message:
                raise ValueError("default winner differs from reference")
            if [bits_to_int(c.message) for c in pool] != list(range(16)):
                raise ValueError("incomplete message set")
            yield Observation(family, name, width, offset, patch, tuple(pool), target)


def descriptors(patch):
    edge = []
    for axis in (0, 1):
        grad = np.abs(np.diff(patch, axis=axis))
        edge.extend((grad.mean(), (grad**2).mean()))
    ratios, q = contacts(patch)
    return np.array(edge + ratios), q


def ridge(x, gains):
    """Standardize on training rows only and leave the intercept unpenalized."""
    center, spread = x.mean(axis=0), x.std(axis=0)
    spread[spread == 0] = 1
    z = (x - center) / spread
    intercept = gains.mean(axis=0)
    coef = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (gains - intercept))
    return lambda row: intercept + ((row - center) / spread) @ coef


def fit(training):
    errors = np.stack([row.errors() for row in training])
    gains = errors[:, :1] - errors
    features = np.stack([descriptors(row.patch)[0] for row in training])
    edge = ridge(features[:, :4], gains)
    geo = ridge(features, gains)
    fixed = gains.mean(axis=0)
    scale = 0.1 * gains.max(axis=1).mean()
    # The default tree's paths, weights and messages are independent of its anchor.
    leaves = leaf_nodes(generate_branch_tree((0,)*9))

    def predict(patch, candidates):
        x, q = descriptors(patch)
        prediction = geo(x)
        priors = dict(weighted=np.array([c.prior_weight for c in candidates]),
                      mean=path_prior(leaves, np.repeat(q.mean(), 4)),
                      ordered=path_prior(leaves, q))
        return dict(default=np.array([c.total_score for c in candidates]), fixed=fixed,
                    edge=edge(x[:4]), geometry=prediction,
                    **{name: prediction + scale*np.log(p) for name, p in priors.items()})

    return predict, scale


def summarize(rows, methods):
    """Paired counts are per base drawing, after averaging its four variants."""
    output = {}
    for family in ("mesh", "stairs", "tree", "all"):
        sub = [r for r in rows if family == "all" or r["family"] == family]
        names = sorted({r["source"] for r in sub})
        mse = {m: np.array([np.mean([r[m+"_mse"] for r in sub if r["source"] == name])
                           for name in names]) for m in methods}
        def compare(m, ref):
            d = mse[m] - mse[ref]
            return dict(wins=int(sum(d < -1e-12)), ties=int(sum(abs(d) <= 1e-12)),
                        losses=int(sum(d > 1e-12)))
        output[family] = dict(sources=len(names), renders=len(sub), methods={
            m: dict(mean_mse=round(float(mse[m].mean()), 12),
                    oracle_gap=round(float((mse[m] - mse["oracle"]).mean()), 12),
                    covered=len(sub), versus={ref: compare(m, ref)
                                              for ref in ("default", "fixed", "edge", "geometry", "mean")})
            for m in methods})
    return output


def benchmark_inputs():
    cases = list(observations())
    train = [r for r in cases if r.family == "register"]
    test = [r for r in cases if r.family != "register"]
    predict, scale = fit(train)
    return train, test, predict, scale


def benchmark(repeats=3):
    """Median seconds, kept out of byte-reproducible outputs."""
    _, test, predict, _ = benchmark_inputs()
    def elapsed(fn):
        times = []
        for _ in range(repeats):
            start = perf_counter()
            for row in test:
                fn(row)
            times.append(perf_counter() - start)
        return median(times)
    return dict(repeats=repeats, renders=len(test),
                reference_pipeline=elapsed(lambda r: map_patch(r.patch)),
                additional_joint_scores=elapsed(lambda r: predict(r.patch, r.candidates)))


def run():
    train, test, predict, scale = benchmark_inputs()
    forecasts = [predict(row.patch, row.candidates) for row in test]
    methods = (*forecasts[0], "oracle")
    rows, detail = [], []
    for row in train:
        for i, mse in enumerate(row.errors()):
            detail.append(dict(**row.case, message=f"{i:04b}", mse=round(float(mse), 12)))
    for row, scores in zip(test, forecasts, strict=True):
        errors = row.errors()
        result = row.case
        for m, values in dict(scores, oracle=-errors).items():
            if not np.isfinite(values).all():
                raise ValueError(f"nonfinite {m} ranking for {row.source}")
            chosen = int(np.argmax(values if m == "default" else np.round(values, 12)))
            result[m] = f"{chosen:04b}"
            result[m+"_mse"] = round(float(errors[chosen]), 12)
        result["distinct_images"] = len({c.reconstruction.tobytes() for c in row.candidates})
        result["ordered_scores_changed"] = bool(np.max(abs(scores["mean"]-scores["ordered"])) > 1e-12)
        result["geometry_scores_changed"] = bool(np.max(abs(scores["edge"]-scores["geometry"])) > 1e-12)
        rows.append(result)
        for i, mse in enumerate(errors):
            detail.append(dict(**row.case, message=f"{i:04b}", mse=round(float(mse), 12)))
    summary = dict(train_sources=len({r.source for r in train}), train_renders=len(train),
                   prior_scale=round(float(scale), 12), evaluation=summarize(rows, methods),
                   distinct_image_counts=sorted({r["distinct_images"] for r in rows}),
                   ordered_scores_changed=sum(r["ordered_scores_changed"] for r in rows),
                   geometry_scores_changed=sum(r["geometry_scores_changed"] for r in rows))
    return {"ranking.csv": table(rows), "ranking-candidates.csv": table(detail),
            "ranking-summary.json": json.dumps(summary, indent=2, allow_nan=False) + "\n"}
