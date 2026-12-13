"""BATCH-контур, шаг 2: bronze -> silver. Проверки качества данных (DQ) + очистка."""
import pandas as pd, numpy as np
from common import DATA

df = pd.read_csv(DATA/"bronze"/"erp_monthly.csv")
report = []
n0 = len(df)
dups = df.duplicated("month").sum(); df = df.drop_duplicates("month").copy()
report.append(("Дубли по ключу month", int(dups), "удалены"))
df["month"] = pd.PeriodIndex(df["month"], freq="M"); df = df.sort_values("month").set_index("month")

full = pd.period_range(df.index.min(), df.index.max(), freq="M")
report.append(("Пропущенные месяцы в ряду", int(len(full) - len(df)), "нет"))

med = df.revenue_mln.rolling(13, center=True, min_periods=5).median()
mad = (df.revenue_mln - med).abs().rolling(13, center=True, min_periods=5).median()
z = (df.revenue_mln - med) / (1.4826*mad)
out = z.abs() > 10
report.append(("Выбросы выручки (robust z>10)", int(out.sum()), "заменены интерполяцией"))
df.loc[out, "revenue_mln"] = np.nan
nulls = int(df.revenue_mln.isna().sum()) - int(out.sum())
report.append(("Пропуски выручки", nulls, "линейная интерполяция"))
df["revenue_mln"] = df.revenue_mln.interpolate("linear")
df["cost_mln"] = df.cost_mln.where(df.cost_mln.notna(), df.revenue_mln*0.7)
df["ebitda_mln"] = (df.revenue_mln - df.cost_mln).round(2)
assert df.revenue_mln.notna().all() and (df.revenue_mln > 0).all()
df.reset_index().assign(month=lambda d: d.month.astype(str)).to_csv(DATA/"silver"/"monthly_clean.csv", index=False)
print(f"silver/monthly_clean.csv: было {n0} строк, стало {len(df)}")
print(f"{'Проверка':40s}{'найдено':>8s}  действие")
for a, b, c in report: print(f"{a:40s}{b:>8d}  {c}")
print("Все DQ-ассерты пройдены (выручка > 0, пропусков нет, ключ уникален)")
