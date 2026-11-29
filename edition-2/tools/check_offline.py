"""Проверка тетрадей, работающих в офлайн-режиме (mongomock, fakeredis), с эталонными решениями.

Запуск из каталога edition-2: python tools/check_offline.py
Эталонные решения хранятся только здесь и подставляются вместо ячеек с TODO.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["NRDB_OFFLINE"] = "1"

SOLUTIONS = {
    "ch02_mongodb_course_catalog.ipynb": '''
from pymongo.errors import DuplicateKeyError
def enroll(student_id, course_id):
    try:
        db.enrollments.insert_one({"student_id": student_id, "course_id": course_id, "status": "active"})
        return True
    except DuplicateKeyError:
        return False
def active_by_course():
    pipe = [{"$match": {"status": "active"}},
            {"$group": {"_id": "$course_id", "n": {"$sum": 1}}},
            {"$lookup": {"from": "courses", "localField": "_id", "foreignField": "_id", "as": "c"}},
            {"$unwind": "$c"}]
    return {r["c"]["title"]: r["n"] for r in db.enrollments.aggregate(pipe)}
''',
    "ch03_redis_realtime.ipynb": '''
import re
def cached_answer(question, compute):
    key = "answer:" + re.sub(r"\\s+", " ", question.lower().strip(" ?")).strip()
    hit = r.get(key)
    if hit is not None:
        return hit
    value = compute(question)
    r.set(key, value, ex=600)
    return value
''',
    "ch08_agents_memory_tools.ipynb": None,
    "ch09_architecture_design.ipynb": None,
}
# Работа 6 (гл. 7) скачивает модель эмбеддингов (~470 МБ): запускается при NRDB_CHECK_EMBEDDINGS=1
if os.getenv("NRDB_CHECK_EMBEDDINGS") == "1":
    SOLUTIONS["ch07_vector_search_rag.ipynb"] = None


def run(name: str, solution: str | None) -> None:
    nb = json.loads((ROOT / "practice" / name).read_text(encoding="utf-8"))
    os.chdir(ROOT / "practice")
    sys.path.insert(0, str(ROOT / "practice"))
    ns: dict = {"__name__": "__main__"}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if "raise NotImplementedError" in src:
            if solution is None:
                continue
            src = solution
        exec(compile(src, name, "exec"), ns)
    print(f"OK  {name}")


if __name__ == "__main__":
    for nb_name, sol in SOLUTIONS.items():
        run(nb_name, sol)
    # синтаксическая проверка остальных тетрадей (им нужен сервер СУБД)
    for p in sorted((ROOT / "practice").glob("*.ipynb")):
        for cell in json.loads(p.read_text(encoding="utf-8"))["cells"]:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), p.name, "exec")
    print("Синтаксис всех тетрадей корректен")
