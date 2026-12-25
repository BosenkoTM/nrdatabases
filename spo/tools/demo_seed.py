# -*- coding: utf-8 -*-
"""Подготовка файлов загрузки демонстрационной базы данных.

Читает демонстрационный набор (stand/demo/data, создаётся командой `python3 tools/variant_gen.py --demo`)
и формирует сценарий pg_relational.sql — реляционную схему сквозного примера в 3НФ (табл. 1.4 учебника)
с данными, согласованными с документной, графовой и поисковой частями демонстрационной базы.
Запуск: python3 tools/demo_seed.py [каталог набора]
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "stand", "demo", "data")

SPEC = {"ИСП": "09.02.07 Информационные системы и программирование",
        "ПКС": "09.02.06 Сетевое и системное администрирование",
        "ИБА": "10.02.05 Обеспечение информационной безопасности автоматизированных систем",
        "САА": "09.02.06 Сетевое и системное администрирование",
        "СА": "09.02.06 Сетевое и системное администрирование"}


def lit(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def insert(table, cols, rows, batch=1000):
    out = []
    for k in range(0, len(rows), batch):
        vals = ",\n".join("(" + ", ".join(lit(x) for x in r) + ")" for r in rows[k:k + batch])
        out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n{vals};")
    return "\n".join(out)


var = json.load(open(os.path.join(D, "variant.json"), encoding="utf-8"))
ents = json.load(open(os.path.join(D, "enterprises.json"), encoding="utf-8"))
reps = json.load(open(os.path.join(D, "reports.json"), encoding="utf-8"))
graph = open(os.path.join(D, "graph.cypher"), encoding="utf-8").read()
bodies = {}
for ln in open(os.path.join(D, "reports_bulk.ndjson"), encoding="utf-8"):
    o = json.loads(ln)
    if "report_id" in o:
        bodies[o["report_id"]] = o["body_ru"]

L = ["-- Реляционная схема сквозного примера в 3НФ (табл. 1.4) — данные демонстрационной базы. Файл сформирован tools/demo_seed.py",
     "BEGIN;"]
groups = var["groups"]
L.append(insert("study_group", ["group_code", "specialty"],
                [(g, SPEC.get(re.sub(r"[-0-9]", "", g), "09.02.07 Информационные системы и программирование")) for g in groups]))
comps = re.findall(r"MERGE \(:Competence \{code: '([^']+)', title: '([^']+)'\}\)", graph)
L.append(insert("competence", ["code", "title"], comps))
# навыки студентов по правилам графа (те же связи, что в графовой части демонстрационной базы)
n_st = var["graph_students"]
rules = re.findall(r"MATCH \(s:Student\), \(c:Competence \{code: '([^']+)'\}\) WHERE s\.id % 100 < (\d+)", graph)
sc = {}
for code, share in rules:
    for i in range(1, n_st + 1):
        if i % 100 < int(share):
            sc[(i, code)] = 2 + i % 4
for sid, code, lvl in re.findall(r"MATCH \(s:Student \{id: (\d+)\}\), \(c:Competence \{code: '([^']+)'\}\) MERGE \(s\)-\[:HAS_SKILL \{level: (\d+)\}", graph):
    sc[(int(sid), code)] = int(lvl)
L.append(insert("student_competence", ["student_id", "code", "level", "confirmed_at"],
                [(s, c, l, "2026-12-%02d" % (1 + s % 28)) for (s, c), l in sorted(sc.items())]))
L.append(insert("enterprise", ["inn", "title", "quota"], [(e["inn"], e["title"], e["quota"]) for e in ents]))
L.append(insert("enterprise_location", ["inn", "city", "address"],
                [(e["inn"], loc["city"], f"ул. Учебная, д. {k + 1}") for k, e in enumerate(ents) for loc in e["locations"]]))
mentor_id, mrows = {}, []
for e in ents:
    for m in e["mentors"]:
        mrows.append((e["inn"], m, "+7 900 000-%02d-%02d" % (len(mrows) // 100, len(mrows) % 100)))
        mentor_id.setdefault(e["inn"], len(mrows))
L.append(insert("mentor", ["inn", "full_name", "phone"], mrows))
req = re.findall(r"MATCH \(e:Enterprise \{inn: '(\d+)'\}\), \(c:Competence \{code: '([^']+)'\}\) MERGE \(e\)-\[:REQUIRES \{min_level: (\d+)\}", graph)
L.append(insert("enterprise_requirement", ["inn", "code", "min_level"], sorted(set((a, b, int(c)) for a, b, c in req))))
prow, rrow, srow = [], [], []
for k, r in enumerate(reps, 1):
    prow.append((k, r["student_id"], r["enterprise_inn"], mentor_id.get(r["enterprise_inn"]), "2027-02-01", "2027-05-31"))
    rid = f"R-{r['student_id']}"
    rrow.append((rid, k, r["status"], r["score"], r["submitted_at"]["$date"], bodies.get(rid)))
    if rid in bodies:
        srow += [(rid, 1, "Введение", "Цель и задачи производственной практики."),
                 (rid, 2, "Выполненные работы", bodies[rid]),
                 (rid, 3, "Заключение", "Освоенные профессиональные компетенции.")]
L.append(insert("placement", ["placement_id", "student_id", "inn", "mentor_id", "term_start", "term_end"], prow))
L.append(insert("report", ["report_id", "placement_id", "status", "score", "submitted_at", "body"], rrow))
L.append(insert("report_section", ["report_id", "section_no", "title", "text"], srow))
sess = re.findall(r"HSET session:([0-9a-f]+) student_id (\d+)", open(os.path.join(D, "redis_seed.txt"), encoding="utf-8").read())
L.append(insert("user_session", ["session_id", "student_id", "created_at", "expires_at"],
                [(s, int(i), "2027-03-15 09:00:00+03", "2027-03-15 09:30:00+03") for s, i in sess]))
L.append("COMMIT;")
# аналитическая (колоночная) часть: отметки посещаемости с кодом группы студента
import csv
grp = {}
with open(os.path.join(D, "students.csv"), encoding="utf-8") as fh:
    for k, row in enumerate(csv.DictReader(fh), 1):
        grp[k] = row["group_code"]
with open(os.path.join(D, "attendance.csv"), encoding="utf-8") as fh, \
        open(os.path.join(D, "ch_attendance.csv"), "w", newline="", encoding="utf-8") as out:
    w = csv.writer(out)
    w.writerow(["event_ts", "enterprise_id", "student_id", "group_code", "status"])
    n_ch = 0
    for row in csv.DictReader(fh):
        w.writerow([row["event_ts"][:19], row["enterprise_id"], row["student_id"], grp.get(int(row["student_id"]), ""), row["status"]]); n_ch += 1
    for ln in open(os.path.join(D, "attendance_events.jsonl"), encoding="utf-8"):
        o = json.loads(ln)
        w.writerow([o["event_ts"], o["enterprise_id"], o["student_id"], o["group_code"], o["status"]]); n_ch += 1
open(os.path.join(D, "pg_relational.sql"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("ch_attendance.csv:", n_ch, "строк")
print("pg_relational.sql:", len(comps), "компетенций,", len(sc), "навыков,", len(prow), "направлений,", len(sess), "сеансов")
