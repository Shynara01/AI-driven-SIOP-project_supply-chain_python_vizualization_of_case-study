import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).parent / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
fig1_path = OUT_DIR / "lead_time_anomalies.png"
fig2_path = OUT_DIR / "risk_outlook_30d.png"
csv_hist_path = OUT_DIR / "lead_time_history_with_anomalies.csv"
csv_risk_path = OUT_DIR / "risk_outlook_30d.csv"
csv_actions_path = OUT_DIR / "autonomous_adjustments_4w.csv"

np.random.seed(7)
days_history = 210
dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days_history, freq="D")

trend = np.linspace(12, 15, days_history)  # slow drift
seasonality = 0.8 * np.sin(2 * np.pi * np.arange(days_history) / 7)
noise = np.random.normal(0, 0.6, size=days_history)
lead_time = trend + seasonality + noise

anomaly_idx = np.random.choice(np.arange(25, days_history-10), size=10, replace=False)
lead_time[anomaly_idx] += np.random.uniform(3, 7, size=len(anomaly_idx))

hist = pd.DataFrame({"date": dates, "lead_time_days": lead_time}).set_index("date")

#  Anomaly 
use_iforest = True
try:
    from sklearn.ensemble import IsolationForest  # may not be available on 3.13 yet
    X = hist[["lead_time_days"]].values
    iso = IsolationForest(n_estimators=200, contamination=0.05, random_state=7)
    iso.fit(X)
    pred = iso.predict(X)  # -1 anomalous, 1 normal
    scores = -iso.decision_function(X)  # higher => more anomalous
    labels = (pred == -1)
    anomaly_score = scores
except Exception:
    use_iforest = False
    x = hist["lead_time_days"]
    med = x.rolling(21, min_periods=7, center=True).median()
    mad = (np.abs(x - med)).rolling(21, min_periods=7, center=True).median()
    robust_z = 0.6745 * (x - med) / (mad.replace(0, np.nan))
    robust_z = robust_z.fillna(0.0).abs()
    thresh = np.nanpercentile(robust_z, 95)
    labels = robust_z > max(3.5, thresh)
    anomaly_score = robust_z.values

hist["anomaly"] = labels
hist["anomaly_score"] = anomaly_score

#  Risk 
horizon = 30
future_dates = pd.date_range(start=hist.index[-1] + pd.Timedelta(days=1), periods=horizon, freq="D")

recent = hist.tail(60)["lead_time_days"]
drift = (recent.iloc[-1] - recent.iloc[0]) / max(1, (len(recent) - 1))
season_pat = (hist["lead_time_days"].tail(14).values - hist["lead_time_days"].tail(14).mean())

future_lead = []
for i in range(horizon):
    seasonal = season_pat[i % len(season_pat)]
    future_lead.append(hist["lead_time_days"].iloc[-1] + drift * (i + 1) + seasonal * 0.5)
future_lead = np.array(future_lead)

plan_lead = 14.0  # days
vol = recent.std()
excess = future_lead - plan_lead
risk_raw = 0.4 * (excess / 3.0) + 0.6 * (vol / 2.5)
risk_prob = 1 / (1 + np.exp(-risk_raw))
risk_prob = np.clip(risk_prob, 0, 1)

risk_df = pd.DataFrame(
    {"date": future_dates, "predicted_risk_probability": risk_prob}
).set_index("date")

def action_from_risk(p: float) -> str:
    if p >= 0.75:
        return "Increase safety stock + Expedite POs + Alternate supplier"
    if p >= 0.5:
        return "Expedite critical POs + Pull-in production + Rebalance demand"
    if p >= 0.3:
        return "Minor safety stock bump + Supplier check-in"
    return "No action"

adj = (
    risk_df
    .resample("W")
    .agg({"predicted_risk_probability": "mean"})
    .rename(columns={"predicted_risk_probability": "avg_risk_probability"})
)
adj["recommended_action"] = adj["avg_risk_probability"].apply(action_from_risk)

plt.figure()
plt.plot(hist.index, hist["lead_time_days"], label="Lead time (days)")
plt.scatter(hist.index[hist["anomaly"]], hist.loc[hist["anomaly"], "lead_time_days"],
            label="Detected anomalies", s=25, marker="x")
plt.axhline(plan_lead, linestyle="--", label="Planned lead time")
plt.title("AI Predictive Risk Detection: Lead Time & Anomalies")
plt.xlabel("Date")
plt.ylabel("Lead time (days)")
plt.legend()
plt.tight_layout()
plt.savefig(fig1_path, dpi=150)
plt.show()

# 2
plt.figure()
plt.plot(risk_df.index, risk_df["predicted_risk_probability"],
         label="Predicted risk probability (next 30 days)")
plt.axhline(0.5, linestyle="--", label="Risk threshold (0.5)")
plt.ylim(0, 1)
plt.title("Predicted Delay Risk Outlook (30 Days)")
plt.xlabel("Date")
plt.ylabel("Probability of delay")
plt.legend()
plt.tight_layout()
plt.savefig(fig2_path, dpi=150)
plt.show()

hist.to_csv(csv_hist_path)
risk_df.to_csv(csv_risk_path)
adj.to_csv(csv_actions_path)

print("\nAutonomous Planning: Recommended Adjustments (Next 4 Weeks)")
print(adj.reset_index().to_string(index=False))

print(f"\nSaved charts to: {fig1_path} and {fig2_path}")
print(f"Saved CSVs to: {csv_hist_path}, {csv_risk_path}, {csv_actions_path}")
print(f"Anomaly detector used: {'IsolationForest' if use_iforest else 'Robust Z-score fallback'}")
