# 2-е издание (Лань, 2027)

Программные материалы ко 2-му изданию учебника «Нереляционные базы данных» (Т. М. Босенко, издательство «Лань»). Текст учебника в репозиторий не входит; здесь размещены практические работы, данные, учебный стенд и эталонные решения.

## Технологии

**Среда и язык**

[![Python](https://img.shields.io/badge/Python_3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/) [![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](https://jupyter.org/) [![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/) [![Google Colab](https://img.shields.io/badge/Colab-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white)](https://colab.research.google.com/)

**СУБД практических работ**

[![MongoDB](https://img.shields.io/badge/MongoDB_8-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/docs/) [![Redis](https://img.shields.io/badge/Redis_8-FF4438?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/docs/) [![Apache Cassandra](https://img.shields.io/badge/Cassandra_5-1287B1?style=for-the-badge&logo=apachecassandra&logoColor=white)](https://cassandra.apache.org/doc/) [![Neo4j](https://img.shields.io/badge/Neo4j_5-4581C3?style=for-the-badge&logo=neo4j&logoColor=white)](https://neo4j.com/docs/) [![Elasticsearch](https://img.shields.io/badge/Elasticsearch_8-005571?style=for-the-badge&logo=elasticsearch&logoColor=white)](https://www.elastic.co/docs) [![Chroma](https://img.shields.io/badge/Chroma-5A3FC0?style=for-the-badge)](https://docs.trychroma.com/) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL_+_pgvector-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://github.com/pgvector/pgvector)

**ИИ: эмбеддинги, LLM, агенты**

[![E5 embeddings](https://img.shields.io/badge/E5_multilingual-008F86?style=for-the-badge)](https://huggingface.co/intfloat/multilingual-e5-small) [![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-FF6F00?style=for-the-badge)](https://www.sbert.net/) [![Ollama](https://img.shields.io/badge/Ollama-33465E?style=for-the-badge)](https://ollama.com/) [![MCP](https://img.shields.io/badge/MCP-6750A4?style=for-the-badge)](https://modelcontextprotocol.io/)

**Отечественные системы (обзор в главах, без практических работ)**

[![YDB](https://img.shields.io/badge/YDB-обзор-5E6E84?style=for-the-badge)](https://ydb.tech/) [![Tarantool](https://img.shields.io/badge/Tarantool-обзор-5E6E84?style=for-the-badge)](https://www.tarantool.io/) [![ClickHouse](https://img.shields.io/badge/ClickHouse-обзор-5E6E84?style=for-the-badge)](https://clickhouse.com/docs/ru) [![GigaChat Embeddings](https://img.shields.io/badge/GigaChat_Embeddings-обзор-5E6E84?style=for-the-badge)](https://developers.sber.ru/docs/ru/gigachat/models/embeddings)

## Главы и практические работы

| Глава | Название | Практическая работа | Решение |
|---|---|---|---|
| 1 | Введение в NoSQL | п. 1.4 (без тетради) | приложение А |
| 2 | Документо-ориентированные СУБД | 1 | приложение Б |
| 3 | Базы данных «ключ-значение» (Redis) | 2 | приложение В |
| 4 | Колоночные базы данных | 3 | приложение Г |
| 5 | Графовые базы данных (Neo4j) | 4 | приложение Д |
| 6 | Поисковые системы (Elasticsearch) | 5 | приложение Е |
| 7 | Векторные базы данных | 6 | приложение Ж |
| 8 | СУБД в агентных системах ИИ | 7 | приложение И |
| 9 | Выбор и проектирование NoSQL-решений | 8 | приложение К |

Все работы выполняются на одном сквозном кейсе — цифровой образовательной платформе ([описание кейса и данных](case/README.md)). Результаты, приведённые в листингах глав 7–9, воспроизводятся тетрадями работ 6–8.

## Быстрый старт

```bash
git clone https://github.com/BosenkoTM/nrdatabases.git
cd nrdatabases/edition-2
cp .env.example .env
pip install -r requirements.txt
python data/generate_dataset.py          # синтетические данные кейса
docker compose --profile ch02 up -d      # СУБД нужной главы: ch02 … ch09 или all
jupyter lab practice/
```

Работы 1, 2, 7 и 8 можно выполнить без сервера СУБД (например, в Google Colab): установите `NRDB_OFFLINE=1`. Работа 6 использует встраиваемую Chroma и локальную модель эмбеддингов и тоже не требует стенда (кроме задания с pgvector).

## Практические работы

| № | Глава учебника | Тетрадь | СУБД | Профиль стенда |
|---|---|---|---|---|
| 1 | 2. Документо-ориентированные СУБД | [Каталог курсов и записи обучающихся](practice/ch02_mongodb_course_catalog.ipynb) | MongoDB | `ch02` или офлайн |
| 2 | 3. Базы данных «ключ-значение» (Redis) | [Сессии, рейтинг и ограничение запросов](practice/ch03_redis_realtime.ipynb) | Redis | `ch03` или офлайн |
| 3 | 4. Колоночные базы данных | [Журнал учебных событий](practice/ch04_cassandra_learning_events.ipynb) | Cassandra | `ch04` |
| 4 | 5. Графовые базы данных (Neo4j) | [Граф тем и рекомендация учебной траектории](practice/ch05_neo4j_learning_paths.ipynb) | Neo4j | `ch05` |
| 5 | 6. Поисковые системы (Elasticsearch) | [Поиск по учебным материалам](practice/ch06_elasticsearch_course_search.ipynb) | Elasticsearch | `ch06` |
| 6 | 7. Векторные базы данных | [Семантический поиск по учебным материалам](practice/ch07_vector_search_rag.ipynb) | Chroma, pgvector | `ch07` |
| 7 | 8. СУБД в агентных системах ИИ | [Агент-ассистент обучения](practice/ch08_agents_memory_tools.ipynb) | Redis, MongoDB, Neo4j | `ch08` или офлайн |
| 8 | 9. Выбор и проектирование NoSQL-решений | [Проектирование архитектуры хранения данных](practice/ch09_architecture_design.ipynb) | MongoDB, Redis | офлайн |

Эталонные решения всех работ — в каталоге [`solutions`](solutions/README.md).

## Структура каталога

```
edition-2/
├── case/                 описание сквозного кейса и вариантов
├── data/                 генератор синтетических данных и готовые данные (out/)
├── docs/versions.md      версии ПО стенда
├── practice/             тетради практических работ и общий модуль nrdb_common.py
├── solutions/            эталонные решения (приложения А–К)
├── tools/                сборка тетрадей и проверка в офлайн-режиме
├── docker-compose.yml    учебный стенд
├── .env.example          шаблон настроек (копируется в .env)
└── requirements.txt
```

## Проверка

Тетради собираются скриптом `tools/build_notebooks.py`: описание работ правится в нём, после чего тетради пересобираются командой `python tools/build_notebooks.py`.

```bash
python tools/check_offline.py                            # работы 1, 2, 7, 8 и синтаксис всех тетрадей
NRDB_CHECK_EMBEDDINGS=1 python tools/check_offline.py    # дополнительно работа 6 (скачивает модель ~470 МБ)
```

Работы 3–5 и задания с pgvector проверяются на стенде Docker Compose.
