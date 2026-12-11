"""Where should a fault alarm's threshold come from: a separate healthy run, or the first minutes of the same run?

Data: SKAB, the Skoltech Anomaly Benchmark (Katser & Kozitsin, 2020): a real water-circulation test rig with
8 sensors (vibration, current, pressure, temperature, voltage, flow) at 1 Hz; 34 labelled experiments (valve closures,
rotor imbalance, cavitation, leaks...) plus one anomaly-free run. Read from github.com/waico/SKAB at run time.

Detectors: largest absolute z-score over sensors, Hotelling T^2, isolation forest, PCA residual.
Each is calibrated two ways, with the alarm threshold at the 99th percentile of its reference scores:
  global - fitted on the separate anomaly-free run;
  local  - fitted on the first 400 points of each experiment (SKAB's protocol: these are fault-free).
Per experiment (scored after the first 400 points): F1, false-alarm rate on normal points, missed-fault rate, and
delay from the first faulty point to the first alarm. Paired comparison of local vs global over the 34 experiments.
"""
from __future__ import annotations

import argparse, io, json, urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

TREE = "https://api.github.com/repos/waico/SKAB/git/trees/master?recursive=1"
RAW = "https://raw.githubusercontent.com/waico/SKAB/master/"
SENSORS = ["Accelerometer1RMS", "Accelerometer2RMS", "Current", "Pressure", "Temperature", "Thermocouple", "Voltage",
           "Volume Flow RateRMS"]
WARM = 400


def read_csv(text: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(text), sep=";")
    return df.sort_values("datetime").reset_index(drop=True)


def download(cache: Path):
    cache.mkdir(parents=True, exist_ok=True)
    tree = json.load(urllib.request.urlopen(TREE, timeout=120))["tree"]
    paths = sorted(t["path"] for t in tree if t["path"].startswith("data/") and t["path"].endswith(".csv"))
    out = {}
    for p in paths:
        f = cache / p.replace("/", "__")
        if not f.exists():
            f.write_text(urllib.request.urlopen(RAW + p, timeout=120).read().decode())
        out[p] = read_csv(f.read_text())
    return out


class Detector:
    def __init__(self, kind: str, seed: int = 0):
        self.kind, self.seed = kind, seed

    def fit(self, X):
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-9
        Z = (X - self.mu) / self.sd
        if self.kind == "t2":
            self.icov = np.linalg.pinv(np.cov(Z, rowvar=False))
        elif self.kind == "pca":
            _, _, vt = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
            self.V = vt[:3].T
        elif self.kind == "iforest":
            from sklearn.ensemble import IsolationForest
            self.m = IsolationForest(n_estimators=200, random_state=self.seed).fit(Z)
        self.thr = np.quantile(self.score(X), 0.99)
        return self

    def score(self, X):
        Z = (X - self.mu) / self.sd
        if self.kind == "zmax":
            return np.abs(Z).max(1)
        if self.kind == "t2":
            return np.einsum("ij,jk,ik->i", Z, self.icov, Z)
        if self.kind == "pca":
            return ((Z - Z @ self.V @ self.V.T) ** 2).sum(1)
        return -self.m.score_samples(Z)

    def alarms(self, X):
        return (self.score(X) > self.thr).astype(int)


def metrics(y, a):
    tp = int(((a == 1) & (y == 1)).sum()); fp = int(((a == 1) & (y == 0)).sum()); fn = int(((a == 0) & (y == 1)).sum())
    p = tp / (tp + fp) if tp + fp else 0.0; r = tp / (tp + fn) if tp + fn else 0.0
    first = np.flatnonzero(y == 1)
    delay = None
    if len(first):
        hits = np.flatnonzero((a == 1) & (np.arange(len(a)) >= first[0]))
        delay = int(hits[0] - first[0]) if len(hits) else None
    return {"f1": 2 * p * r / (p + r) if p + r else 0.0, "precision": p, "recall": r,
            "false_alarm_rate": fp / max(int((y == 0).sum()), 1), "detected": delay is not None, "delay_s": delay}


def study(data: dict, kinds=("zmax", "t2", "iforest", "pca"), seed=0):
    free = [k for k in data if "anomaly-free" in k]
    exps = [k for k in data if k not in free and "anomaly" in data[k].columns]
    ref = data[free[0]][SENSORS].to_numpy(float) if free else None
    rows = []
    for k in kinds:
        g = Detector(k, seed).fit(ref) if ref is not None else None
        for e in exps:
            df = data[e]; X = df[SENSORS].to_numpy(float); y = df["anomaly"].to_numpy(int)
            loc = Detector(k, seed).fit(X[:WARM])
            Xt, yt = X[WARM:], y[WARM:]
            for cal, det in (("global", g), ("local", loc)):
                if det is None:
                    continue
                rows.append({"detector": k, "calibration": cal, "experiment": e, "group": e.split("/")[1],
                             "n": len(yt), "fault_share": float(yt.mean()), **metrics(yt, det.alarms(Xt))})
    return pd.DataFrame(rows)


def summarise(df: pd.DataFrame, n_boot=2000, seed=0):
    rng = np.random.default_rng(seed); out = {}
    for k, g in df.groupby("detector"):
        s = {}
        for cal, h in g.groupby("calibration"):
            s[cal] = {m: float(h[m].mean()) for m in ("f1", "precision", "recall", "false_alarm_rate")}
            s[cal]["detected_share"] = float(h.detected.mean())
            s[cal]["median_delay_s"] = float(h.delay_s.dropna().median()) if h.delay_s.notna().any() else None
        if {"global", "local"} <= set(g.calibration):
            p = g.pivot(index="experiment", columns="calibration", values="f1")
            d = (p["local"] - p["global"]).to_numpy()
            b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n_boot)]
            s["local_minus_global_f1"] = {"mean": float(d.mean()), "lo": float(np.quantile(b, .025)),
                                          "hi": float(np.quantile(b, .975)), "local_better": int((d > 0).sum()), "n": len(d)}
            fa = g.pivot(index="experiment", columns="calibration", values="false_alarm_rate")
            s["false_alarm_global_over_10pct"] = int((fa["global"] > 0.10).sum())
        out[k] = s
    e = df.drop_duplicates("experiment")
    out["always_alarm_f1"] = float((2 * e.fault_share / (1 + e.fault_share)).mean())   # alarm on every point
    return out


def figure(df: pd.DataFrame, out: Path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    kinds = ["zmax", "t2", "iforest", "pca"]; names = {"zmax": "Max z-score", "t2": "Hotelling T²", "iforest": "Isolation forest", "pca": "PCA residual"}
    col = {"global": "#c62828", "local": "#1f5fb4"}
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3)); x = np.arange(len(kinds)); w = .38
    for i, cal in enumerate(("global", "local")):
        g = df[df.calibration == cal].groupby("detector")
        ax[0].bar(x + (i - .5) * w, [g.f1.mean()[k] for k in kinds], w - .03, color=col[cal],
                  label="healthy run (global)" if cal == "global" else "first 400 s of the run (local)")
        ax[1].bar(x + (i - .5) * w, [g.false_alarm_rate.mean()[k] for k in kinds], w - .03, color=col[cal])
    e = df.drop_duplicates("experiment"); base = float((2 * e.fault_share / (1 + e.fault_share)).mean())
    ax[0].axhline(base, color="#7cc96f", ls="--", lw=1.5, label=f"alarm on every point ({base:.2f})")
    ax[0].set_title("Mean F1 over 34 experiments"); ax[0].set_ylim(0, 1); ax[1].set_title("Mean false-alarm rate on normal points")
    ax[1].axhline(0.01, color="#7cc96f", ls="--", lw=1.5, label="1% target of the threshold"); ax[1].legend(frameon=False, fontsize=8, loc="upper right")
    for a in ax:
        a.set_xticks(x, [names[k] for k in kinds], fontsize=9); a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="y", alpha=.3); a.set_axisbelow(True)
    ax[0].legend(frameon=False, fontsize=8, loc="upper left"); ax[1].set_ylim(0, 1.15)
    fig.tight_layout(); fig.savefig(out / "skab_calibration.png", dpi=150)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="results"); ap.add_argument("--cache", default="skab_cache")
    a = ap.parse_args(argv); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    data = download(Path(a.cache))
    print(len(data), "files:", sorted({k.split("/")[1] for k in data}), flush=True)
    df = study(data)
    df.to_csv(out / "per_experiment.csv", index=False)
    s = {"n_experiments": int(df.experiment.nunique()), "files": sorted(data), "detectors": summarise(df)}
    (out / "summary.json").write_text(json.dumps(s, indent=1))
    figure(df, out)
    print(json.dumps({k: {c: round(v[c]["f1"], 3) for c in ("global", "local") if c in v}
                      for k, v in s["detectors"].items() if isinstance(v, dict)}, indent=1))


if __name__ == "__main__":
    main()
