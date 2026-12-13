"""BATCH-контур, шаг 1: выгрузка истории из учётной системы (имитация ERP) -> слой bronze.
Данные СИНТЕТИЧЕСКИЕ: реальных данных предприятия нет, поэтому генерируем ряд с трендом,
сезонностью и зависимостью от внешних факторов. Фиксированный seed -> результат воспроизводим."""
import numpy as np, pandas as pd
from common import DATA

rng = np.random.default_rng(42)
months = pd.period_range("2019-01", "2026-11", freq="M")
n = len(months)
t = np.arange(n)


key_rate = np.clip(7.5 + np.cumsum(rng.normal(0, 0.35, n)) + 4*np.sin(t/14), 4.5, 21) 
usd_rub  = np.clip(65 + np.cumsum(rng.normal(0.25, 1.6, n)), 55, 110)                 
brent    = np.clip(60 + np.cumsum(rng.normal(0, 3.0, n)) , 35, 110)                   
cpi_mom  = np.clip(rng.normal(0.6, 0.25, n), 0.1, 1.5)                             

season = np.array([-8, -4, 0, 2, 1, 3, 2, 1, 5, 6, 9, 14])[months.month - 1]      
revenue = (120 + 0.9*t + season*(1 + t/120)
           - 1.2*(key_rate - key_rate.mean()) + 0.12*(usd_rub - 65)
           + rng.normal(0, 2.2, n))
cost_ratio = 0.68 + 0.0006*(usd_rub - 65) + rng.normal(0, 0.006, n)
cost = revenue * cost_ratio
df = pd.DataFrame({
    "month": months.astype(str), "revenue_mln": revenue.round(2), "cost_mln": cost.round(2),
    "key_rate": key_rate.round(2), "usd_rub": usd_rub.round(2),
    "brent_usd": brent.round(2), "cpi_mom": cpi_mom.round(2),
})


df = pd.concat([df, df.iloc[[30]]], ignore_index=True)
df.loc[12, "revenue_mln"] = None
df.loc[50, "revenue_mln"] = df.loc[50, "revenue_mln"] * 9
df.to_csv(DATA/"bronze"/"erp_monthly.csv", index=False)
print(f"bronze/erp_monthly.csv: {len(df)} строк, период {df.month.min()} .. {df.month.max()}")
print(df.head(3).to_string(index=False))
