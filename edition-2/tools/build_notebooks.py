"""Сборка шаблонов практических работ 2-го издания из единого описания.

Все тетради имеют одинаковую структуру:
  1) цель и связь с главой; 2) сценарий сквозного кейса и варианты для разных направлений;
  3) подготовка среды; 4) разобранные примеры; 5) задания; 6) самопроверка; 7) контрольные вопросы.
Запуск: python tools/build_notebooks.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRACTICE = ROOT / "practice"
REPO = "BosenkoTM/nrdatabases"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


SETUP = '''
# Подготовка среды: работает локально (стенд Docker Compose) и в Google Colab.
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    if not Path("nrdatabases").exists():
        subprocess.run(["git", "clone", "--depth", "1", "https://github.com/{repo}"], check=True)
    os.chdir("nrdatabases/edition-2/practice")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", {pkgs}], check=True)

# NRDB_OFFLINE=1 — учебный режим без сервера СУБД (там, где он поддерживается)
os.environ.setdefault("NRDB_OFFLINE", "{offline}")
sys.path.insert(0, str(Path.cwd()))
if not Path("../data/out/students.jsonl").exists():
    subprocess.run([sys.executable, "../data/generate_dataset.py"], check=True)

import nrdb_common as nc
'''


def header(num: int, title: str, chapter: str, goal: str, fname: str) -> dict:
    badge = f"https://colab.research.google.com/github/{REPO}/blob/main/edition-2/practice/{fname}"
    return md(f"""
# Практическая работа {num}. {title}

[![Открыть в Colab](https://colab.research.google.com/assets/colab-badge.svg)]({badge})

**Глава учебника:** {chapter}

**Цель работы.** {goal}
""")


def variants(platform: str, rows: list[tuple[str, str, str]]) -> dict:
    table = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows)
    return md(f"""
## Сценарий

**Основной вариант — цифровая образовательная платформа.** {platform}

Платформа — одновременно учебная среда и организация с бизнес-процессами: каталог курсов, записи и оплаты корпоративных клиентов, учебная аналитика и ИИ-ассистент. Поэтому задания понятны обучающимся разных направлений. Пример реальной системы этого класса — проект [EduTutor](https://github.com/BosenkoTM/llm-data-analytics-tutor).

**Варианты для индивидуальных заданий.** Структура заданий та же, меняется предметная область:

| Вариант | Предметная область | Что соответствует сущностям платформы |
|---|---|---|
{table}
""")


def tasks(items: list[str]) -> dict:
    body = "\n".join(f"{i}. {t}" for i, t in enumerate(items, 1))
    return md(f"## Задания\n\n{body}\n\nРешения оформляйте в ячейках ниже; не меняйте сигнатуры функций, они используются в самопроверке.")


def questions(items: list[str]) -> dict:
    body = "\n".join(f"{i}. {t}" for i, t in enumerate(items, 1))
    return md(f"## Контрольные вопросы\n\n{body}")


def notebook(cells: list[dict]) -> dict:
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                         "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


NB: dict[str, list[dict]] = {}

# --------------------------------------------------------------------- Глава 2
f = "ch02_mongodb_course_catalog.ipynb"
NB[f] = [
    header(1, "Каталог курсов и записи обучающихся (MongoDB)", "2. Документо-ориентированные СУБД",
           "освоить проектирование документов (встраивание и ссылки), CRUD-операции, индексы и конвейер агрегации.", f),
    variants("Платформа хранит каталог курсов с темами, записи обучающихся и оплаты корпоративных клиентов. "
             "Нужно спроектировать коллекции и построить отчёты для учебного офиса и отдела продаж.",
             [("А", "Образовательная платформа (основной)", "курс, тема, обучающийся, запись, оплата"),
              ("Б1", "Интернет-магазин", "товар, категория, покупатель, заказ, платёж"),
              ("Б2", "Банк", "продукт, условия, клиент, договор, платёж"),
              ("Б3", "Кадровая служба", "вакансия, требования, кандидат, отклик, оффер")]),
    code(SETUP.format(repo=REPO, pkgs='"pymongo", "mongomock", "python-dotenv"', offline="1")),
    md("## Пример 1. Загрузка данных: встраивание и ссылки\n\nТемы курса встраиваются в документ курса (читаются вместе), а записи хранятся отдельной коллекцией со ссылкой на курс и обучающегося (их много, и они меняются независимо)."),
    code('''
db = nc.mongo_db("edu")
topics = {t["topic_id"]: t for t in nc.load("topics")}
db.courses.drop(); db.students.drop(); db.enrollments.drop(); db.payments.drop()

courses = []
for c in nc.load("courses"):
    c["_id"] = c.pop("course_id")
    c["topics"] = [{"topic_id": t, "title": topics[t]["title"]} for t in c["topics"]]  # встраивание
    courses.append(c)
db.courses.insert_many(courses)
db.students.insert_many([{**s, "_id": s["student_id"]} for s in nc.load("students")])
db.enrollments.insert_many(nc.load("enrollments"))                                   # ссылки
db.payments.insert_many(nc.load("payments"))
print({name: db[name].count_documents({}) for name in ["courses", "students", "enrollments", "payments"]})
'''),
    md("## Пример 2. Индекс и поиск записей обучающегося"),
    code('''
db.enrollments.create_index([("student_id", 1), ("course_id", 1)], unique=True)
for e in db.enrollments.find({"student_id": "S0001"}, {"_id": 0, "course_id": 1, "status": 1}):
    print(e)
'''),
    md("## Пример 3. Конвейер агрегации: выручка корпоративного курса по клиентам"),
    code('''
pipeline = [
    {"$match": {"status": "paid"}},
    {"$group": {"_id": "$payer", "revenue_rub": {"$sum": "$amount_rub"}, "payments": {"$sum": 1}}},
    {"$sort": {"revenue_rub": -1}},
]
for row in db.payments.aggregate(pipeline):
    print(row)
'''),
    tasks([
        "Напишите функцию `enroll(student_id, course_id)`, которая создаёт запись со статусом `active` и не допускает повторной записи на тот же курс.",
        "Постройте отчёт: число активных записей по каждому курсу с названием курса (используйте `$lookup`).",
        "Найдите курсы, в которые встроена тема `T08`, и выведите их названия.",
        "Для варианта Б опишите, какие данные вы встроите в документ, а какие вынесете в отдельную коллекцию, и почему.",
    ]),
    code('''
def enroll(student_id: str, course_id: str) -> bool:
    """Возвращает True, если запись создана, и False, если она уже существовала."""
    # TODO: ваше решение
    raise NotImplementedError

def active_by_course() -> dict[str, int]:
    """Возвращает словарь {название курса: число активных записей}."""
    # TODO: ваше решение
    raise NotImplementedError
'''),
    md("## Самопроверка"),
    code('''
assert enroll("S0001", "C04") in (True, False)
assert enroll("S0001", "C04") is False, "повторная запись должна отклоняться"
report = active_by_course()
assert sum(report.values()) == db.enrollments.count_documents({"status": "active"})
print("Проверка пройдена")
'''),
    questions([
        "Когда встраивание связанных данных предпочтительнее ссылок, а когда — наоборот?",
        "Как уникальный составной индекс защищает данные от повторной записи?",
        "Какие стадии конвейера агрегации выгодно ставить первыми и почему?",
    ]),
]

# --------------------------------------------------------------------- Глава 3
f = "ch03_redis_realtime.ipynb"
NB[f] = [
    header(2, "Сессии, рейтинг и ограничение запросов (Redis)", "3. Базы данных «ключ-значение» (Redis)",
           "освоить структуры данных Redis, время жизни ключей и типовые шаблоны: сессии, рейтинги, ограничение частоты запросов, кэш.", f),
    variants("Во время онлайн-викторины платформа хранит сессии, обновляет рейтинг участников в реальном времени и ограничивает частоту обращений к ИИ-ассистенту.",
             [("А", "Образовательная платформа (основной)", "сессия, рейтинг викторины, лимит обращений к ассистенту"),
              ("Б1", "Интернет-магазин", "корзина, рейтинг продаж, лимит запросов к API"),
              ("Б2", "Банк", "сессия мобильного приложения, топ операций, защита от перебора кодов"),
              ("Б3", "Логистика", "статус курьера, рейтинг курьеров, лимит запросов трекинга")]),
    code(SETUP.format(repo=REPO, pkgs='"redis", "fakeredis", "python-dotenv"', offline="1")),
    md("## Пример 1. Сессия с ограниченным временем жизни (Hash + TTL)"),
    code('''
r = nc.redis_client()
r.flushdb()
r.hset("session:S0001", mapping={"name": "Наталья Михайлова", "course": "C01"})
r.expire("session:S0001", 1800)            # 30 минут
print(r.hgetall("session:S0001"), r.ttl("session:S0001"))
'''),
    md("## Пример 2. Рейтинг викторины (Sorted Set)"),
    code('''
quiz = [e for e in nc.load("events") if e["event_type"] == "submit_quiz" and e["course_id"] == "C01"]
for e in quiz:
    r.zincrby("quiz:C01:leaderboard", e["score"], e["student_id"])
print(r.zrevrange("quiz:C01:leaderboard", 0, 4, withscores=True))
'''),
    md("## Пример 3. Ограничение частоты обращений к ассистенту (фиксированное окно)"),
    code('''
def allow_request(student_id: str, limit: int = 5, window_s: int = 60) -> bool:
    key = f"rate:assistant:{student_id}"
    count = r.incr(key)
    if count == 1:
        r.expire(key, window_s)
    return count <= limit

print([allow_request("S0002") for _ in range(7)])
'''),
    tasks([
        "Реализуйте кэш ответов ассистента по шаблону Cache-Aside: функция `cached_answer(question, compute)` возвращает ответ из Redis или вычисляет его через `compute` и сохраняет на 10 минут.",
        "Нормализуйте вопрос (регистр, пробелы, знак вопроса), чтобы одинаковые по смыслу формулировки попадали в один ключ. Почему для перефразированных вопросов нужен семантический кэш (гл. 7)?",
        "Замените фиксированное окно скользящим окном на Sorted Set и сравните поведение на границе окна.",
        "Для варианта Б оцените, какие ключи требуют TTL и какой срок жизни вы выберете.",
    ]),
    code('''
def cached_answer(question: str, compute) -> str:
    # TODO: ваше решение
    raise NotImplementedError
'''),
    md("## Самопроверка"),
    code('''
calls = []
def slow(q):
    calls.append(q)
    return "ответ"
assert cached_answer("Что такое CAP?", slow) == "ответ"
assert cached_answer("  что такое cap  ", slow) == "ответ"
assert len(calls) == 1, "второй вызов должен обслуживаться из кэша"
print("Проверка пройдена")
'''),
    questions([
        "Почему однопоточная модель выполнения команд Redis не мешает обслуживать тысячи клиентов?",
        "Чем различаются механизмы сохранения RDB и AOF и что выбрать для сессий?",
        "Как защититься от одновременного пересчёта популярного ключа после истечения TTL?",
    ]),
]

# --------------------------------------------------------------------- Глава 4
f = "ch04_cassandra_learning_events.ipynb"
NB[f] = [
    header(3, "Журнал учебных событий (Cassandra)", "4. Колоночные базы данных",
           "спроектировать таблицы от запросов, выбрать ключ партиционирования и уровень согласованности.", f),
    variants("Платформа фиксирует каждое действие обучающегося: просмотр материала, попытку теста, вопрос ассистенту. Аналитику нужны лента событий обучающегося за день и статистика по темам курса.",
             [("А", "Образовательная платформа (основной)", "событие обучения, обучающийся, день, тема"),
              ("Б1", "Интернет-вещи", "показание датчика, устройство, час, тип датчика"),
              ("Б2", "Интернет-магазин", "клик, посетитель, сессия, категория товара"),
              ("Б3", "Банк", "операция по карте, клиент, день, категория расхода")]),
    code(SETUP.format(repo=REPO, pkgs='"cassandra-driver", "python-dotenv"', offline="0")),
    md("Для работы нужен запущенный стенд: `docker compose --profile ch04 up -d` (первый запуск Cassandra занимает 1–2 минуты)."),
    code('''
session = nc.cassandra_session()
session.execute("""CREATE KEYSPACE IF NOT EXISTS edu
  WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}""")
session.set_keyspace("edu")
# Запрос 1: события обучающегося за день -> партиция (student_id, day)
session.execute("""CREATE TABLE IF NOT EXISTS events_by_student_day (
  student_id text, day date, ts timestamp, event_type text, course_id text, topic_id text, score int,
  PRIMARY KEY ((student_id, day), ts)) WITH CLUSTERING ORDER BY (ts DESC)""")
'''),
    code('''
from datetime import datetime
insert = session.prepare("""INSERT INTO events_by_student_day
  (student_id, day, ts, event_type, course_id, topic_id, score) VALUES (?, ?, ?, ?, ?, ?, ?)""")
for e in nc.load("events")[:3000]:
    ts = datetime.fromisoformat(e["ts"])
    session.execute(insert, (e["student_id"], ts.date(), ts, e["event_type"], e["course_id"], e["topic_id"], e.get("score")))
rows = session.execute("SELECT ts, event_type, topic_id FROM events_by_student_day WHERE student_id=%s AND day=%s LIMIT 5",
                       ("S0001", datetime(2027, 2, 12).date()))
print(list(rows))
'''),
    tasks([
        "Спроектируйте таблицу `quiz_scores_by_topic` для запроса «все результаты тестов по теме курса за месяц» и обоснуйте ключ партиционирования.",
        "Оцените размер наибольшей партиции для вашей схемы на данных кейса и при росте числа обучающихся в 100 раз.",
        "Выполните чтение с уровнями согласованности ONE и QUORUM; объясните, какой уровень нужен учебной аналитике и почему.",
        "Для варианта Б составьте список запросов и по одной таблице на каждый запрос.",
    ]),
    code('''
# TODO: CREATE TABLE quiz_scores_by_topic (...)
'''),
    questions([
        "Почему в Cassandra таблицы проектируют от запросов, а не от сущностей?",
        "Что произойдёт при запросе без указания ключа партиционирования?",
        "Как связаны уровни согласованности чтения и записи с гарантией R + W > N?",
    ]),
]

# --------------------------------------------------------------------- Глава 5
f = "ch05_neo4j_learning_paths.ipynb"
NB[f] = [
    header(4, "Граф тем и рекомендация учебной траектории (Neo4j)", "5. Графовые базы данных (Neo4j)",
           "построить граф знаний курса, писать запросы Cypher и применять алгоритмы на графах.", f),
    variants("Темы курса связаны пререквизитами, обучающиеся осваивают темы. Нужно рекомендовать следующую тему, все пререквизиты которой уже освоены, и найти ключевые темы курса.",
             [("А", "Образовательная платформа (основной)", "тема, пререквизит, обучающийся, освоил"),
              ("Б1", "Интернет-магазин", "товар, «покупают вместе», покупатель, купил"),
              ("Б2", "Банк", "клиент, перевод, счёт (выявление подозрительных цепочек)"),
              ("Б3", "Организация", "сотрудник, руководитель, проект, компетенция")]),
    code(SETUP.format(repo=REPO, pkgs='"neo4j", "python-dotenv"', offline="0")),
    code('''
driver = nc.neo4j_driver()
topics = nc.load("topics")
quiz = [e for e in nc.load("events") if e["event_type"] == "submit_quiz" and e["score"] >= 70]
with driver.session() as s:
    s.run("MATCH (n) DETACH DELETE n")
    s.run("UNWIND $rows AS t MERGE (:Topic {id: t.topic_id, title: t.title})", rows=topics)
    s.run("""UNWIND $rows AS t UNWIND t.prerequisites AS p
             MATCH (a:Topic {id: p}), (b:Topic {id: t.topic_id}) MERGE (a)-[:PREREQ_OF]->(b)""", rows=topics)
    s.run("""UNWIND $rows AS e MERGE (st:Student {id: e.student_id})
             WITH st, e MATCH (t:Topic {id: e.topic_id}) MERGE (st)-[:MASTERED]->(t)""", rows=quiz)
'''),
    md("## Пример. Следующая тема, все пререквизиты которой освоены"),
    code('''
query = """
MATCH (st:Student {id: $sid}), (t:Topic)
WHERE NOT (st)-[:MASTERED]->(t)
  AND ALL(x IN [(p)-[:PREREQ_OF]->(t) | p] WHERE (st)-[:MASTERED]->(x))
RETURN t.id AS id, t.title AS title ORDER BY id LIMIT 3
"""
with driver.session() as s:
    print(s.run(query, sid="S0001").data())
'''),
    tasks([
        "Найдите самую длинную цепочку пререквизитов и выведите её темы по порядку.",
        "Вычислите PageRank тем (библиотека Graph Data Science) и объясните, почему лидирующие темы важны для курса.",
        "Найдите обучающихся, освоивших тему T08 без освоения T07, и предложите объяснение.",
        "Для варианта Б постройте модель графа (узлы, связи, свойства) и один рекомендательный запрос.",
    ]),
    questions([
        "Почему обход связей в графовой СУБД не зависит от общего размера базы?",
        "Чем модель property graph отличается от реляционной таблицы связей?",
        "Как граф знаний курса используется в GraphRAG (гл. 5 и 7)?",
    ]),
]

# --------------------------------------------------------------------- Глава 6
f = "ch06_elasticsearch_course_search.ipynb"
NB[f] = [
    header(5, "Поиск по учебным материалам (Elasticsearch)", "6. Поисковые системы (Elasticsearch)",
           "освоить индексацию с русским анализатором, Query DSL, нечёткий поиск, подсказки и агрегации.", f),
    variants("Обучающиеся ищут материалы курса по словам из лекций, допускают опечатки и ждут подсказок при наборе.",
             [("А", "Образовательная платформа (основной)", "учебный материал, тема, курс"),
              ("Б1", "Интернет-магазин", "карточка товара, категория, бренд"),
              ("Б2", "Банк", "статья базы знаний службы поддержки"),
              ("Б3", "Кадровая служба", "вакансия, навыки, город")]),
    code(SETUP.format(repo=REPO, pkgs='"elasticsearch<9", "python-dotenv"', offline="0")),
    code('''
es = nc.es_client()
index = "materials"
es.options(ignore_status=404).indices.delete(index=index)
es.indices.create(index=index, mappings={"properties": {
    "text": {"type": "text", "analyzer": "russian"},
    "topic_id": {"type": "keyword"},
    "suggest": {"type": "completion"}}})
for m in nc.load("materials"):
    es.index(index=index, id=m["material_id"], document={**m, "suggest": m["text"].split()[:3]})
es.indices.refresh(index=index)
res = es.search(index=index, query={"match": {"text": "индексы графа"}}, size=3)
for h in res["hits"]["hits"]:
    print(round(h["_score"], 2), h["_source"]["text"][:90])
'''),
    tasks([
        "Выполните нечёткий поиск по запросу с опечаткой «эмбединг» и объясните параметр `fuzziness`.",
        "Постройте агрегацию: число материалов по темам.",
        "Сравните результаты поиска со стандартным и русским анализатором на трёх запросах.",
        "Для варианта Б спроектируйте отображение полей (mapping) и один запрос с фильтром и сортировкой.",
    ]),
    questions([
        "Как устроен инвертированный индекс и почему поиск по нему быстрый?",
        "Чем запрос `match` отличается от `term`?",
        "Когда полнотекстового поиска недостаточно и нужен векторный (гл. 7)?",
    ]),
]

# --------------------------------------------------------------------- Глава 7
f = "ch07_vector_search_rag.ipynb"
NB[f] = [
    header(6, "Семантический поиск по учебным материалам (Chroma и pgvector)", "7. Векторные базы данных",
           "вычислить эмбеддинги, выполнить векторный поиск с фильтрами в двух системах и оценить качество поиска метрикой Recall@k.", f),
    variants("ИИ-ассистент платформы отвечает на вопросы по материалам курса. Ему нужен поиск фрагментов «по смыслу», а не по совпадению слов.",
             [("А", "Образовательная платформа (основной)", "фрагмент материала, тема, вопрос обучающегося"),
              ("Б1", "Компания", "пункт регламента, раздел, вопрос сотрудника"),
              ("Б2", "Банк", "ответ FAQ, продукт, обращение клиента"),
              ("Б3", "Интернет-магазин", "описание товара, категория, запрос покупателя")]),
    code(SETUP.format(repo=REPO, pkgs='"chromadb", "sentence-transformers", "psycopg[binary]", "pgvector", "python-dotenv"', offline="0")),
    md("Модель `intfloat/multilingual-e5-small` работает локально и поддерживает русский язык. Для моделей E5 к тексту добавляют префиксы `query:` и `passage:`."),
    code('''
import chromadb
model = nc.embedder()
materials = nc.load("materials")
emb = model.encode([f"passage: {m['text']}" for m in materials], normalize_embeddings=True)

client = chromadb.EphemeralClient()      # для стенда: chromadb.HttpClient(host="localhost", port=8000)
col = client.get_or_create_collection("materials", metadata={"hnsw:space": "cosine"})
col.add(ids=[m["material_id"] for m in materials], embeddings=emb.tolist(),
        documents=[m["text"] for m in materials], metadatas=[{"topic_id": m["topic_id"]} for m in materials])

q = model.encode(["query: как найти похожие тексты по смыслу"], normalize_embeddings=True)
print(col.query(query_embeddings=q.tolist(), n_results=3)["documents"])
'''),
    md("## Поиск с фильтром по метаданным (листинги 7.2–7.3)"),
    code('''
def search(question, k=3, where=None):
    qv = model.encode([f"query: {question}"], normalize_embeddings=True)
    r = col.query(query_embeddings=qv.tolist(), n_results=k, where=where)
    # Chroma возвращает расстояние; сходство = 1 - расстояние
    return [(i, round(1 - d, 3)) for i, d in zip(r["ids"][0], r["distances"][0])]

print(search("как ускорить чтение повторяющихся данных"))          # в книге: M008, M006, M007
print(search("как найти похожие тексты по смыслу",
             where={"topic_id": {"$in": ["T07", "T08", "T09", "T10"]}}))  # M014, M015, M018
'''),
    md("## Гибридный поиск: слияние рангов RRF (листинг 7.4)"),
    code('''
def rrf(*rankings, k=60):
    score = {}
    for ranking in rankings:
        for r_, doc_id in enumerate(ranking, start=1):
            score[doc_id] = score.get(doc_id, 0) + 1 / (k + r_)
    return sorted(score, key=score.get, reverse=True)

vector = [i for i, _ in search("почему обход связей быстрый")]   # ['M006', 'M011', 'M016']
bm25 = ["M011", "M012"]            # результат Elasticsearch из работы 5
print(rrf(vector, bm25))           # ['M011', 'M006', 'M012', 'M016']
'''),
    md("## Оценка качества: Recall@k и MRR на эталонном наборе (листинг 7.10)"),
    code('''
GOLD = {  # вопрос -> тема, в которой есть ответ
    "Что выбрать: встраивание или ссылки?": "T03",
    "Почему поиск по ключу работает быстро?": "T04",
    "Как распределяются строки по узлам кластера?": "T05",
    "Как найти ближайшие векторы быстро?": "T08",
    "Что передаётся модели вместе с вопросом?": "T09",
    "Почему обход связей в графе быстрый?": "T06",
    "Как найти похожие тексты по смыслу?": "T08",
}
def ranked_topics(question, k):
    qv = model.encode([f"query: {question}"], normalize_embeddings=True)
    res = col.query(query_embeddings=qv.tolist(), n_results=k)
    return [m["topic_id"] for m in res["metadatas"][0]]

def recall_at_k(k: int = 3) -> float:
    return sum(t in ranked_topics(q, k) for q, t in GOLD.items()) / len(GOLD)

def mrr(depth: int = 22) -> float:
    return sum(1 / (ranked_topics(q, depth).index(t) + 1) for q, t in GOLD.items()) / len(GOLD)

print({k: round(recall_at_k(k), 2) for k in (1, 3, 5)}, round(mrr(), 2))   # в книге: {1: 0.86, 3: 1.0, 5: 1.0} 0.93
'''),
    md("## Семантический кэш и выбор порога (листинг 7.11)\n\nПорог сходства подбирается для конкретной модели: у multilingual-e5-small перефразировка может получить меньшее сходство, чем посторонний вопрос."),
    code('''
cache = client.get_or_create_collection("answer_cache", metadata={"hnsw:space": "cosine"})

def cached_answer(question, generate, threshold=0.9):
    qv = model.encode([f"query: {question}"], normalize_embeddings=True).tolist()
    hit = cache.query(query_embeddings=qv, n_results=1)
    if hit["ids"][0] and 1 - hit["distances"][0][0] >= threshold:
        return hit["metadatas"][0][0]["answer"], True
    answer = generate(question)
    cache.add(ids=[str(cache.count())], embeddings=qv, documents=[question], metadatas=[{"answer": answer}])
    return answer, False

for q in ["Что такое HNSW?", "Расскажи, как устроен индекс HNSW", "Что такое теорема CAP?"]:
    print(q, cached_answer(q, lambda x: f"ответ на «{x}»")[1])    # False, True, False
'''),
    tasks([
        "Загрузите те же векторы в PostgreSQL с расширением pgvector, постройте индекс HNSW и сравните выдачу с Chroma.",
        "Объясните разницу между предварительной, последующей и совместной фильтрацией (рис. 7.4) на примере запроса с фильтром по курсу.",
        "Расширьте эталонный набор до 10 вопросов и сравните Recall@3 и MRR для двух моделей эмбеддингов.",
        "Подберите порог семантического кэша на 10 размеченных парах вопросов (перефразировка / посторонний вопрос).",
        "Для варианта Б подготовьте 10 фрагментов текста и 5 эталонных вопросов, оцените Recall@3.",
    ]),
    questions([
        "Почему для текстов чаще используют косинусное сходство, а не евклидово расстояние?",
        "Что даёт приближённый поиск (HNSW) по сравнению с точным перебором и чем за это платят?",
        "Чем специализированная векторная СУБД отличается от векторного поиска в универсальной СУБД?",
    ]),
]

# --------------------------------------------------------------------- Глава 8
f = "ch08_agents_memory_tools.ipynb"
NB[f] = [
    header(7, "Агент-ассистент обучения: инструменты и память", "8. СУБД в агентных системах ИИ",
           "подключить СУБД к агенту как инструменты и как память, ограничить права агента и вести журнал его действий.", f),
    variants("Агент-тьютор отвечает на вопрос обучающегося: ищет материалы, проверяет прогресс и рекомендует следующую тему. "
             "Он хранит рабочую память диалога в Redis, историю — в MongoDB и обращается к графу тем.",
             [("А", "Образовательная платформа (основной)", "агент-тьютор, материалы, прогресс, траектория"),
              ("Б1", "Интернет-магазин", "агент поддержки: заказы, статусы доставки, рекомендации"),
              ("Б2", "Банк", "агент-консультант: продукты, лимиты, история обращений (только чтение)"),
              ("Б3", "Аналитический отдел", "агент-аналитик: отчёты продаж по запросу на естественном языке")]),
    code(SETUP.format(repo=REPO, pkgs='"pymongo", "mongomock", "redis", "fakeredis", "requests", "python-dotenv"', offline="1")),
    md("## Данные и инструменты агента (листинги 8.1–8.2)\n\nКаждый инструмент выполняет одно действие только на чтение. Код обучающегося подставляет приложение из сеанса, а не модель. В офлайн-режиме поиск выполняется по совпадению слов (в работе 6 — векторный), а `next_topics` — расчётом на Python, эквивалентным запросу Cypher из работы 4."),
    code('''
import json, re, time
from datetime import datetime, timezone

db, r = nc.mongo_db("edu"), nc.redis_client()
for name in ("enrollments", "events", "topics"):
    if db[name].estimated_document_count() == 0:
        db[name].insert_many(nc.load(name))
MATERIALS = nc.load("materials")

TOOL_SPECS = [
    {"name": "search_materials", "description": "Найти фрагменты учебных материалов по смыслу",
     "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "student_courses", "description": "Курсы, на которые записан обучающийся",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "next_topics", "description": "Темы, все пререквизиты которых уже освоены",
     "parameters": {"type": "object", "properties": {}}},
]

def search_materials(query: str, k: int = 2) -> list[dict]:
    """Офлайн: совпадение слов. В работе 6 заменяется векторным поиском (листинг 8.2)."""
    words = set(re.findall(r"\\w+", query.lower()))
    scored = sorted(MATERIALS, key=lambda m: -len(words & set(re.findall(r"\\w+", m["text"].lower()))))
    return [{"id": m["material_id"], "text": m["text"]} for m in scored[:k]]

def student_courses(student_id: str) -> list[str]:
    cur = db.enrollments.find({"student_id": student_id, "status": {"$ne": "dropped"}},
                              {"_id": 0, "course_id": 1}).limit(20)
    return sorted(e["course_id"] for e in cur)

def next_topics(student_id: str) -> list[str]:
    """Освоенные темы — тесты с результатом не ниже 70 (как в работе 4)."""
    done = set(db.events.distinct("topic_id", {"student_id": student_id,
                                               "event_type": "submit_quiz", "score": {"$gte": 70}}))
    return sorted(t["topic_id"] for t in db.topics.find({}, {"_id": 0})
                  if t["topic_id"] not in done and all(p in done for p in t["prerequisites"]))

TOOLS = {"search_materials": search_materials, "student_courses": student_courses, "next_topics": next_topics}
'''),
    md("## Память и слой политики (листинги 8.8–8.11)"),
    code('''
def remember(session_id: str, role: str, text: str) -> None:
    key = f"chat:{session_id}"
    r.rpush(key, json.dumps({"role": role, "text": text}, ensure_ascii=False))
    r.ltrim(key, -10, -1)          # рабочая память: 10 последних реплик
    r.expire(key, 3600)            # сеанс забывается через час
    db.sessions.update_one({"_id": session_id},
                           {"$push": {"messages": {"role": role, "text": text}},
                            "$set": {"updated_at": datetime.now(timezone.utc)}}, upsert=True)

db.sessions.create_index("updated_at", expireAfterSeconds=180 * 24 * 3600)

WRITE_TOOLS = set()                # изменяющие инструменты (задание 3)

def call_tool(session, name, args, approved_by=None):
    entry = {"session": session["id"], "user": session["student_id"], "tool": name,
             "args": args, "ts": datetime.now(timezone.utc)}
    if name not in TOOLS:
        entry["status"] = "denied"
        db.agent_audit.insert_one(entry)
        raise PermissionError(f"инструмент {name} не разрешён")
    if name in WRITE_TOOLS and approved_by is None:
        entry["status"] = "needs_approval"
        db.agent_audit.insert_one(entry)
        return {"status": "требуется подтверждение преподавателя"}
    if name != "search_materials":                    # данные обучающегося — из сеанса
        args = {"student_id": session["student_id"]}
    t0 = time.perf_counter()
    result = TOOLS[name](**args)
    entry.update(status="ok", ms=(time.perf_counter() - t0) * 1000)
    db.agent_audit.insert_one(entry)
    return result
'''),
    md("## Цикл агента (листинг 8.3)\n\nПри запущенном Ollama (`OLLAMA_URL`) план составляет языковая модель; без неё — простое правило."),
    code('''
import os, requests

def ask_llm(prompt: str) -> str:
    url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    resp = requests.post(f"{url}/api/chat", timeout=60, json={
        "model": os.getenv("LLM_MODEL", "qwen2.5:7b"), "stream": False,
        "messages": [{"role": "user", "content": prompt}]})
    return resp.json()["message"]["content"]

PLAN_PROMPT = ("Ты — агент-тьютор. Инструменты: {tools}\\n"
               "Верни только JSON-массив вызовов [{{\\"tool\\": \\"...\\", \\"args\\": {{...}}}}].\\n"
               "Вопрос: {question}")

def rule_plan(question: str) -> list[dict]:
    calls = [{"tool": "student_courses", "args": {}},
             {"tool": "search_materials", "args": {"query": question}}]
    if re.search(r"дальше|следующ", question.lower()):
        calls.append({"tool": "next_topics", "args": {}})
    return calls

def plan(question: str) -> list[dict]:
    try:
        raw = ask_llm(PLAN_PROMPT.format(tools=json.dumps(TOOL_SPECS, ensure_ascii=False), question=question))
        return json.loads(raw)
    except Exception:              # нет модели или ответ не JSON
        return rule_plan(question)

def run_agent(session: dict, question: str, max_steps: int = 4) -> dict:
    remember(session["id"], "user", question)
    observations = {}
    for call in plan(question)[:max_steps]:
        observations[call["tool"]] = call_tool(session, call["tool"], call.get("args", {}))
    remember(session["id"], "assistant", json.dumps(observations, ensure_ascii=False))
    return observations

session = {"id": "demo-1", "student_id": "S0001"}      # в реальной системе — из авторизации
obs = run_agent(session, "Как устроен индекс HNSW и что изучать дальше?")
print(obs["student_courses"], [m["id"] for m in obs["search_materials"]], obs["next_topics"])
try:
    call_tool(session, "drop_collection", {"name": "events"})
except PermissionError as e:
    print("Отказ:", e)
'''),
    md("## Отчёт по журналу действий (листинг 8.13)"),
    code('''
for row in db.agent_audit.aggregate([
        {"$group": {"_id": {"tool": "$tool", "status": "$status"}, "calls": {"$sum": 1}, "avg_ms": {"$avg": "$ms"}}},
        {"$sort": {"calls": -1}}]):
    print(row["_id"]["tool"], row["_id"]["status"], row["calls"])
'''),
    md("""## Подключение СУБД через Model Context Protocol

Агентные среды (IDE, ассистенты) подключают СУБД через MCP-серверы. Пример конфигурации официального MCP-сервера MongoDB в режиме только чтения (сверьте параметры с актуальной документацией):

```json
{
  "mcpServers": {
    "mongodb-edu": {
      "command": "npx",
      "args": ["-y", "mongodb-mcp-server@latest", "--readOnly"]
    }
  }
}
```

Строка подключения с паролем не записывается в файл: задайте её переменной окружения `MDB_MCP_CONNECTION_STRING`. Пользователь `agent_tutor` создаётся с ролью `tutorAgent` (листинг 8.5 учебника): чтение коллекций `materials` и `enrollments`, запись только в `agent_audit`."""),
    tasks([
        "Замените офлайн-версию `next_topics` запросом Cypher к Neo4j (листинг 8.2, профиль стенда `ch08`) и сравните результаты.",
        "Замените `search_materials` векторным поиском из работы 6 и сравните ответы на пять вопросов.",
        "Добавьте изменяющий инструмент `set_level(level)` в `TOOLS` и `WRITE_TOOLS`; убедитесь, что без подтверждения он не выполняется, а попытка записана в журнал.",
        "Дополните отчёт по журналу `agent_audit` средним временем ответа и долей отклонённых вызовов.",
        "Для варианта Б опишите набор инструментов, права доступа агента и данные, которые нельзя передавать языковой модели.",
        "Задание администратора: создайте в MongoDB роль агента (листинг 8.5) и проверьте, что запись в чужие коллекции отклоняется СУБД.",
    ]),
    questions([
        "Чем память агента отличается от базы знаний RAG?",
        "Почему агенту выдают инструменты только на чтение и как организовать подтверждение изменяющих операций человеком?",
        "Какие риски создаёт передача агенту данных из СУБД и как их снизить?",
    ]),
]

# --------------------------------------------------------------------- Глава 9
f = "ch09_architecture_design.ipynb"
NB[f] = [
    header(8, "Проектирование архитектуры хранения данных", "9. Выбор и проектирование NoSQL-решений",
           "обосновать выбор СУБД для каждой подсистемы, применить паттерны CQRS и Event Sourcing и оформить архитектурное решение.", f),
    variants("Требуется спроектировать хранение данных всей образовательной платформы: каталог, записи и оплаты, события обучения, поиск, ассистент и агент.",
             [("А", "Образовательная платформа (основной)", "все подсистемы работ 1–7"),
              ("Б1", "Необанк (решение — приложение К)", "счета, операции, история, уведомления"),
              ("Б2", "Маркетплейс", "каталог, заказы, отзывы, рекомендации, поиск"),
              ("Б3", "Школа (для 44.04.01)", "электронный журнал, расписание, задания, ассистент учителя")]),
    md("""## Шаблон архитектурного решения (ADR)

| Подсистема | Основные запросы | Требования (объём, задержка, согласованность) | Выбранная СУБД | Обоснование и альтернатива |
|---|---|---|---|---|
| Каталог курсов |  |  |  |  |
| Записи и оплаты |  |  |  |  |
| События обучения |  |  |  |  |
| Поиск по материалам |  |  |  |  |
| ИИ-ассистент и агент |  |  |  |  |

```mermaid
flowchart LR
  U([Обучающийся]) --> API[API платформы]
  API --> M[(MongoDB: каталог, записи)]
  API --> R[(Redis: сессии, кэш)]
  API --> C[(Cassandra: события)]
  API --> E[(Elasticsearch: поиск)]
  A[Агент-тьютор] --> V[(Векторный индекс)]
  A --> G[(Neo4j: граф тем)]
  API --> A
```"""),
    code(SETUP.format(repo=REPO, pkgs='"pymongo", "mongomock", "redis", "fakeredis", "python-dotenv"', offline="1")),
    md("## Хранилище событий и модель чтения (листинг 9.2)\n\nEvent Sourcing на MongoDB и проекция CQRS в Redis на примере записи на корпоративный курс E00003."),
    code('''
from datetime import datetime, timezone
from pymongo.errors import DuplicateKeyError

db, r = nc.mongo_db("edu"), nc.redis_client()
db.events_store.create_index([("aggregate_id", 1), ("version", 1)], unique=True)

def append_event(agg_id, version, event_type, data):
    """Добавить событие; версия защищает от одновременной записи."""
    try:
        db.events_store.insert_one({"aggregate_id": agg_id, "version": version, "event_type": event_type,
                                    "data": data, "ts": datetime.now(timezone.utc)})
    except DuplicateKeyError:
        raise RuntimeError("конфликт версий: перечитайте события")

STATUS = {"EnrollmentRequested": "заявка", "PaymentReceived": "оплачено",
          "AccessGranted": "доступ открыт", "CourseCompleted": "завершено"}

def project(event):
    r.hset(f"enrollment:{event['aggregate_id']}",
           mapping={"status": STATUS[event["event_type"]], "version": event["version"]})

def rebuild(agg_id):
    for ev in db.events_store.find({"aggregate_id": agg_id}).sort("version", 1):
        project(ev)
    return r.hgetall(f"enrollment:{agg_id}")

append_event("E00003", 1, "EnrollmentRequested", {"course_id": "C04"})
append_event("E00003", 2, "PaymentReceived", {"amount_rub": 45000})
append_event("E00003", 3, "AccessGranted", {})
try:
    append_event("E00003", 3, "CourseCompleted", {})
except RuntimeError as e:
    print("Ошибка:", e)
print(rebuild("E00003"))           # {'status': 'доступ открыт', 'version': '3'}
'''),
    tasks([
        "Заполните таблицу ADR для своего варианта и приведите по одной альтернативной СУБД для каждой подсистемы.",
        "Опишите поток событий для CQRS: какие события пишутся в журнал и какие модели чтения из них строятся.",
        "Оцените риски полиглотной архитектуры (согласованность между СУБД, эксплуатация) и способы их снижения.",
        "Укажите, какие подсистемы при требованиях к размещению данных в России можно перевести на отечественные СУБД (гл. 1, табл. 9.2 учебника).",
    ]),
    questions([
        "Какие критерии выбора СУБД наиболее важны для вашей подсистемы и почему?",
        "Когда паттерн Event Sourcing оправдан, а когда избыточен?",
        "Как миграция по шаблону Strangler Fig снижает риски перехода с реляционной СУБД?",
    ]),
]

if __name__ == "__main__":
    PRACTICE.mkdir(exist_ok=True)
    for name, cells in NB.items():
        (PRACTICE / name).write_text(json.dumps(notebook(cells), ensure_ascii=False, indent=1), encoding="utf-8")
        print("written", name, len(cells), "cells")
