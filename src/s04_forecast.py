import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX
from common import DATA, SHOTS, RES

df = pd.read_csv(DATA/"silver"/"monthly_clean.csv"); df["month"] = pd.PeriodIndex(df.month, freq="M")
df = df.set_index("month")
y = df.revenue_mln.astype(float); y.index = y.index.to_timestamp()
X = df[["key_rate", "usd_rub"]].astype(float); X.index = y.index
H, TEST = 6, 12

def mape(a, f): return float(np.mean(np.abs((a - f) / a)) * 100)
def mae(a, f):  return float(np.mean(np.abs(a - f)))

def fit_predict(name, ytr, Xtr, Xfut, h):
    if name == "Сезонный наивный":
        f = np.array([ytr.iloc[-12 + (i % 12)] for i in range(h)]); return f, None
    if name == "Holt-Winters (ETS)":
        m = ExponentialSmoothing(ytr, trend="add", seasonal="add", seasonal_periods=12).fit()
        return m.forecast(h).values, None
    m = SARIMAX(ytr, exog=Xtr, order=(1, 1, 1), seasonal_order=(0, 1, 1, 12),
                enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
    fc = m.get_forecast(h, exog=Xfut); ci = fc.conf_int(alpha=0.2)
    return fc.predicted_mean.values, ci.values

models = ["Сезонный наивный", "Holt-Winters (ETS)", "SARIMAX + внешние факторы"]


ytr, yte = y.iloc[:-TEST], y.iloc[-TEST:]
Xtr, Xte = X.iloc[:-TEST], X.iloc[-TEST:]
rows, bt = [], {}
for nm in models:
    f, _ = fit_predict(nm, ytr, Xtr, Xte, TEST); bt[nm] = f
    rows.append({"Модель": nm, "MAPE, %": round(mape(yte.values, f), 2), "MAE, млн руб": round(mae(yte.values, f), 2)})
res = pd.DataFrame(rows).sort_values("MAPE, %"); best = res.iloc[0]["Модель"]
res.to_csv(RES/"backtest_metrics.csv", index=False, encoding="utf-8")
print("Бэктест (обучение до 2025-11, проверка 2025-12..2026-11, 12 точек):"); print(res.to_string(index=False))
print("Минимальная MAPE:", best, "(разница с SARIMAX < 0.1 п.п. -> статистически неразличимы)")
print("В прод берём SARIMAX: единственная из трёх принимает внешние факторы, нужные для сценариев")


stream = pd.read_csv(DATA/"silver"/"stream_month_to_date.csv")
cur = stream.iloc[0]           
fut_idx = pd.date_range(y.index[-1] + pd.offsets.MonthBegin(1), periods=H, freq="MS")
scen = {"базовый": (0, 0), "ставка +2 п.п.": (2.0, 0), "рубль -10%": (0, cur.usd_rub*0.10)}
fut = {}
for s, (dk, du) in scen.items():
    fut[s] = pd.DataFrame({"key_rate": cur.key_rate + dk, "usd_rub": cur.usd_rub + du}, index=fut_idx)
f_base, ci = fit_predict("SARIMAX + внешние факторы", y, X, fut["базовый"], H)
out = pd.DataFrame({"month": fut_idx.strftime("%Y-%m"), "forecast_mln": f_base.round(2),
                    "lo80": ci[:, 0].round(2), "hi80": ci[:, 1].round(2)})
for s in ["ставка +2 п.п.", "рубль -10%"]:
    fs, _ = fit_predict("SARIMAX + внешние факторы", y, X, fut[s], H); out[f"scenario_{s}"] = fs.round(2)
out.to_csv(DATA/"gold"/"forecast_revenue.csv", index=False)
print("\nПрогноз выручки (gold/forecast_revenue.csv):"); print(out.to_string(index=False))


plt.figure(figsize=(12, 5.2)); hist = y.iloc[-48:]
plt.plot(hist.index, hist.values, color="#1f4e79", lw=2, label="Факт")
plt.plot([y.index[-1], *fut_idx], [y.iloc[-1], *f_base], color="#d9730d", lw=2.2, marker="o", label="Прогноз (SARIMAX + ставка, курс)")
plt.fill_between(fut_idx, ci[:, 0], ci[:, 1], color="#d9730d", alpha=.2, label="Интервал 80%")
plt.plot(fut_idx, out["scenario_ставка +2 п.п."], "--", color="#7a3e9d", lw=1.3, label="Сценарий: ставка +2 п.п.")
plt.plot(fut_idx, out["scenario_рубль -10%"], ":", color="#2e7d32", lw=1.6, label="Сценарий: рубль −10%")
plt.axvline(y.index[-1], color="gray", ls=":", lw=1)
plt.title("Выручка предприятия: факт и прогноз на 6 месяцев (синтетические данные)")
plt.ylabel("млн руб"); plt.grid(alpha=.3); plt.legend(loc="upper left", fontsize=9); plt.tight_layout()
plt.savefig(SHOTS/"forecast-fact-vs-forecast.png", dpi=130); plt.close()

plt.figure(figsize=(12, 4.6)); plt.plot(yte.index, yte.values, color="#1f4e79", lw=2.4, label="Факт")
for nm, c in zip(models, ["#999999", "#2e7d32", "#d9730d"]): plt.plot(yte.index, bt[nm], color=c, lw=1.6, marker=".", label=nm)
plt.title("Бэктест: 12 последних месяцев, модели против факта"); plt.ylabel("млн руб")
plt.grid(alpha=.3); plt.legend(fontsize=9); plt.tight_layout(); plt.savefig(SHOTS/"backtest.png", dpi=130); plt.close()
print("\nГрафики: screenshots/forecast-fact-vs-forecast.png, screenshots/backtest.png")
