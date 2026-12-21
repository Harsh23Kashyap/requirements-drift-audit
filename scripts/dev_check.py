"""Development slice (product task only), run before the seal: structural checks, observed
shares, and the discriminating-power check for the planned extension."""
import json
import os
import sys

from common import PKG, load, to_jsonable, un, np
from prt import integrity

OUT = os.path.join(PKG, "results", "dev", "product-dev-check.json")


def main():
    n_perm, n_boot, seed = 1000, 1000, 20261209
    app, meets, spec, checks = load(["product"])
    diffs = np.stack([un.cell_diffs(a, m) for a, m in zip(app, meets)])
    rng = np.random.default_rng(seed)
    null = np.stack([un.null_regression_rates(a, m, n_perm, rng) for a, m in zip(app, meets)])
    point = un.summary(un.shares(diffs, null, spec, np.ones(spec.shape[::2])))
    draws = un.cluster_bootstrap(diffs, null, spec, n_boot, rng)
    keys = ["observed_unspecified", "observed_specified", "excess_unspecified", "excess_specified",
            "excess_difference", "excess_ratio", "observed_ratio"]
    finite = {k: float(np.mean(np.isfinite([d[k] for d in draws]))) for k in keys}
    intervals = {k: un.percentile_interval([d[k] for d in draws if np.isfinite(d[k])]) for k in keys}
    cells = {"unspecified": int((~np.broadcast_to(spec[:, None], diffs.shape)).sum()),
             "specified": int(np.broadcast_to(spec[:, None], diffs.shape).sum())}
    counts = {"unspecified": int(((diffs < -0.2) & ~np.broadcast_to(spec[:, None], diffs.shape)).sum()),
              "specified": int(((diffs < -0.2) & np.broadcast_to(spec[:, None], diffs.shape)).sum())}
    rec = {"slice": "product", "n_perm": n_perm, "n_boot": n_boot, "seed": seed, "checks": checks,
           "cells": cells, "regressed_cells": counts, "point": point, "intervals_95": intervals,
           "share_of_draws_finite": finite}
    with integrity.open_new(OUT) as f:
        json.dump(to_jsonable(rec), f, indent=1)
    print(json.dumps(to_jsonable(rec), indent=1))


if __name__ == "__main__":
    sys.exit(main())
