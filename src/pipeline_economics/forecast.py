"""Direct horizons with delayed labels and fixed hyperparameters."""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import ElasticNet, LinearRegression
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.arima.model import ARIMA


def predict(y, h, ml=False):
    X = np.lib.stride_tricks.sliding_window_view(y, 12)
    z = StandardScaler().fit(X[:-h])
    train = z.transform(X[:-h])
    test = z.transform(X[-1:])
    target = y[11 + h :]
    result = {
        "mean": y.mean(),
        "walk": y[-1],
        "seasonal": y[h - 13],
        "arima": ARIMA(y, order=(1, 0, 0)).fit().forecast(h)[-1],
    }
    models = {
        "AR": LinearRegression(),
        "elastic": ElasticNet(alpha=0.3),
        "forest": RandomForestRegressor(
            n_estimators=40, min_samples_leaf=5, random_state=9
        ),
    }
    if ml:
        import torch
        from torch import nn
        from xgboost import XGBRegressor

        models["XGB"] = XGBRegressor(
            n_estimators=30, max_depth=2, n_jobs=1, random_state=7
        )
        torch.manual_seed(9)
        torch.set_num_threads(1)
        net = nn.Sequential(nn.Linear(12, 8), nn.Tanh(), nn.Linear(8, 1))
        opt = torch.optim.Adam(net.parameters(), lr=0.02)
        for _ in range(50):
            opt.zero_grad()
            loss = (
                (
                    net(torch.Tensor(train)).flatten()
                    - torch.Tensor(target - target.mean())
                )
                ** 2
            ).mean()
            loss.backward()
            opt.step()
        result["MLP"] = net(torch.Tensor(test)).item() + target.mean()
    for name, m in models.items():
        result[name] = m.fit(train, target).predict(test)[0]
    return result


def forecast(x, out, ml=False):
    s = x.Discount.dropna()
    if len(s) < 120 or s.asfreq("MS").isna().any():
        return
    y = s.to_numpy()
    rows = []
    for end in range(max(96, len(s) - 60), len(s), 3):
        for h in [1, 3, 6, 12]:
            if end + h > len(s):
                continue
            actual = y[end + h - 1]
            for name, f in predict(y[:end], h, ml).items():
                error = actual - f
                rows.append(
                    {
                        "origin": s.index[end - 1],
                        "date": s.index[end + h - 1],
                        "h": h,
                        "model": name,
                        "actual": actual,
                        "forecast": f,
                        "MAE": abs(error),
                        "RMSE": error**2,
                        "MASE": abs(error) / np.mean(abs(np.diff(y[:end]))),
                        "direction": float(
                            np.sign(actual - y[end - 1]) == np.sign(f - y[end - 1])
                        ),
                    }
                )
    df = pd.DataFrame(rows)
    from .scoring import scores

    scores(df, out)
