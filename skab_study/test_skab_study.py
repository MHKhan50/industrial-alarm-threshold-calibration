import numpy as np, pandas as pd
import skab_study as s


def fake_run(seed, shift=0.0, fault=True, n=1200):
    rng = np.random.default_rng(seed)
    X = rng.normal(0, 1, (n, len(s.SENSORS))) + shift
    y = np.zeros(n, int)
    if fault:
        X[800:1000, 2] += 6; y[800:1000] = 1
    df = pd.DataFrame(X, columns=s.SENSORS)
    df["datetime"] = pd.date_range("2020-01-01", periods=n, freq="s").astype(str)
    df["anomaly"] = y; df["changepoint"] = 0
    return df


def test_metrics_delay():
    y = np.array([0, 0, 1, 1, 1, 0]); a = np.array([0, 1, 0, 1, 0, 0])
    m = s.metrics(y, a)
    assert m["delay_s"] == 1 and abs(m["false_alarm_rate"] - 1 / 3) < 1e-9


def test_local_beats_global_when_baseline_shifts():
    data = {"data/anomaly-free/anomaly-free.csv": fake_run(0, fault=False).drop(columns=["anomaly", "changepoint"])}
    for i in range(4):
        data[f"data/valve1/{i}.csv"] = fake_run(i + 1, shift=3.0)
    df = s.study(data, kinds=("zmax", "pca"))
    summ = s.summarise(df, n_boot=100)
    assert summ["zmax"]["local"]["f1"] > summ["zmax"]["global"]["f1"]
    assert summ["zmax"]["global"]["false_alarm_rate"] > 0.5
