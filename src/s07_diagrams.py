from diagram_lib import Diagram, write_drawio
from common import ROOT
LEG = [("source", "Источники / потребители"), ("process", "Обработка"), ("storage", "Хранилище"),
       ("ml", "ML"), ("quality", "Качество / DQ"), ("catalog", "Каталог / governance")]


a = Diagram("1 Гибридная платформа", 1700, 960, "Гибридная платформа прогнозирования: batch (история) + streaming (внешние факторы) + Data Catalog")
a.zone("zsrc", "Источники", 20, 60, 200, 560, "#f0f6ff", "#6c8ebf")
a.box("erp", "ERP / 1С\n(выручка, затраты)", 35, 105, 170, 66, "source")
a.box("crm", "CRM / договоры\n(портфель заказов)", 35, 195, 170, 66, "source")
a.box("cbr", "API ЦБ / Росстат\n(ставка, ИПЦ)", 35, 460, 170, 66, "source")
a.box("mkt", "Котировки\nUSD/RUB, Brent", 35, 545, 170, 60, "source")
a.zone("zbatch", "BATCH · on-prem (история, ПДн в периметре)", 250, 60, 520, 330, "#fff9f0", "#d79b00")
a.box("etl", "Airflow: ночной ETL\n(инкремент по updated_at)", 270, 105, 200, 66, "process")
a.box("dq", "dbt + Great Expectations\nочистка, DQ-проверки", 550, 105, 200, 66, "quality")
a.box("s3", "Lakehouse (S3/Ceph)\nbronze → silver → gold", 270, 270, 200, 66, "storage")
a.box("dwh", "PostgreSQL DWH\nистория и прогнозы (gold)", 550, 270, 200, 66, "storage")
a.zone("zstream", "STREAMING · cloud (внешние факторы)", 250, 420, 520, 200, "#f0fff4", "#82b366")
a.box("kafka", "Kafka / Redpanda\nтопик ext.factors.v1 (3 брокера)", 270, 490, 200, 66, "process")
a.box("win", "Stream-процессор\nокно = месяц, dedup", 550, 490, 200, 66, "process")
a.zone("zml", "ML-контур · cloud", 800, 60, 500, 560, "#faf5ff", "#9673a6")
a.box("fs", "Feature store\nмесячные признаки +\nпоследние факторы", 830, 300, 190, 70, "ml")
a.box("train", "Обучение + бэктест\nHolt-Winters / SARIMAX", 1070, 130, 200, 66, "ml")
a.box("reg", "MLflow Registry\nверсии моделей, MAPE", 1070, 280, 200, 66, "ml")
a.box("svc", "Forecast-сервис\nbatch-прогноз + сценарии", 1070, 430, 200, 66, "ml")
a.zone("zsrv", "Потребители", 1330, 60, 350, 560, "#f0f6ff", "#6c8ebf")
a.box("bi", "Дашборд факт / прогноз\n(Grafana / Superset)", 1370, 110, 270, 70, "source")
a.box("api", "REST API прогноза\n(для ERP и бюджета)", 1370, 370, 270, 70, "source")
a.box("usr", "Финдиректор, ПЭО,\nруководители подразделений", 1370, 490, 270, 70, "source")
a.zone("zx", "Сквозные сервисы платформы", 20, 650, 1660, 230, "#fffafa", "#b85450")
a.box("cat", "Data Catalog (OpenMetadata): домены,\nвладельцы, глоссарий, lineage, DQ.\nСобирает метаданные со всех блоков выше", 50, 710, 380, 90, "catalog")
a.box("gov", "Governance: data contracts,\nPII-классификация, политики доступа", 470, 710, 300, 90, "catalog")
a.box("obs", "Observability: Prometheus, Grafana,\nалерты по SLO, дрейф (MAPE факт/прогноз)", 810, 710, 330, 90, "quality")
a.box("iam", "IAM / Vault / шифрование\nRBAC по доменам", 1180, 710, 220, 90, "catalog")
a.box("dr", "Backup / DR\nPITR, кросс-регион. реплика", 1440, 710, 210, 90, "quality")
a.legend(LEG, 20, 910)
for s_, d_, l in [("erp", "etl", "batch"), ("crm", "etl", "batch"), ("etl", "dq", ""), ("dq", "s3", ""), ("dq", "dwh", ""),
                ("cbr", "kafka", ""), ("mkt", "kafka", ""), ("kafka", "win", ""), ("win", "fs", "факторы"),
                ("dwh", "fs", "история"), ("fs", "train", ""), ("train", "reg", ""), ("reg", "svc", ""),
                ("svc", "bi", ""), ("svc", "api", ""), ("api", "usr", "")]:
    a.edge(s_, d_, l)
a.edge("svc", "dwh", "", dashed=True)


m = Diagram("2 Data Mesh", 1700, 940, "Data Mesh: домены, владельцы и дата-продукты платформы прогнозирования")
doms = [("d1", "Домен «Продажи и ERP»", 20, "Владелец: директор по продажам\nSteward: аналитик ERP",
         [("sales.revenue_monthly", "sales.revenue_monthly\nвыручка по месяцам (batch)"), ("sales.orders_portfolio", "sales.orders_portfolio\nпортфель заказов")]),
        ("d2", "Домен «Финансы»", 440, "Владелец: финансовый директор\nSteward: главный бухгалтер",
         [("fin.cost_ebitda_monthly", "fin.cost_ebitda_monthly\nзатраты и EBITDA"), ("fin.budget_plan", "fin.budget_plan\nбюджет (план)")]),
        ("d3", "Домен «Внешняя среда»", 860, "Владелец: руководитель стратегии\nSteward: экономист",
         [("macro.factors_stream", "macro.factors_stream\nпоток ставка/курс/Brent (stream)"), ("macro.factors_monthly", "macro.factors_monthly\nмесячные агрегаты")]),
        ("d4", "Домен «Планирование и прогноз»", 1280, "Владелец: руководитель ПЭО\nSteward: ML-инженер",
         [("forecast.revenue_forecast", "forecast.revenue_forecast\nпрогноз 6 мес + интервалы"), ("forecast.scenarios", "forecast.scenarios\nсценарии ставка/курс")])]
for did, title, x, owner, prods in doms:
    m.zone(did, title, x, 60, 400, 400, "#f7fbff", "#6c8ebf")
    m.box(did+"o", owner, x+30, 100, 340, 56, "owner")
    for i, (pid, lab) in enumerate(prods):
        m.box(pid, lab, x+30, 190 + i*105, 340, 80, "storage" if did != "d4" else "ml")
m.box("inports", "Входные порты (потребляет продукты):\nsales.revenue_monthly, fin.cost_ebitda_monthly,\nmacro.factors_monthly", 1310, 395, 340, 56, "gray")
m.edge("macro.factors_stream", "macro.factors_monthly", "окно = месяц")
m.edge("macro.factors_monthly", "forecast.revenue_forecast", "экзогенные факторы")
m.edge("forecast.revenue_forecast", "forecast.scenarios", "")
m.edge("inports", "forecast.scenarios", "", dashed=True)
m.zone("plat", "Self-serve платформа данных (команда Data Platform): общие сервисы для всех доменов", 20, 485, 1660, 175, "#fffaf0", "#d79b00")
for i, (k, lab, kind) in enumerate([("p1", "Kafka / Redpanda\nстриминг", "process"), ("p2", "Airflow + dbt\nbatch-пайплайны", "process"),
        ("p3", "Lakehouse S3 + PostgreSQL\nхранение", "storage"), ("p4", "MLflow + шаблон\nпрогнозной модели", "ml"),
        ("p5", "CI/CD, IaC,\nшаблоны дата-продукта", "process"), ("p6", "Observability\nSLO, алерты", "quality")]):
    m.box(k, lab, 50 + i*270, 535, 230, 80, kind)
m.zone("gov", "Федеративное управление (Data Governance Council: владельцы доменов + платформа + ИБ)", 20, 690, 1660, 170, "#fffafa", "#b85450")
m.box("g1", "Единый Data Catalog\n(OpenMetadata, lineage)", 50, 740, 300, 80, "catalog")
m.box("g2", "Стандарты: naming, data contract,\nSLA/SLO свежести и качества", 390, 740, 330, 80, "catalog")
m.box("g3", "Политики ПДн и доступа\n(RBAC по доменам)", 760, 740, 300, 80, "catalog")
m.box("g4", "Interoperability: общие ключи\n(период, предприятие, подразделение)", 1100, 740, 320, 80, "catalog")
m.legend([("storage", "Дата-продукт (источник)"), ("ml", "Дата-продукт (прогноз)"), ("owner", "Владелец / steward"),
          ("process", "Платформа"), ("catalog", "Governance")], 20, 880)
for p in ("p1", "p2", "p3", "p4", "p5", "p6"): pass


h = Diagram("3 Отказоустойчивость", 1700, 900, "Архитектура отказоустойчивости: 3 зоны доступности + DR-площадка")
h.box("glb", "Global LB / DNS failover\n(health-check, TTL 60 c)", 700, 55, 300, 56, "source")
h.zone("az1", "Зона доступности AZ-1 (primary)", 20, 150, 500, 460, "#f0fff4", "#82b366")
h.zone("az2", "Зона доступности AZ-2", 600, 150, 500, 460, "#f0fff4", "#82b366")
h.zone("az3", "AZ-3 (кворум)", 1180, 150, 500, 460, "#f0fff4", "#82b366")
for az, x in (("1", 50), ("2", 630), ("3", 1210)):
    h.box(f"lb{az}", f"Ingress / LB (AZ-{az})" if az != "3" else "etcd / witness (кворум)", x, 200, 200, 56, "process" if az != "3" else "quality")
    h.box(f"k8s{az}", f"K8s-ноды: Airflow,\nForecast API (AZ-{az})" if az != "3" else "K8s control-plane\n(3-й мастер)", x+230, 200, 200, 56, "ml")
    h.box(f"kf{az}", f"Kafka брокер {az}\nRF=3, min.insync=2", x, 300, 200, 62, "process")
h.box("pg1", "PostgreSQL PRIMARY\n(Patroni)", 50, 400, 200, 62, "storage")
h.box("pg2", "PostgreSQL SYNC-реплика\n(RPO = 0)", 860, 400, 200, 62, "storage")
h.box("s3a", "Объектное хранилище S3\n(версионирование)", 280, 500, 200, 62, "storage")
h.box("s3b", "Объектное хранилище S3\nреплика между зонами", 630, 500, 200, 62, "storage")
h.box("bk", "Бэкапы с реплики:\nWAL + PITR каждые 15 мин", 1210, 500, 220, 62, "quality")
h.zone("dr", "DR-площадка (другой регион / ЦОД)", 20, 650, 1660, 190, "#fff9f0", "#d79b00")
h.box("drpg", "PostgreSQL standby\n(async, RPO ≤ 1 ч)", 60, 710, 240, 70, "storage")
h.box("drs3", "S3: кросс-региональная\nрепликация", 360, 710, 240, 70, "storage")
h.box("drk", "Kafka MirrorMaker\n(реплика топиков)", 660, 710, 240, 70, "process")
h.box("drk8s", "IaC (Terraform/Helm):\nразвёртывание за ≤ 4 ч (RTO)", 960, 710, 260, 70, "ml")
h.box("drmon", "Регулярные DR-учения\nи тест восстановления", 1280, 710, 260, 70, "quality")
h.legend([("process", "Обработка"), ("storage", "Хранилище"), ("ml", "ML / сервисы"), ("quality", "Кворум / бэкап / учения"), ("source", "Вход")], 20, 860)
h.edge("glb", "lb1"); h.edge("glb", "lb2")
h.edge("lb1", "k8s1"); h.edge("lb2", "k8s2"); h.edge("k8s1", "pg1"); h.edge("k8s2", "pg2", "чтение")
h.edge("pg1", "pg2", "sync", color="#2e7d32"); h.edge("pg1", "drpg", "async", dashed=True)
h.edge("s3a", "s3b", "репликация"); h.edge("s3b", "drs3", "CRR", dashed=True)
h.edge("kf1", "kf2", "ISR"); h.edge("kf2", "kf3", "ISR"); h.edge("kf3", "drk", "mirror", dashed=True)
h.edge("pg2", "bk", "WAL", dashed=True)

for d, nm in ((a, "architecture"), (m, "data-mesh"), (h, "fault-tolerance")): d.png(ROOT/"diagrams"/f"{nm}.png")
write_drawio(ROOT/"architecture.drawio", [a, m, h])
import shutil; shutil.copy(ROOT/"diagrams"/"architecture.png", ROOT/"architecture.png")
print("готово: architecture.drawio (3 листа), architecture.png, diagrams/*.png")
