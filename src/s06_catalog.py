
import yaml, json, textwrap, matplotlib.pyplot as plt
from common import ROOT, SHOTS, RES
cat = yaml.safe_load(open(ROOT/"catalog"/"catalog.yaml", encoding="utf-8"))
dom = {d["id"]: d for d in cat["domains"]}
need = ["name", "domain", "description", "mode", "storage", "refresh", "pii", "classification", "columns", "quality", "upstream"]
names = {p["name"] for p in cat["data_products"]}; ext = {"erp.sales_ledger", "erp.gl_postings", "api.cbr", "api.market"}
errors = []
for p in cat["data_products"]:
    for k in need:
        if k not in p: errors.append(f"{p['name']}: нет поля {k}")
    if p["domain"] not in dom: errors.append(f"{p['name']}: неизвестный домен")
    if not p["name"].startswith(p["domain"] + "."): errors.append(f"{p['name']}: нарушен naming (домен.продукт)")
    for u in p["upstream"]:
        if u not in names | ext: errors.append(f"{p['name']}: lineage -> неизвестный {u}")
for d in cat["domains"]:
    if not d.get("owner") or not d.get("steward"): errors.append(f"домен {d['id']}: нет owner/steward")
print(f"Доменов: {len(dom)}, дата-продуктов: {len(names)}")
print("Проверка каталога:", "ОШИБКИ " + "; ".join(errors) if errors else "OK — у каждого продукта есть владелец, контракт, SLA, lineage")
print(f"\n{'Продукт':28s}{'Домен':22s}{'Владелец':26s}{'Режим':12s}Источники (lineage)")
rows = []
for p in cat["data_products"]:
    d = dom[p["domain"]]; print(f"{p['name']:28s}{d['name']:22s}{d['owner']:26s}{p['mode']:12s}{', '.join(p['upstream'])}")
    rows.append([p["name"], d["name"], d["owner"], p["mode"], p["classification"], "; ".join(p["upstream"])])
json.dump(cat, open(ROOT/"catalog"/"catalog.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fig, ax = plt.subplots(figsize=(14, 3.8)); ax.axis("off")
tb = ax.table(cellText=[[textwrap.fill(c, 34) for c in r] for r in rows],
              colLabels=["Дата-продукт", "Домен", "Владелец", "Режим", "Класс. данных", "Lineage (upstream)"], loc="center", cellLoc="left")
tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1, 2.4)
for (r, c), cell in tb.get_celld().items():
    if r == 0: cell.set_facecolor("#f8cecc"); cell.set_text_props(fontweight="bold")
ax.set_title("Data Catalog: дата-продукты, домены и владельцы (catalog/catalog.yaml)", fontweight="bold")
plt.tight_layout(); plt.savefig(SHOTS/"data-catalog.png", dpi=130)
assert not errors
