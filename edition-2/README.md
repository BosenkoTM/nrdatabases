# 2-е издание (рукопись подготовлена, выход — 2027)

Программные материалы ко 2-му изданию учебника «Нереляционные базы данных» (Т. М. Босенко, издательство «Лань»).

## Технологии

**Среда и язык**

[![Python](https://img.shields.io/badge/Python_3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/) [![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](https://jupyter.org/) [![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/) [![Google Colab](https://img.shields.io/badge/Colab-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white)](https://colab.research.google.com/)

**СУБД практических работ**

[![MongoDB](https://img.shields.io/badge/MongoDB_8-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/docs/) [![Redis](https://img.shields.io/badge/Redis_8-FF4438?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/docs/) [![Apache Cassandra](https://img.shields.io/badge/Cassandra_5-1287B1?style=for-the-badge&logo=apachecassandra&logoColor=white)](https://cassandra.apache.org/doc/) [![Neo4j](https://img.shields.io/badge/Neo4j_5-4581C3?style=for-the-badge&logo=neo4j&logoColor=white)](https://neo4j.com/docs/) [![Elasticsearch](https://img.shields.io/badge/Elasticsearch_8-005571?style=for-the-badge&logo=elasticsearch&logoColor=white)](https://www.elastic.co/docs) [![Chroma](https://img.shields.io/badge/Chroma-5A3FC0?style=for-the-badge)](https://docs.trychroma.com/) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL_+_pgvector-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://github.com/pgvector/pgvector)

**ИИ: эмбеддинги, LLM, агенты**

[![E5 embeddings](https://img.shields.io/badge/E5_multilingual-008F86?style=for-the-badge)](https://huggingface.co/intfloat/multilingual-e5-small) [![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-FF6F00?style=for-the-badge)](https://www.sbert.net/) [![Ollama](https://img.shields.io/badge/Ollama-33465E?style=for-the-badge)](https://ollama.com/) [![MCP](https://img.shields.io/badge/MCP-6750A4?style=for-the-badge)](https://modelcontextprotocol.io/)

**Отечественные системы (обзор в главах, без практических работ)**

[![YDB](https://img.shields.io/badge/YDB-обзор-5E6E84?style=for-the-badge)](https://ydb.tech/) [![Tarantool](https://img.shields.io/badge/Tarantool-обзор-5E6E84?style=for-the-badge)](https://www.tarantool.io/) [![ClickHouse](https://img.shields.io/badge/ClickHouse-обзор-5E6E84?style=for-the-badge)](https://clickhouse.com/docs/ru) [![GigaChat Embeddings](https://img.shields.io/badge/GigaChat_Embeddings-обзор-5E6E84?style=for-the-badge)](https://developers.sber.ru/docs/ru/gigachat/models/embeddings)

## Что изменилось по сравнению с 1-м изданием

- **Сквозной кейс.** Все работы выполняются на одной системе — цифровой образовательной платформе с ИИ-ассистентом; для каждой работы есть варианты в других предметных областях ([описание кейса](case/README.md)).
- **Локальный стенд вместо облаков.** Все СУБД запускаются одной командой `docker compose`; учётные данные задаются в `.env`, а не в коде.
- **Единая структура тетрадей:** цель, сценарий и варианты, подготовка среды, разобранные примеры, задания, самопроверка, контрольные вопросы.
- **Новые темы:** векторный поиск в разных СУБД и оценка качества поиска (гл. 7), СУБД в агентных системах ИИ (гл. 8).
- **Рисунки** строятся из исходного кода в единой палитре ([требования](figures/README.md)).

## Состав 2-го издания

Рукопись глав 1–9 подготовлена в ноябре 2026 г. Текст учебника в репозиторий не входит (права принадлежат издательству); здесь размещены код, данные, стенд и рисунки.

| Глава | Название | Рисунки | Практическая работа | Решение |
|---|---|---|---|---|
| 1 | Введение в NoSQL | [10](figures/README.md#глава-1-введение-в-nosql) | — | приложение А |
| 2 | Документо-ориентированные СУБД (MongoDB) | [4](figures/README.md#глава-2-документо-ориентированные-субд-mongodb) | 1 | приложение Б |
| 3 | Хранилища «ключ-значение» (Redis) | [4](figures/README.md#глава-3-хранилища-ключ-значение-redis) | 2 | приложение В |
| 4 | Колоночные базы данных (Cassandra, ClickHouse) | [3](figures/README.md#глава-4-колоночные-базы-данных-cassandra-clickhouse) | 3 | приложение Г |
| 5 | Графовые базы данных (Neo4j) | [4](figures/README.md#глава-5-графовые-базы-данных-neo4j) | 4 | приложение Д |
| 6 | Поисковые системы (Elasticsearch) | [4](figures/README.md#глава-6-поисковые-системы-elasticsearch) | 5 | приложение Е |
| 7 | Векторные базы данных | [5](figures/README.md#глава-7-векторные-базы-данных) | 6 | приложение Ж |
| 8 | СУБД в агентных системах ИИ (новая) | [6](figures/README.md#глава-8-субд-в-агентных-системах-ии) | 7 | приложение И |
| 9 | Выбор и проектирование NoSQL-решений | [8](figures/README.md#глава-9-выбор-и-проектирование-nosql-решений) | 8 | приложение К |

Результаты, приведённые в листингах глав 7–9 (выдача поиска, Recall@k и MRR, работа агента, хранилище событий), воспроизводятся тетрадями 6–8: см. раздел «Проверка».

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

Работы 1, 2, 7 и 8 можно выполнить без сервера СУБД (в Google Colab): установите `NRDB_OFFLINE=1`. Работа 6 использует встраиваемую Chroma и локальную модель эмбеддингов и тоже не требует стенда (кроме задания с pgvector).

## Практические работы

| № | Глава учебника | Тетрадь | СУБД | Профиль стенда |
|---|---|---|---|---|
| 1 | 2. Документо-ориентированные СУБД | [Каталог курсов и записи](practice/ch02_mongodb_course_catalog.ipynb) | MongoDB | `ch02` или офлайн |
| 2 | 3. Хранилища «ключ-значение» | [Сессии, рейтинг, лимиты](practice/ch03_redis_realtime.ipynb) | Redis | `ch03` или офлайн |
| 3 | 4. Колоночные СУБД | [Журнал учебных событий](practice/ch04_cassandra_learning_events.ipynb) | Cassandra | `ch04` |
| 4 | 5. Графовые СУБД | [Граф тем и траектория](practice/ch05_neo4j_learning_paths.ipynb) | Neo4j | `ch05` |
| 5 | 6. Поисковые системы | [Поиск по материалам](practice/ch06_elasticsearch_course_search.ipynb) | Elasticsearch | `ch06` |
| 6 | 7. Векторные базы данных | [Семантический поиск](practice/ch07_vector_search_rag.ipynb) | Chroma, pgvector | `ch07` |
| 7 | 8. СУБД в агентных системах ИИ | [Агент-тьютор](practice/ch08_agents_memory_tools.ipynb) | Redis, MongoDB, Neo4j | `ch08` или офлайн |
| 8 | 9. Выбор и проектирование NoSQL-решений | [Архитектура платформы](practice/ch09_architecture_design.ipynb) | MongoDB, Redis (Event Sourcing, CQRS) | офлайн |

## Структура каталога

```
edition-2/
├── case/                 описание сквозного кейса и вариантов
├── data/                 генератор синтетических данных и готовые данные (out/)
├── docs/versions.md      версии ПО стенда
├── figures/              рисунки: chNN/ (SVG, PDF, PNG 600 dpi) и генераторы (src/)
├── practice/             тетради практических работ и общий модуль nrdb_common.py
├── tools/                сборка тетрадей и проверка в офлайн-режиме
├── docker-compose.yml    учебный стенд
├── .env.example          шаблон настроек (копируется в .env)
└── requirements.txt
```

## Проверка

Тетради собираются из `tools/build_notebooks.py`: правьте описание там и пересобирайте командой `python tools/build_notebooks.py`.

```bash
python tools/check_offline.py                            # работы 1, 2, 7, 8 + синтаксис всех тетрадей
NRDB_CHECK_EMBEDDINGS=1 python tools/check_offline.py    # дополнительно работа 6 (скачивает модель ~470 МБ)
```

Работы 3–5 и задания с pgvector проверяются на стенде Docker Compose. Изменения относительно предыдущих версий — в [CHANGELOG.md](CHANGELOG.md).
