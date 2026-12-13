import pandas as pd, matplotlib.pyplot as plt
from common import RES, SHOTS

MIN_YEAR = 365*24*60
def down(a): return (1-a)*MIN_YEAR


comp = [
    ("Ingress / балансировщик",      0.9995, 2),
    ("Kafka/Redpanda (стрим)",       0.999,  3), 
    ("Оркестратор (Airflow) + K8s",  0.999,  2),
    ("Хранилище PostgreSQL",         0.999,  2),  
    ("Объектное хранилище (S3)",     0.9995, 1),  
    ("Сервис прогноза (API)",        0.995,  2),
]
rows = []
for name, a, n in comp:
    ar = 1 - (1-a)**n
    rows.append({"Компонент": name, "A одного": a, "Реплик": n, "A с резервом": ar})
t = pd.DataFrame(rows)
A_single = t["A одного"].prod(); A_ha = t["A с резервом"].prod()
t["простой/год, мин"] = t["A с резервом"].apply(down).round(1)
pd.options.display.float_format = "{:.6f}".format
print("1. Доступность компонентов (параллельное резервирование A = 1-(1-a)^n):")
print(t.to_string(index=False))
print(f"\nСистема (последовательная цепочка, произведение A):")
print(f"  без резервирования : {A_single:.5f} = {A_single*100:.3f}%  -> простой {down(A_single)/60:.1f} ч/год")
print(f"  с резервированием  : {A_ha:.6f} = {A_ha*100:.4f}% -> простой {down(A_ha):.0f} мин/год")
SLO = 0.999
print(f"  целевой SLO платформы {SLO*100:.1f}% ({down(SLO)/60:.2f} ч/год) -> {'ВЫПОЛНЕН' if A_ha>=SLO else 'НЕ выполнен'}")
t.to_csv(RES/"availability.csv", index=False, encoding="utf-8")


dr = pd.DataFrame([
    ["Отказ пода/ноды K8s",            "авто-рестарт, перепланирование",           "≤ 2 мин",  "0"],
    ["Отказ брокера Kafka",            "репликация factor=3, min.insync=2",       "≤ 1 мин",  "0"],
    ["Отказ primary PostgreSQL",       "sync-реплика + авто-failover (Patroni)",  "≤ 5 мин",  "0"],
    ["Отказ зоны доступности",         "ресурсы в 2–3 AZ, балансировка",          "≤ 15 мин", "≤ 1 мин"],
    ["Потеря региона / ЦОД (DR)",      "холодный/тёплый резерв, восстановление из бэкапа", "≤ 4 ч", "≤ 1 ч"],
    ["Логическая ошибка/порча данных", "версионность S3 + PITR PostgreSQL",       "≤ 2 ч",    "≤ 15 мин"],
], columns=["Сценарий отказа", "Механизм", "RTO", "RPO"])
print("\n2. RTO / RPO:"); print(dr.to_string(index=False)); dr.to_csv(RES/"rto_rpo.csv", index=False, encoding="utf-8")


YEARS = 3
P = dict( 
    onprem_hw=9.0,     
    onprem_power_rack=0.9,
    onprem_support=0.12, 
    cloud_compute=2.8, 
    cloud_storage=0.9,    
    cloud_net_dr=0.6,    
    cloud_hybrid_part=0.55,
    fte_cost=3.6,         
    fte_onprem=2.0, fte_cloud=1.2, fte_hybrid=1.5,  
    licenses=0.8,         
)
def tco(p):
    capex = p["onprem_hw"]
    on = dict(Оборудование=capex, Электричество_и_ЦОД=p["onprem_power_rack"]*YEARS,
              Поддержка_железа=capex*p["onprem_support"]*YEARS, Персонал=p["fte_onprem"]*p["fte_cost"]*YEARS,
              Лицензии_и_ПО=p["licenses"]*YEARS, Облако=0.0)
    cl_year = p["cloud_compute"]+p["cloud_storage"]+p["cloud_net_dr"]
    cl = dict(Оборудование=0.0, Электричество_и_ЦОД=0.0, Поддержка_железа=0.0,
              Персонал=p["fte_cloud"]*p["fte_cost"]*YEARS, Лицензии_и_ПО=p["licenses"]*YEARS, Облако=cl_year*YEARS)
    hy_hw = capex*0.45                       
    hy = dict(Оборудование=hy_hw, Электричество_и_ЦОД=p["onprem_power_rack"]*0.5*YEARS,
              Поддержка_железа=hy_hw*p["onprem_support"]*YEARS, Персонал=p["fte_hybrid"]*p["fte_cost"]*YEARS,
              Лицензии_и_ПО=p["licenses"]*YEARS, Облако=cl_year*p["cloud_hybrid_part"]*YEARS)
    return pd.DataFrame({"On-prem": on, "Облако": cl, "Гибрид": hy})
T = tco(P); tot = T.sum().round(2)
print("\n3. TCO за 3 года, млн руб:"); print(T.round(2).to_string()); print("ИТОГО:"); print(tot.to_string())
print(f"Гибрид дешевле On-prem на {(1-tot['Гибрид']/tot['On-prem'])*100:.1f}%, "
      f"но дороже чистого облака на {(tot['Гибрид']/tot['Облако']-1)*100:.1f}% (+{tot['Гибрид']-tot['Облако']:.2f} млн руб за 3 года)")
print("Вывод: по стоимости чистое облако минимально; гибрид выбран по требованиям (данные истории остаются в контуре, "
      "нет vendor lock-in), а не по цене -> это «цена» требований ИБ/независимости")
print(f"Среднегодовая стоимость гибрида: {tot['Гибрид']/YEARS:.2f} млн руб/год")
T.round(2).to_csv(RES/"tco_3y.csv", encoding="utf-8")


print("\n4. Чувствительность TCO (итог за 3 года, млн руб):")
sens = []
for lab, upd in [("Базовый", {}), ("Облако +20%", {k: P[k]*1.2 for k in ("cloud_compute","cloud_storage","cloud_net_dr")}),
                 ("Облако -20%", {k: P[k]*0.8 for k in ("cloud_compute","cloud_storage","cloud_net_dr")}),
                 ("ФОТ +20%", {"fte_cost": P["fte_cost"]*1.2}), ("Железо +20%", {"onprem_hw": P["onprem_hw"]*1.2})]:
    s = tco({**P, **upd}).sum().round(2); sens.append({"Сценарий": lab, **s.to_dict()})
S = pd.DataFrame(sens); print(S.to_string(index=False)); S.to_csv(RES/"tco_sensitivity.csv", index=False, encoding="utf-8")
winners = S.set_index("Сценарий").idxmin(axis=1); print("Минимум во всех сценариях:", winners.unique().tolist())


fig, ax = plt.subplots(1, 2, figsize=(13, 5))
cols = ["#4472c4", "#ed7d31", "#a5a5a5", "#ffc000", "#5b9bd5", "#70ad47"]
T.T.plot(kind="bar", stacked=True, ax=ax[0], color=cols, width=.6)
ax[0].set_title("TCO за 3 года, млн руб"); ax[0].set_ylabel("млн руб"); ax[0].tick_params(axis="x", rotation=0)
ax[0].legend([c.replace("_", " ") for c in T.index], fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3); ax[0].set_ylim(0, tot.max()*1.12)
for i, v in enumerate(tot): ax[0].text(i, v+.3, f"{v:.1f}", ha="center", fontweight="bold")
lab = ["без резерва", "с резервом"]; vals = [A_single*100, A_ha*100]
ax[1].bar(lab, [down(A_single)/60, down(A_ha)/60], color=["#c0504d", "#70ad47"], width=.5)
for i, v in enumerate([down(A_single)/60, down(A_ha)/60]): ax[1].text(i, v+(1.0 if i else .8)+(3.5 if i else 0), f"{v:.1f} ч\nA={vals[i]:.3f}%", ha="center")
ax[1].axhline(down(SLO)/60, ls="--", color="gray"); ax[1].text(0.5, down(SLO)/60+1.2, "SLO 99.9% = 8.76 ч/год", ha="center", color="gray")
ax[1].set_title("Простой платформы, часов в год"); ax[1].set_ylim(0, down(A_single)/60*1.3)
plt.tight_layout(); plt.savefig(SHOTS/"tco-and-availability.png", dpi=130)
