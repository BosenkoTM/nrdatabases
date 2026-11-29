"""Общие функции для практических работ 2-го издания.

- загрузка данных сквозного кейса из data/out;
- подключение к СУБД по переменным окружения (.env) без паролей в коде;
- офлайн-режим (mongomock, fakeredis) для запуска в Colab без сервера СУБД.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:  # python-dotenv необязателен
    pass

DATA = Path(__file__).resolve().parents[1] / "data" / "out"
OFFLINE = os.getenv("NRDB_OFFLINE", "0") == "1"


def load(name: str) -> list[dict]:
    """Читает файл data/out/<name>.jsonl: topics, courses, materials, students,
    enrollments, payments, events."""
    path = DATA / f"{name}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"{path} не найден: выполните python data/generate_dataset.py")
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def mongo_db(name: str = "edu"):
    if OFFLINE:
        import mongomock

        return mongomock.MongoClient()[name]
    from pymongo import MongoClient

    return MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))[name]


def redis_client():
    if OFFLINE:
        import fakeredis

        return fakeredis.FakeRedis(decode_responses=True)
    import redis

    return redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)


def cassandra_session(keyspace: str | None = None):
    from cassandra.cluster import Cluster

    hosts = os.getenv("CASSANDRA_HOSTS", "localhost").split(",")
    return Cluster(hosts).connect(keyspace)


def neo4j_driver():
    from neo4j import GraphDatabase

    return GraphDatabase.driver(
        os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "change_me_123")),
    )


def es_client():
    from elasticsearch import Elasticsearch

    return Elasticsearch(os.getenv("ES_URL", "http://localhost:9200"))


def embedder():
    """Многоязычная модель эмбеддингов E5 (локально, без внешних API).
    Для E5 к тексту добавляют префикс: 'query: ' для запроса, 'passage: ' для документа."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small"))
