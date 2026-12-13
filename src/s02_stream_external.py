"""STREAMING-контур: поток внешних факторов (курс, Brent, ключевая ставка) -> события -> агрегат окна.
В проде: источник -> топик Kafka/Redpanda `ext.factors.v1` -> consumer -> Postgres/Parquet.
В прототипе: producer пишет те же JSON-события в файл data/stream/ext_factors.jsonl,
consumer читает файл построчно и считает оконное агрегирование (tumbling window = месяц)."""
import json, numpy as np, pandas as pd
from common import DATA

hist = pd.read_csv(DATA/"bronze"/"erp_monthly.csv").drop_duplicates("month")
last = hist.iloc[-1]
rng = np.random.default_rng(7)
days = pd.date_range("2026-12-01", "2026-12-13", freq="D")
topic = DATA/"stream"/"ext_factors.jsonl"


events = []
with open(topic, "w", encoding="utf-8") as f:
    for i, d in enumerate(days):
        for factor, base, vol in [("usd_rub", last.usd_rub, 0.6), ("brent_usd", last.brent_usd, 1.2),
                                  ("key_rate", last.key_rate, 0.0)]:
            val = float(base + rng.normal(0, vol)*(i+1)**0.5) if vol else float(base)
            ev = {"topic": "ext.factors.v1", "ts": d.isoformat(), "factor": factor, "value": round(val, 2),
                  "source": "cbr_api_sim", "schema_version": 1}
            f.write(json.dumps(ev, ensure_ascii=False) + "\n"); events.append(ev)
print(f"producer: записано {len(events)} событий -> {topic.name}")


rows = [json.loads(l) for l in open(topic, encoding="utf-8")]
ev = pd.DataFrame(rows); ev["month"] = pd.to_datetime(ev.ts).dt.strftime("%Y-%m")
agg = ev.pivot_table(index="month", columns="factor", values="value", aggfunc="mean").round(2).reset_index()
agg["events_in_window"] = ev.groupby("month").size().values
agg.to_csv(DATA/"silver"/"stream_month_to_date.csv", index=False)
print("consumer: оконный агрегат (месяц-к-дате):")
print(agg.to_string(index=False))
print("пример события:", json.dumps(rows[0], ensure_ascii=False))
