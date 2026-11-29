"""Генератор синтетических данных сквозного кейса «Цифровая образовательная платформа».

Данные полностью вымышлены и не содержат персональных данных реальных людей.
Запуск: python generate_dataset.py [--seed 42] [--students 300]
Результат: каталог data/out с файлами JSON Lines и CSV.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"

FIRST_F = ["Анна", "Мария", "Елена", "Ольга", "Наталья", "Ксения", "Виктория", "Полина", "Дарья", "Алина"]
FIRST_M = ["Иван", "Дмитрий", "Алексей", "Сергей", "Павел", "Артём", "Никита", "Егор", "Максим", "Роман"]
LAST = ["Иванов", "Смирнов", "Кузнецов", "Попов", "Васильев", "Петров", "Соколов", "Михайлов", "Новиков",
        "Фёдоров", "Морозов", "Волков", "Алексеев", "Лебедев", "Семёнов", "Егоров", "Павлов", "Козлов"]
PROGRAMS = [
    ("38.04.05", "Бизнес-информатика"),
    ("44.04.01", "Педагогическое образование"),
    ("09.03.03", "Прикладная информатика"),
]
ORGS = ["АО «Северный ритейл»", "ООО «Логистика-Плюс»", "Банк «Вектор»", "ГБОУ Школа № 1501", "ООО «ИнфоТех»"]

# Темы курса и пререквизиты: граф компетенций для главы 5
TOPICS = [
    ("T01", "Модели данных и СУБД", []),
    ("T02", "Теорема CAP и модель PACELC", ["T01"]),
    ("T03", "Документо-ориентированные СУБД", ["T01"]),
    ("T04", "Хранилища «ключ-значение»", ["T01"]),
    ("T05", "Колоночные СУБД", ["T02"]),
    ("T06", "Графовые СУБД", ["T01"]),
    ("T07", "Полнотекстовый поиск", ["T03"]),
    ("T08", "Эмбеддинги и векторный поиск", ["T07"]),
    ("T09", "RAG и LLM-ассистенты", ["T08"]),
    ("T10", "СУБД в агентных системах ИИ", ["T09", "T06"]),
    ("T11", "Выбор и проектирование NoSQL-решений", ["T02", "T05", "T06"]),
]

COURSES = [
    ("C01", "Нереляционные базы данных", ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T11"], 0),
    ("C02", "LLM-ассистенты и RAG", ["T07", "T08", "T09", "T10"], 0),
    ("C03", "Базы данных для учителя информатики", ["T01", "T03", "T06", "T11"], 0),
    ("C04", "Аналитика данных для бизнеса (корпоративный курс)", ["T01", "T05", "T07", "T11"], 45000),
]

# Учебные материалы: короткие фрагменты для полнотекстового и векторного поиска (главы 6–8)
MATERIALS = {
    "T01": [
        "Модель данных задаёт способ описания структуры данных, допустимых операций и ограничений целостности.",
        "Реляционная модель представляет данные в виде отношений, а нереляционные модели используют документы, пары ключ-значение, графы или колонки.",
    ],
    "T02": [
        "Теорема CAP утверждает, что при разделении сети распределённая система выбирает между согласованностью и доступностью.",
        "Модель PACELC дополняет CAP: даже без разделения сети система выбирает между задержкой и согласованностью.",
    ],
    "T03": [
        "Документо-ориентированная СУБД хранит записи в виде документов JSON или BSON с вложенными полями и массивами.",
        "Встраивание связанных данных в документ ускоряет чтение, а ссылки между документами упрощают обновление.",
    ],
    "T04": [
        "Хранилище ключ-значение обеспечивает доступ к данным по ключу за постоянное время и часто работает в оперативной памяти.",
        "Кэширование по схеме Cache-Aside снижает нагрузку на основную базу данных при частых повторных чтениях.",
    ],
    "T05": [
        "Колоночная СУБД семейства Cassandra распределяет строки по узлам кластера по ключу партиционирования.",
        "Таблицы в Cassandra проектируют от запросов: каждый запрос должен читать данные из одной партиции.",
    ],
    "T06": [
        "Графовая СУБД хранит узлы и связи, поэтому обход связей не требует операций соединения таблиц.",
        "Алгоритм PageRank оценивает значимость узла графа по числу и значимости входящих связей.",
    ],
    "T07": [
        "Инвертированный индекс сопоставляет каждому слову список документов, в которых оно встречается.",
        "Морфологический анализ позволяет находить документ по разным формам одного слова.",
    ],
    "T08": [
        "Эмбеддинг — числовой вектор, который отражает смысл текста; близкие по смыслу тексты получают близкие векторы.",
        "Индекс HNSW строит многоуровневый граф соседей и позволяет приближённо находить ближайшие векторы.",
    ],
    "T09": [
        "Генерация с дополненной выборкой (RAG) передаёт языковой модели найденные фрагменты документов вместе с вопросом.",
        "Качество ответа RAG-ассистента зависит от разбиения документов на фрагменты и от точности поиска.",
    ],
    "T10": [
        "ИИ-агент планирует действия, вызывает инструменты и сохраняет результаты в памяти между шагами.",
        "Протокол Model Context Protocol описывает, как агент получает доступ к инструментам и данным, в том числе к СУБД.",
    ],
    "T11": [
        "Выбор СУБД начинают с анализа запросов, требований к согласованности и ожидаемого объёма данных.",
        "Полиглотная архитектура использует несколько СУБД, каждая из которых подходит для своего типа данных.",
    ],
}

EVENT_TYPES = ["view_material", "start_quiz", "submit_quiz", "ask_assistant", "submit_assignment"]
QUESTIONS = [
    "Чем документная модель отличается от реляционной?",
    "Как работает теорема CAP?",
    "Что такое ключ партиционирования?",
    "Зачем нужен индекс HNSW?",
    "Как устроен RAG-ассистент?",
    "Когда выбирать графовую СУБД?",
    "Что такое эмбеддинг текста?",
    "Как агент обращается к базе данных?",
]


def write_jsonl(name: str, rows: list[dict]) -> None:
    with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def write_csv(name: str, rows: list[dict]) -> None:
    with open(OUT / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(rows)


def main(seed: int, n_students: int) -> None:
    rnd = random.Random(seed)
    OUT.mkdir(exist_ok=True)
    start = datetime(2027, 2, 9, 9, 0)

    topics = [{"topic_id": t, "title": n, "prerequisites": p} for t, n, p in TOPICS]
    courses = [{"course_id": c, "title": n, "topics": t, "price_rub": price, "format": "корпоративный" if price else "вузовский"}
               for c, n, t, price in COURSES]
    materials, k = [], 0
    for t, texts in MATERIALS.items():
        for txt in texts:
            k += 1
            materials.append({"material_id": f"M{k:03d}", "topic_id": t, "text": txt})

    students = []
    for i in range(1, n_students + 1):
        code, name = rnd.choice(PROGRAMS)
        female = rnd.random() < 0.55
        first = rnd.choice(FIRST_F if female else FIRST_M)
        last = rnd.choice(LAST) + ("а" if female else "")
        students.append({
            "student_id": f"S{i:04d}",
            "name": f"{first} {last}",
            "program_code": code,
            "program": name,
            "group": f"{code[:2]}-{rnd.randint(1, 4)}",
            "organization": rnd.choice(ORGS) if rnd.random() < 0.2 else None,
        })

    enrollments, payments = [], []
    for s in students:
        for c in rnd.sample(courses, k=rnd.randint(1, 2)):
            eid = f"E{len(enrollments) + 1:05d}"
            ts = start + timedelta(days=rnd.randint(0, 20), minutes=rnd.randint(0, 600))
            enrollments.append({"enrollment_id": eid, "student_id": s["student_id"], "course_id": c["course_id"],
                                "enrolled_at": ts.isoformat(), "status": rnd.choice(["active", "active", "completed", "dropped"])})
            if c["price_rub"]:
                payments.append({"payment_id": f"P{len(payments) + 1:05d}", "enrollment_id": eid,
                                 "amount_rub": c["price_rub"], "payer": s["organization"] or "физическое лицо",
                                 "status": rnd.choice(["paid", "paid", "paid", "pending", "refunded"]),
                                 "created_at": ts.isoformat()})

    events = []
    for e in enrollments:
        course = next(c for c in courses if c["course_id"] == e["course_id"])
        t0 = datetime.fromisoformat(e["enrolled_at"])
        for _ in range(rnd.randint(5, 25)):
            t0 += timedelta(minutes=rnd.randint(5, 2880))
            et = rnd.choice(EVENT_TYPES)
            ev = {"student_id": e["student_id"], "course_id": e["course_id"], "topic_id": rnd.choice(course["topics"]),
                  "event_type": et, "ts": t0.isoformat()}
            if et == "submit_quiz":
                ev["score"] = rnd.randint(40, 100)
            if et == "ask_assistant":
                ev["question"] = rnd.choice(QUESTIONS)
            events.append(ev)
    events.sort(key=lambda x: x["ts"])

    write_jsonl("topics", topics)
    write_jsonl("courses", courses)
    write_jsonl("materials", materials)
    write_jsonl("students", students)
    write_jsonl("enrollments", enrollments)
    write_jsonl("payments", payments)
    write_jsonl("events", events)
    write_csv("events", events)
    write_csv("students", students)
    print(f"students={len(students)} enrollments={len(enrollments)} payments={len(payments)} "
          f"events={len(events)} materials={len(materials)} topics={len(topics)} -> {OUT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--students", type=int, default=300)
    a = ap.parse_args()
    main(a.seed, a.students)
