# -*- coding: utf-8 -*-
"""Генератор индивидуальных вариантов данных для лабораторных работ 1–14 и демонстрационной базы данных.

Вход: учебный год, код группы, номер обучающегося по списку группы.
Выход: каталог stand/variant/ с наборами данных для всех СУБД стенда и карточкой варианта.
Одинаковые входные параметры всегда дают одинаковые данные (детерминированное зерно SHA-256),
поэтому преподаватель может воспроизвести вариант любого обучающегося.
Ход лабораторных работ не меняется: опорные записи, к которым обращаются команды учебника
(студенты 101 и 102, предприятия с ИНН 7701234567 и 7809876543, отчёт R-101 и др.),
присутствуют в каждом варианте, но их атрибуты, объёмы и распределения данных различаются.
"""
import csv, hashlib, json, os, random
from datetime import datetime, timedelta, timezone

SURN = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов", "Попов", "Васильев", "Соколов", "Михайлов", "Новиков",
        "Фёдоров", "Морозов", "Волков", "Алексеев", "Лебедев", "Семёнов", "Егоров", "Павлов", "Козлов", "Степанов",
        "Николаев", "Орлов", "Андреев", "Макаров", "Никитин", "Захаров", "Зайцев", "Соловьёв", "Борисов", "Яковлев",
        "Григорьев", "Романов", "Воробьёв", "Сергеев", "Кузьмин", "Фролов", "Александров", "Дмитриев", "Королёв", "Гусев"]
NAMES_M = ["Александр", "Дмитрий", "Максим", "Сергей", "Андрей", "Алексей", "Артём", "Илья", "Кирилл", "Михаил",
           "Никита", "Матвей", "Роман", "Егор", "Арсений", "Иван", "Денис", "Евгений", "Тимофей", "Владимир"]
NAMES_F = ["Анастасия", "Мария", "Анна", "Виктория", "Екатерина", "Наталья", "Марина", "Полина", "Дарья", "Алиса",
           "Ксения", "Елизавета", "Софья", "Варвара", "Валерия", "Ольга", "Юлия", "Татьяна", "Ирина", "Алёна"]
PATR = ["Александров", "Дмитриев", "Сергеев", "Андреев", "Алексеев", "Игорев", "Олегов", "Викторов", "Николаев", "Петров"]
SKILLS = ["Python", "SQL", "Docker", "Linux", "PostgreSQL", "MongoDB", "Redis", "Git", "Kafka", "ClickHouse",
          "OpenSearch", "Neo4j", "Bash", "Ansible", "Grafana", "РЕД ОС", "Astra Linux", "Java", "C#", "JavaScript"]
COMP = [("ПК-1.1", "Установка СУБД"), ("ПК-1.2", "Docker"), ("ПК-1.3", "Резервное копирование"),
        ("ПК-2.1", "РЕД ОС"), ("ПК-2.2", "Astra Linux"), ("ПК-2.3", "Мониторинг"),
        ("ПК-3.1", "Безопасность СУБД"), ("ПК-3.2", "Аудит"), ("ПК-3.4", "OpenSearch"),
        ("ПК-4.1", "MongoDB"), ("ПК-4.2", "Redis"), ("ПК-4.3", "Cassandra"), ("ПК-4.4", "ClickHouse"),
        ("ПК-5.1", "Python"), ("ПК-5.2", "SQL")]
ENT_FORM = ["ООО", "АО", "ПАО", "ГБУ", "ФГУП"]
ENT_NAME = ["ИнфоЗащита", "Облачные Системы", "ДатаЦентр", "СофтЛаб", "ТехноСервис", "Цифровой Регион", "КиберЩит",
            "СеверСвязь", "ИнтегроПро", "ГородИТ", "АналитикаПлюс", "Ростелеком-ЦОД", "БизнесДанные", "НейроСофт",
            "ИТ-Парк", "Стройинформ", "МедИнфо", "ТрансЛогика", "ЭнергоСбыт-ИТ", "Агроцифра"]
CITY = ["Москва", "Санкт-Петербург", "Казань", "Новосибирск", "Екатеринбург", "Самара", "Тула", "Калуга", "Тверь", "Рязань"]
TOPIC = ["резервное копирование базы данных", "настройку репликации", "мониторинг в Grafana", "аудит действий пользователей",
         "шифрование соединений TLS", "настройку индексов", "миграцию данных", "нагрузочное тестирование",
         "развёртывание в Docker", "настройку межсетевого экрана", "анализ журналов ошибок", "восстановление после сбоя"]
DBMS = ["PostgreSQL", "MongoDB", "Redis", "Cassandra", "ClickHouse", "Neo4j", "OpenSearch"]
OSL = ["РЕД ОС", "Astra Linux", "Ubuntu"]
ANCHOR_INN = ["7701234567", "7809876543"]
SVC_USERS = ["report_svc", "etl_loader", "api_gateway", "bi_reader", "sync_agent", "backup_job"]
BACKDOOR = ["shadow_admin", "sys_maint", "dbadmin2", "support_tmp", "root_backup"]


DOMAINS = ["Библиотека колледжа", "Интернет-магазин компьютерной техники", "Служба технической поддержки", "Автосервис",
           "Поликлиника: запись на приём", "Фитнес-клуб", "Электронный курс колледжа", "Кинотеатр", "Прокат автомобилей",
           "Доставка еды", "Гостиница", "Складской учёт", "Расписание аэропорта", "Музей", "Спортивные соревнования колледжа",
           "Ветеринарная клиника", "Агентство недвижимости", "Кадровое агентство", "Туристическое агентство",
           "Городской транспорт", "Учёт ИТ-оборудования колледжа", "Система контроля и управления доступом",
           "Центр мониторинга информационной безопасности", "Интернет-провайдер", "Умный дом",
           "Электронный дневник школы", "Издательство", "Аптечная сеть", "Доска объявлений", "Студенческое общежитие"]


def project_params(year: str, group: str, num: int) -> dict:
    """Проектные параметры ЛР 1: предметная область по табл. А.1 и количественные требования к сценариям."""
    r = random.Random(seed_of(year, group, num) ^ 0x5EED)
    dom = (int(num) - 1) % 30 + 1
    users = r.randrange(2000, 60001, 500)
    return {"domain_no": dom, "domain": DOMAINS[dom - 1],
            "users": users, "peak_sessions": users // r.randint(8, 15),
            "events_per_day": r.randrange(20000, 1500001, 10000),
            "card_reads_per_min": r.randrange(100, 3001, 50),
            "card_latency_ms": r.choice([20, 30, 50, 100]),
            "session_latency_ms": r.choice([1, 2, 5]),
            "search_latency_ms": r.choice([300, 500, 1000]),
            "retention_months": r.choice([6, 12, 24, 36, 60]),
            "texts": r.randrange(5000, 200001, 1000)}

def seed_of(year: str, group: str, num: int) -> int:
    key = f"{year.strip()}|{group.strip().upper()}|{int(num)}"
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:12], 16)


def fio(r):
    if r.random() < 0.5:
        return f"{r.choice(SURN)} {r.choice(NAMES_M)} {r.choice(PATR)}ич"
    s = r.choice(SURN)
    s = s[:-1] + "а" if s.endswith(("в", "н")) else s + "а"
    return f"{s} {r.choice(NAMES_F)} {r.choice(PATR)}на"


def generate(year: str, group: str, num: int, out_dir: str) -> dict:
    sd = seed_of(year, group, num)
    r = random.Random(sd)
    os.makedirs(out_dir, exist_ok=True)
    gnum = int("".join(ch for ch in group if ch.isdigit()) or "31")
    groups = [group.upper()] + [f"{p}-{gnum + d}" for p, d in zip(r.sample(["ИСП", "ИБА", "СА", "ИБТ", "ПКС"], 3), (1, 2, 10))]
    p = {
        "учебный_год": year, "группа": group.upper(), "номер_по_списку": int(num), "зерно": sd,
        "n_students": r.randrange(30000, 60001, 1000),
        "docker_every": r.randrange(150, 401, 10),
        "toast_pct": r.randrange(5, 16),
        "relocation_pct": r.randrange(10, 41),
        "n_reports": r.randrange(8000, 12001, 500),
        "groups": groups,
    }
    # ---------- PostgreSQL: анкеты студентов (ЛР 3) ----------
    with open(os.path.join(out_dir, "students.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["full_name", "group_code", "profile"])
        docker_cnt = 0
        for i in range(1, p["n_students"] + 1):
            skills = r.sample([s for s in SKILLS if s != "Docker"], r.randint(2, 4))
            if i % p["docker_every"] == 0:
                skills.insert(r.randint(0, len(skills)), "Docker"); docker_cnt += 1
            prof = {"skills": skills,
                    "contacts": {"email": f"student_{i}@college.ru", "phone": f"+7 9{r.randint(10, 99)} {r.randint(100, 999)}-{r.randint(10, 99)}-{r.randint(10, 99)}"},
                    "certificates": r.sample(["1С", "Astra Linux", "РЕД ОС", "Postgres Pro", "Cisco", "Kaspersky"], r.randint(0, 2)),
                    "ready_for_relocation": r.random() * 100 < p["relocation_pct"]}
            prof["bio_padding"] = ("X" * r.randint(2600, 4000)) if r.random() * 100 < p["toast_pct"] else "short"
            w.writerow([fio(r), r.choice(groups), json.dumps(prof, ensure_ascii=False)])
    p["students_with_docker"] = docker_cnt
    # ---------- MongoDB: предприятия и отчёты (ЛР 4, 5, 10, 14) ----------
    n_ent = r.randint(12, 20)
    names = r.sample(ENT_NAME, n_ent)
    inns = ANCHOR_INN + [str(r.randint(7700000000, 7899999999)) for _ in range(n_ent - 2)]
    ents = []
    for k, (inn, nm) in enumerate(zip(inns, names)):
        ents.append({"inn": inn, "title": f"{r.choice(ENT_FORM)} «{nm}»", "quota": r.randint(5, 20),
                     "tags": r.sample(SKILLS, 2), "locations": [{"city": r.choice(CITY)}],
                     "mentors": [fio(r) for _ in range(r.randint(1, 3))]})
    json.dump(ents, open(os.path.join(out_dir, "enterprises.json"), "w"), ensure_ascii=False, indent=1)
    st_w = [r.randint(10, 40) for _ in range(4)]
    base = datetime(2027, 6, 30, 18, 0, tzinfo=timezone.utc)
    reports = []
    for i in range(1, p["n_reports"] + 1):
        reports.append({"student_id": i, "enterprise_inn": r.choice(inns[: max(4, n_ent // 2)]),
                        "status": r.choices(["draft", "submitted", "approved", "rejected"], st_w)[0],
                        "score": min(100, max(0, int(r.gauss(r.choice([62, 70, 76]), 15)))),
                        "submitted_at": {"$date": (base - timedelta(minutes=r.randint(1, 200000))).strftime("%Y-%m-%dT%H:%M:%SZ")}})
    json.dump(reports, open(os.path.join(out_dir, "reports.json"), "w"), ensure_ascii=False)
    p["enterprises"] = n_ent
    p["reports_approved"] = sum(1 for x in reports if x["status"] == "approved")
    # ---------- Cassandra и Kafka -> ClickHouse: посещаемость (ЛР 7) ----------
    ent_ids = [f"ENT-{inn[:4]}" for inn in inns[:6]]
    with open(os.path.join(out_dir, "attendance.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["student_id", "year_month", "event_ts", "enterprise_id", "check_type", "status"])
        cnt = 0
        for sid in range(101, 101 + r.randint(40, 120)):
            ent = r.choice(ent_ids)
            for month in (2, 3, 4, 5):
                for day in sorted(r.sample(range(1, 28), r.randint(6, 18))):
                    ts = datetime(2027, month, day, r.randint(8, 10), r.randint(0, 59))
                    w.writerow([sid, f"2027-{month:02d}", ts.strftime("%Y-%m-%d %H:%M:%S+0300"), ent,
                                r.choice(["qr_scan", "geo", "mentor"]), r.choices(["present", "absent", "remote"], [80, 8, 12])[0]])
                    cnt += 1
    p["attendance_rows"] = cnt
    with open(os.path.join(out_dir, "attendance_events.jsonl"), "w", encoding="utf-8") as fh:
        n_ev = r.randint(30, 90)
        for k in range(n_ev):
            ts = datetime(2027, 3, 15, 9, 0) + timedelta(minutes=5 * k)
            fh.write(json.dumps({"event_ts": ts.strftime("%Y-%m-%d %H:%M:%S"), "enterprise_id": r.choice(ent_ids[:3]),
                                 "student_id": 101 + r.randint(0, 30), "group_code": r.choice(groups),
                                 "status": r.choices(["present", "absent", "remote"], [75, 10, 15])[0]}, ensure_ascii=False) + "\n")
    p["kafka_events"] = n_ev
    # ---------- Neo4j: граф компетенций (ЛР 8) ----------
    comps = r.sample(COMP, r.randint(7, 11))
    for need in (("ПК-1.2", "Docker"), ("ПК-2.1", "РЕД ОС"), ("ПК-3.4", "OpenSearch")):
        if need not in comps:
            comps[r.randrange(len(comps))] = need if need not in comps else comps[0]
    comps = list(dict.fromkeys(comps))
    n_st = r.randrange(300, 801, 50)
    L = ["// Вариант " + f"{p['группа']}-{num:02d} ({year}); загрузка без ограничений уникальности (ЛР 8, шаг 2)",
         f"UNWIND range(1, {n_st}) AS i CREATE (:Student {{id: i, name: 'Студент ' + i, group: {json.dumps(groups, ensure_ascii=False)}[i % {len(groups)}]}});"]
    for code, title in comps:
        L.append(f"MERGE (:Competence {{code: '{code}', title: '{title}'}});")
    for e in ents[: r.randint(4, 7)]:
        L.append(f"MERGE (:Enterprise {{inn: '{e['inn']}', title: '{e['title'].replace(chr(39), '')}', quota: {e['quota']}}});")
        for code, _ in r.sample(comps, r.randint(1, 3)):
            L.append(f"MATCH (e:Enterprise {{inn: '{e['inn']}'}}), (c:Competence {{code: '{code}'}}) "
                     f"MERGE (e)-[:REQUIRES {{min_level: {r.randint(2, 4)}}}]->(c);")
    share = r.randint(25, 60)
    for code, _ in r.sample(comps, 3):
        L.append(f"MATCH (s:Student), (c:Competence {{code: '{code}'}}) WHERE s.id % 100 < {share} "
                 f"MERGE (s)-[:HAS_SKILL {{level: 2 + (s.id % 4)}}]->(c);")
    L.append("MATCH (s:Student {id: 101}), (c:Competence {code: 'ПК-2.1'}) MERGE (s)-[:HAS_SKILL {level: 5}]->(c);")
    L.append("MATCH (s:Student {id: 102}), (c:Competence {code: 'ПК-1.2'}) MERGE (s)-[:HAS_SKILL {level: 4}]->(c);")
    open(os.path.join(out_dir, "graph.cypher"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    p["graph_students"], p["competences"] = n_st, len(comps)
    # ---------- OpenSearch: отчёты для поиска (ЛР 9) ----------
    n_os = r.randint(30, 80)
    with open(os.path.join(out_dir, "reports_bulk.ndjson"), "w", encoding="utf-8") as fh:
        for k in range(n_os):
            rid = f"R-{101 + k}"
            topic = "резервное копирование базы данных" if k == 0 or r.random() < 0.25 else r.choice(TOPIC)
            body = f"Студент выполнил {topic} {r.choice(DBMS)} в {r.choice(OSL)} на предприятии {r.choice(ents)['title']}"
            doc = {"report_id": rid, "group_code": r.choice(groups),
                   "status": "approved" if k == 0 else r.choices(["approved", "submitted", "rejected"], [60, 30, 10])[0],
                   "submitted_at": (datetime(2027, 3, 1, 9) + timedelta(hours=r.randint(0, 1500))).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "body_ru": body, "tags": r.sample(DBMS + ["Backup", "Security", "Monitoring"], 2)}
            fh.write(json.dumps({"index": {"_id": rid}}) + "\n" + json.dumps(doc, ensure_ascii=False) + "\n")
    p["search_reports"] = n_os
    # ---------- OpenSearch: журнал аудита с учебным инцидентом (ЛР 13) ----------
    ip = f"10.{r.randint(10, 250)}.{r.randint(0, 250)}.{r.randint(2, 250)}"
    svc, bd = r.choice(SVC_USERS), r.choice(BACKDOOR)
    eng = r.choice(["mongodb", "postgresql", "redis"])
    t0 = datetime(2027, 3, 15, r.randint(9, 20), r.randint(0, 50), 0)
    ev, t = [], t0
    for _ in range(r.randint(25, 60)):     # фоновые штатные события
        ev.append({"@timestamp": (t0 - timedelta(minutes=r.randint(1, 600))).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "db_engine": r.choice(["mongodb", "postgresql", "redis"]), "src_ip": f"10.10.1.{r.randint(2, 60)}",
                   "user": r.choice(SVC_USERS), "action": r.choices(["auth_success", "query", "auth_failed"], [70, 25, 5])[0],
                   "severity": "INFO"})
    n_fail = r.randint(4, 9)
    for _ in range(n_fail):
        t += timedelta(seconds=r.randint(2, 6))
        ev.append({"@timestamp": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "db_engine": eng, "src_ip": ip, "user": svc,
                   "action": "auth_failed", "severity": "WARN"})
    t += timedelta(seconds=r.randint(5, 15))
    ev.append({"@timestamp": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "db_engine": eng, "src_ip": ip, "user": svc, "action": "auth_success", "severity": "INFO"})
    t += timedelta(seconds=r.randint(30, 90))
    ev.append({"@timestamp": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "db_engine": eng, "src_ip": ip, "user": svc, "action": "createUser",
               "target_user": bd, "severity": "CRITICAL"})
    t += timedelta(seconds=r.randint(30, 90))
    docs = r.randrange(50000, 300001, 5000)
    ev.append({"@timestamp": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "db_engine": eng, "src_ip": ip, "user": bd, "action": "collection_export",
               "docs_read": docs, "severity": "CRITICAL"})
    with open(os.path.join(out_dir, "audit_events.ndjson"), "w", encoding="utf-8") as fh:
        for e in ev:
            fh.write('{"index":{}}\n' + json.dumps(e, ensure_ascii=False) + "\n")
    p["incident"] = {"ip": ip, "service_user": svc, "backdoor_user": bd, "engine": eng, "failed_attempts": n_fail,
                     "exported_docs": docs, "start": t0.strftime("%Y-%m-%d %H:%M")}
    # ---------- Redis: сессии и кэш (ЛР 6) ----------
    n_sess = r.randint(200, 800)
    with open(os.path.join(out_dir, "redis_seed.txt"), "w", encoding="utf-8") as fh:
        for k in range(n_sess):
            fh.write(f'HSET session:{r.getrandbits(48):012x} student_id {r.randint(1, p["n_students"])} role student group {r.choice(groups)}\n')
        for e in ents:
            val = json.dumps(json.dumps({"title": e["title"], "quota": e["quota"]}, ensure_ascii=False), ensure_ascii=False)
            fh.write(f"SET cache:enterprise:{e['inn']} {val} EX {r.randint(240, 420)}\n")
            fh.write(f"ZADD rating:enterprises {e['quota']} \"{e['title']}\"\n")
    p["redis_sessions"] = n_sess
    pp = project_params(year, group, num)
    p["project"] = pp
    # ---------- карточка варианта ----------
    json.dump(p, open(os.path.join(out_dir, "variant.json"), "w"), ensure_ascii=False, indent=1)
    card = [f"# Карточка варианта {p['группа']}-{int(num):02d} ({year})", "",
            f"Зерно генератора: `{sd}`", "",
            "| Набор данных | Значение варианта | ЛР |", "|---|---|---|",
            f"| Анкеты студентов (PostgreSQL) | {p['n_students']} записей, навык Docker — {docker_cnt}, крупных профилей (TOAST) ≈ {p['toast_pct']} % | 3 |",
            f"| Предприятия / отчёты (MongoDB) | {n_ent} / {p['n_reports']} (утверждено {p['reports_approved']}) | 4, 5, 10, 14 |",
            f"| Сессии и кэш (Redis) | {n_sess} сессий, {n_ent} карточек предприятий | 6 |",
            f"| Посещаемость (Cassandra) / события Kafka | {cnt} отметок / {n_ev} событий | 7 |",
            f"| Граф (Neo4j) | {n_st} студентов, {len(comps)} компетенций | 8 |",
            f"| Отчёты для поиска (OpenSearch) | {n_os} документов | 9 |",
            f"| Учебный инцидент (ЛР 13) | адрес {ip}, учётная запись `{svc}`, созданный пользователь `{bd}`, СУБД {eng}, начало {p['incident']['start']} | 13 |",
            f"| Группы в данных | {', '.join(groups)} | все |", "",
            "## Проектные параметры (ЛР 1)", "",
            "| Параметр | Значение |", "|---|---|",
            f"| Предметная область (табл. А.1) | № {pp['domain_no']} «{pp['domain']}» |",
            f"| Число зарегистрированных пользователей | {pp['users']} |",
            f"| Одновременных сеансов в пиковый час | {pp['peak_sessions']} |",
            f"| Интенсивность записи событий | {pp['events_per_day']} в сутки |",
            f"| Чтение карточки основного объекта | {pp['card_reads_per_min']} в минуту, задержка до {pp['card_latency_ms']} мс |",
            f"| Проверка сеанса пользователя | задержка до {pp['session_latency_ms']} мс |",
            f"| Полнотекстовый поиск | {pp['texts']} документов, задержка до {pp['search_latency_ms']} мс |",
            f"| Срок хранения событий | {pp['retention_months']} мес. |"]
    open(os.path.join(out_dir, "variant.md"), "w", encoding="utf-8").write("\n".join(card) + "\n")
    return p


DEMO = ("демо", "ИСП-31", 0)   # параметры демонстрационной (тестовой) базы данных


if __name__ == "__main__":
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        # демонстрационный набор: одинаков у всех, загружается в базы demo_* сценарием stand/load_demo.sh
        out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "stand", "demo", "data")
        os.makedirs(out, exist_ok=True)
        p = generate(*DEMO, out)
        print(f"Демонстрационный набор сформирован в {out}: студентов {p['n_students']}, отчётов {p['n_reports']}, "
              f"предприятий {p['enterprises']}, отметок {p['attendance_rows']}")
        sys.exit(0)
    y, g, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(root, "stand", "variant")
    print(json.dumps(generate(y, g, n, out), ensure_ascii=False, indent=1))
