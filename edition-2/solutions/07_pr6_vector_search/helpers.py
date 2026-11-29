"""Вспомогательные функции эталонных решений (2-е издание учебника «Нереляционные базы данных»).

- загрузка исходного набора данных из подкаталога data/;
- подключение к СУБД по переменным окружения (значения по умолчанию — локальный стенд);
- единое оформление графиков.
Пароли в коде не хранятся: задайте их в переменных окружения или в файле .env.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
OFFLINE = os.getenv("NRDB_OFFLINE", "0") == "1"


def load(name: str) -> list[dict]:
    with open(DATA / f"{name}.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def frame(name: str):
    import pandas as pd
    return pd.DataFrame(load(name))


def mongo_client(uri: str | None = None):
    if OFFLINE:
        import mongomock
        return mongomock.MongoClient()
    from pymongo import MongoClient
    return MongoClient(uri or os.getenv("MONGO_URI", "mongodb://localhost:27017"), serverSelectionTimeoutMS=5000)


def redis_client():
    if OFFLINE:
        import fakeredis
        return fakeredis.FakeRedis(decode_responses=True)
    import redis
    return redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)


def pg_conn():
    import psycopg2
    return psycopg2.connect(os.getenv("PG_DSN", "host=localhost port=5432 user=postgres dbname=postgres"))


def cassandra_session(keyspace: str | None = None):
    from cassandra.cluster import Cluster
    hosts = os.getenv("CASSANDRA_HOSTS", "127.0.0.1").split(",")
    return Cluster(hosts, protocol_version=5).connect(keyspace)


def neo4j_driver():
    from neo4j import GraphDatabase
    return GraphDatabase.driver(os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                                auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "change_me_123")))


def es_client():
    from elasticsearch import Elasticsearch
    return Elasticsearch(os.getenv("ES_URL", "http://localhost:9200"), request_timeout=30)


def embedder(name: str | None = None):
    import warnings
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
    warnings.filterwarnings("ignore", module="tqdm")
    try:
        from huggingface_hub.utils import logging as hlog
        hlog.set_verbosity_error()
    except ImportError:
        pass
    try:
        from transformers.utils import logging as tlog
        tlog.disable_progress_bar(); tlog.set_verbosity_error()
    except ImportError:
        pass
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(name or os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small"))


def plot_style():
    import matplotlib
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"figure.dpi": 110, "font.size": 10, "axes.spines.top": False,
                                "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3})
    return plt


PALETTE = ["#2F5FA8", "#E07B39", "#3A9D5D", "#B23A48", "#7B5EA7", "#C9A227", "#4C9BB5"]
