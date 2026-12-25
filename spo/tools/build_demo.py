# -*- coding: utf-8 -*-
"""Блокноты демонстрационной базы данных (каталог demo/): приёмы работы с каждой моделью данных
на одинаковых для всех данных сквозного примера. Преподаватель показывает их на занятии,
обучающиеся повторяют запросы перед выполнением лабораторной работы.
Запуск: python3 tools/build_demo.py [--run]   (--run — выполнить блокноты на запущенном стенде)"""
import os, sys
import nbformat as nbf

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "demo")
PG = "docker exec -i edu-postgres psql -U demo_reader -d demo_db <<'SQL'\n{}\nSQL"
MG = ("docker exec -i edu-mongodb mongosh --quiet "
      "\"mongodb://dba_admin:ChangeMe_Mongo2027!@127.0.0.1:27017/demo_doc?authSource=admin&directConnection=true\" <<'JS' 2>&1 \\\n  | sed -E 's/^(rs0 \\[direct: [a-z]+\\] [a-z_]+> )+//; s/^(\\| )+//' | grep -v '^\\s*$'\n{}\nJS")
RD = "docker exec -i edu-redis redis-cli -n 1 <<'EOF'\n{}\nEOF"
CQ = "docker exec -i edu-cassandra cqlsh 127.0.0.1 9042 <<'EOF'\n{}\nEOF"
CH = "docker exec -i edu-clickhouse clickhouse-client --user dba_admin --password ChangeMe_Ch2027! --multiquery <<'EOF'\n{}\nEOF"
NJ = "docker exec -i edu-neo4j-demo cypher-shell -u neo4j -p 'ChangeMe_Neo2027!' <<'CYPHER'\n{}\nCYPHER"
OSQ = "curl -sk -u 'admin:ChangeMe_Os2027!' -H 'Content-Type: application/json' \"https://127.0.0.1:9200/{}\""
PJ = " | python3 -m json.tool --no-ensure-ascii"

HEAD = ("\n\n> **Демонстрационная база данных** одинакова у всех обучающихся и не зависит от варианта. Преподаватель "
        "показывает на ней приёмы работы, обучающиеся повторяют запросы перед лабораторной работой. Запросы блокнота "
        "только читают данные. Если данные были изменены, восстановите исходное состояние командой "
        "`./load_demo.sh <СУБД>` в каталоге `stand`.")


def nb(title, intro, steps):
    n = nbf.v4.new_notebook()
    n.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    n.cells.append(nbf.v4.new_markdown_cell(f"# {title}\n\n{intro}{HEAD}"))
    for md, code in steps:
        n.cells.append(nbf.v4.new_markdown_cell(md))
        if code:
            n.cells.append(nbf.v4.new_code_cell("%%bash\n" + code))
    n.cells.append(nbf.v4.new_markdown_cell(
        "### Вопросы для обсуждения на занятии\n\nСформулируйте, какой сценарий матрицы запросов (табл. 1.5) обслуживает "
        "каждый показанный запрос и что изменится при росте данных в 10 и 100 раз."))
    return n


BOOKS = {}

BOOKS["demo_00_overview"] = nb(
    "Демонстрационная база данных: состав и подключение",
    "Сквозной пример «Колледж: производственная практика» развёрнут во всех СУБД стенда. Демонстрационные базы "
    "имеют собственные имена и не пересекаются с базами лабораторных работ (`practice_*`), в которые загружаются данные варианта.\n\n"
    "| СУБД | Демонстрационная база | Подключение | Глава, ЛР |\n|---|---|---|---|\n"
    "| PostgreSQL | `demo_db`: анкеты `students` (jsonb) и реляционная схема 3НФ (табл. 1.4) | `127.0.0.1:5432`, `demo_reader` / `Demo_Read2027!` (только чтение) или `dba_admin` | гл. 1–2, ЛР 1, 3 |\n"
    "| MongoDB | `demo_doc`: `enterprises`, `reports` с валидатором и индексом ESR | `127.0.0.1:27017`, `dba_admin` | гл. 3, ЛР 4–5 |\n"
    "| Redis | логическая база `1`: сессии, кэш карточек, рейтинг | `redis-cli -n 1` | гл. 4, ЛР 6 |\n"
    "| Cassandra | пространство ключей `demo_log` | `127.0.0.1:9042` | гл. 5, ЛР 7 |\n"
    "| ClickHouse | `demo_olap.attendance_events` | `http://127.0.0.1:8123/play` | гл. 5, ЛР 7 |\n"
    "| Neo4j | отдельный экземпляр `edu-neo4j-demo` | `http://127.0.0.1:7475`, `neo4j://127.0.0.1:7688` | гл. 6, ЛР 8 |\n"
    "| OpenSearch | индексы `demo-reports`, `demo-audit-logs` | `https://127.0.0.1:9200`, `http://127.0.0.1:5601` | гл. 7, 9, ЛР 9, 13 |",
    [("## Объёмы данных во всех демонстрационных базах", "cd ~/nrdb_stand && ./load_demo.sh status"),
     ("## Опорные записи, общие для всех баз\n\nСтуденты 101 и 102, предприятия с ИНН 7701234567 и 7809876543, отчёт R-101 "
      "присутствуют в каждой модели данных — на них удобно сравнивать одну и ту же сущность в разных СУБД.",
      PG.format("SELECT s.student_id, s.full_name, s.group_code, g.specialty\nFROM student s JOIN study_group g USING (group_code)\nWHERE s.student_id IN (101, 102);") + "\n" +
      MG.format('printjson(db.enterprises.findOne({ inn: "7701234567" }, { _id: 0 }));') + "\n" +
      RD.format("ZREVRANGE rating:enterprises 0 2 WITHSCORES"))])

BOOKS["demo_01_relational_3nf"] = nb(
    "Реляционная схема в 3НФ и её узкие места (гл. 1, ЛР 1)",
    "Демонстрация к п. 1.8: реляционная схема сквозного примера (табл. 1.4) с данными. На ней видно, почему "
    "типовые экраны требуют соединений и какие таблицы растут неограниченно.",
    [("## Отношения схемы и число строк", PG.format(
        "SELECT relname AS table_name, n_live_tup AS rows FROM pg_stat_user_tables ORDER BY relname;")),
     ("## Сценарий 2: карточка предприятия собирается соединением четырёх таблиц", PG.format(
        "SELECT e.title, e.quota, l.city, m.full_name AS mentor, r.code AS competence, r.min_level\n"
        "FROM enterprise e\nJOIN enterprise_location l USING (inn)\nJOIN mentor m USING (inn)\n"
        "LEFT JOIN enterprise_requirement r USING (inn)\nWHERE e.inn = '7701234567';\n\n"
        "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)\nSELECT e.title, l.city, m.full_name, r.code\nFROM enterprise e\n"
        "JOIN enterprise_location l USING (inn) JOIN mentor m USING (inn) LEFT JOIN enterprise_requirement r USING (inn)\n"
        "WHERE e.inn = '7701234567';")),
     ("## Сценарий 6: подбор предприятий по компетенциям студента — соединение двух таблиц-связок", PG.format(
        "SELECT DISTINCT e.title, c.title AS competence, sc.level, er.min_level\nFROM student_competence sc\n"
        "JOIN enterprise_requirement er ON er.code = sc.code AND sc.level >= er.min_level\n"
        "JOIN enterprise e ON e.inn = er.inn\nJOIN competence c ON c.code = sc.code\nWHERE sc.student_id = 101;")),
     ("## Рост таблицы событий и поиск по тексту без учёта словоформ", PG.format(
        "SELECT to_char(event_ts, 'YYYY-MM') AS month, count(*) AS marks FROM attendance GROUP BY 1 ORDER BY 1;\n\n"
        "-- запрос пользователя «резервного копирования»: LIKE ищет буквальную подстроку и не находит другие словоформы\n"
        "SELECT count(*) FILTER (WHERE body LIKE '%резервного копирования%') AS like_query_form,\n"
        "       count(*) FILTER (WHERE body LIKE '%резервное копирование%') AS like_text_form,\n"
        "       count(*) FILTER (WHERE body IS NOT NULL) AS reports_with_text\nFROM report;"))])

BOOKS["demo_02_jsonb"] = nb(
    "Полуструктурированные данные jsonb (гл. 2, ЛР 3)",
    "Анкеты студентов `students` хранят навыки и контакты в поле `jsonb` с ограничениями `CHECK`, индексом GIN "
    "(`jsonb_path_ops`) и выраженческим индексом B-tree по адресу электронной почты.",
    [("## Структура таблицы и индексы", PG.format("\\d students")),
     ("## Выборка по вхождению `@>` и план с индексом GIN", PG.format(
        "SELECT count(*) FROM students WHERE profile @> '{\"skills\": [\"Docker\"]}';\n\n"
        "EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)\nSELECT student_id, full_name FROM students WHERE profile @> '{\"skills\": [\"Docker\"]}';")),
     ("## Точный поиск по выражению и индекс B-tree", PG.format(
        "EXPLAIN (ANALYZE, COSTS OFF)\nSELECT full_name FROM students WHERE profile -> 'contacts' ->> 'email' = 'student_101@college.ru';")),
     ("## Разбор вложенных значений и размеры с учётом TOAST", PG.format(
        "SELECT skill, count(*) FROM students, jsonb_array_elements_text(profile -> 'skills') AS skill\n"
        "GROUP BY skill ORDER BY 2 DESC LIMIT 5;\n\n"
        "SELECT pg_size_pretty(pg_relation_size('students')) AS heap,\n"
        "       pg_size_pretty(pg_total_relation_size('students')) AS total_with_toast_and_indexes;"))])

BOOKS["demo_03_documents"] = nb(
    "Документная модель (гл. 3, ЛР 4–5)",
    "Коллекции `enterprises` (площадки и наставники встроены в документ) и `reports` (ссылка на предприятие по ИНН, "
    "валидатор `$jsonSchema`, составной индекс по правилу ESR).",
    [("## Документ агрегата и статистика коллекций", MG.format(
        'printjson(db.enterprises.findOne({ inn: "7701234567" }, { _id: 0 }));\n'
        'print("Предприятий:", db.enterprises.countDocuments(), "отчётов:", db.reports.countDocuments());\n'
        'db.reports.getIndexes().forEach(i => print(i.name, JSON.stringify(i.key)));')),
     ("## Запрос сценария 3 и план выполнения с индексом ESR", MG.format(
        'const p = db.reports.find({ status: "approved", score: { $gte: 80 } }).sort({ submitted_at: -1 }).limit(10).explain("executionStats");\n'
        'print("Индекс:", p.queryPlanner.winningPlan.inputStage.inputStage ? p.queryPlanner.winningPlan.inputStage.inputStage.indexName : "-");\n'
        'print("Просмотрено ключей:", p.executionStats.totalKeysExamined, "документов:", p.executionStats.totalDocsExamined, "возвращено:", p.executionStats.nReturned);')),
     ("## Конвейер агрегации со стадией `$lookup`", MG.format(
        'db.reports.aggregate([\n  { $match: { status: "approved" } },\n'
        '  { $group: { _id: "$enterprise_inn", reports: { $sum: 1 }, avg_score: { $avg: "$score" } } },\n'
        '  { $sort: { reports: -1 } }, { $limit: 5 },\n'
        '  { $lookup: { from: "enterprises", localField: "_id", foreignField: "inn", as: "e" } },\n'
        '  { $project: { _id: 0, inn: "$_id", title: { $first: "$e.title" }, reports: 1, avg_score: { $round: ["$avg_score", 1] } } }\n'
        ']).forEach(d => printjson(d));')),
     ("## Валидатор отклоняет документ с неверным статусом", MG.format(
        'try { db.reports.insertOne({ student_id: 101, enterprise_inn: "7701234567", status: "pending", submitted_at: new Date() }); }\n'
        'catch (e) { print("Отклонено:", e.errmsg || e.message); }'))])

BOOKS["demo_04_key_value"] = nb(
    "Модель «ключ — значение» (гл. 4, ЛР 6)",
    "Логическая база Redis `1`: сессии `session:<id>` (хэш), кэш карточек `cache:enterprise:<inn>` (строка JSON со "
    "временем жизни) и рейтинг предприятий `rating:enterprises` (отсортированное множество).",
    [("## Пространство ключей по префиксам", RD.format(
        "INFO keyspace\nSCAN 0 MATCH cache:enterprise:* COUNT 1000")),
     ("## Сессия, кэш с временем жизни и рейтинг", "K=$(docker exec edu-redis redis-cli -n 1 --scan --pattern 'session:*' | head -n 1)\n"
      "echo \"Сессия: $K\"\ndocker exec edu-redis redis-cli -n 1 HGETALL \"$K\"\n" + RD.format(
        "GET cache:enterprise:7701234567\nTTL cache:enterprise:7701234567\nZREVRANGE rating:enterprises 0 4 WITHSCORES\n"
        "MEMORY USAGE cache:enterprise:7701234567"))])

BOOKS["demo_05_columns"] = nb(
    "Семейство столбцов и колоночная аналитика (гл. 5, ЛР 7)",
    "Cassandra: таблица `demo_log.attendance_by_student` с ключом партиции `(student_id, year_month)`. "
    "ClickHouse: таблица `demo_olap.attendance_events` (`MergeTree`, сортировка `(enterprise_id, student_id, event_ts)`).",
    [("## Запрос к одной партиции и трассировка", CQ.format(
        "USE demo_log;\nSELECT count(*) FROM attendance_by_student WHERE student_id = 101 AND year_month = '2027-03';\n"
        "SELECT event_ts, enterprise_id, status FROM attendance_by_student WHERE student_id = 101 AND year_month = '2027-03' LIMIT 5;")),
     ("## Запрос без ключа партиции отклоняется (ожидаемая ошибка)", CQ.format(
        "SELECT * FROM demo_log.attendance_by_student WHERE status = 'absent' LIMIT 5;").replace(
        "<<'EOF'", "<<'EOF' 2>&1 || echo 'Запрос отклонён: условие не содержит ключа партиции'", 1)),
     ("## Аналитическая сводка посещаемости в ClickHouse (сценарий 5)", CH.format(
        "SELECT enterprise_id, group_code, count() AS visits, countIf(status = 'absent') AS absent,\n"
        "       round(100 * absent / visits, 1) AS absent_pct\nFROM demo_olap.attendance_events\n"
        "GROUP BY enterprise_id, group_code ORDER BY visits DESC LIMIT 8 FORMAT PrettyCompact;\n\n"
        "SELECT name, rows, formatReadableSize(data_compressed_bytes) AS compressed, formatReadableSize(data_uncompressed_bytes) AS raw\n"
        "FROM system.parts WHERE database = 'demo_olap' AND active FORMAT PrettyCompact;"))])

BOOKS["demo_06_graph"] = nb(
    "Графовая модель (гл. 6, ЛР 8)",
    "Отдельный экземпляр Neo4j `edu-neo4j-demo` (браузер `http://127.0.0.1:7475`, подключение `neo4j://127.0.0.1:7688`): "
    "студенты, компетенции и предприятия; таблицы-связки 3НФ представлены рёбрами `HAS_SKILL {level}` и `REQUIRES {min_level}`.",
    [("## Состав графа и ограничения уникальности", NJ.format(
        "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS cnt ORDER BY label;\n"
        "MATCH ()-[r]->() RETURN type(r) AS rel, count(*) AS cnt;\nSHOW CONSTRAINTS YIELD name, labelsOrTypes, properties;")),
     ("## Сценарий 6: предприятия, которым подходят компетенции студента", NJ.format(
        "MATCH (s:Student {id: 101})-[h:HAS_SKILL]->(c:Competence)<-[r:REQUIRES]-(e:Enterprise)\n"
        "RETURN e.title AS enterprise, c.title AS competence, h.level AS level, r.min_level AS min_level;\n"
        "MATCH (s:Student)-[h:HAS_SKILL]->(c:Competence)<-[r:REQUIRES]-(e:Enterprise) WHERE h.level >= r.min_level\n"
        "RETURN e.title AS enterprise, count(DISTINCT s) AS candidates ORDER BY candidates DESC LIMIT 5;")),
     ("## План запроса с индексом ограничения уникальности", NJ.replace("cypher-shell", "cypher-shell --format verbose").format(
        "PROFILE MATCH (s:Student {id: 102})-[:HAS_SKILL]->(c) RETURN c.title;"))])

BOOKS["demo_07_search"] = nb(
    "Полнотекстовый поиск и журналы аудита (гл. 7 и 9, ЛР 9, 13)",
    "Индекс `demo-reports` с русским анализатором `ru_custom` и строгим сопоставлением полей; индекс `demo-audit-logs` "
    "с журналом аудита, в котором есть цепочка событий учебного инцидента.",
    [("## Разбор текста анализатором: словоформы приводятся к основе", OSQ.format("demo-reports/_analyze?filter_path=tokens.token") +
      " -d '{\"analyzer\": \"ru_custom\", \"text\": \"Резервным копированием и резервного копирования\"}'" + PJ),
     ("## Поиск по словам с фильтром по полю `keyword`", OSQ.format("demo-reports/_search?filter_path=hits.total,hits.hits._id,hits.hits._source.body_ru") +
      " -d '{\"size\": 3, \"query\": {\"bool\": {\"must\": {\"match\": {\"body_ru\": \"резервное копирование\"}}, "
      "\"filter\": {\"term\": {\"status\": \"approved\"}}}}}'" + PJ),
     ("## Агрегация по тегам отчётов", OSQ.format("demo-reports/_search?size=0&filter_path=aggregations") +
      " -d '{\"aggs\": {\"by_tag\": {\"terms\": {\"field\": \"tags\", \"size\": 5}}}}'" + PJ),
     ("## Журнал аудита: неудачные входы по адресам и критические действия", OSQ.format("demo-audit-logs/_search?size=0&filter_path=aggregations") +
      " -d '{\"query\": {\"term\": {\"action\": \"auth_failed\"}}, \"aggs\": {\"by_ip\": {\"terms\": {\"field\": \"src_ip\"}}}}'" + PJ + "\n" +
      OSQ.format("demo-audit-logs/_search?filter_path=hits.hits._source") +
      " -d '{\"query\": {\"term\": {\"severity\": \"CRITICAL\"}}, \"sort\": [{\"@timestamp\": \"asc\"}]}'" + PJ)])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, n in BOOKS.items():
        nbf.write(n, os.path.join(OUT, name + ".ipynb"))
        print("ok", name)
    if "--run" in sys.argv:
        from nbclient import NotebookClient
        for name in BOOKS:
            p = os.path.join(OUT, name + ".ipynb")
            n = nbf.read(p, as_version=4)
            NotebookClient(n, timeout=600, kernel_name="python3", allow_errors=True,
                           resources={"metadata": {"path": OUT}}).execute()
            nbf.write(n, p)
            print("run", name)
