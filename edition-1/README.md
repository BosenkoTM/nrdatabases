# 1-е издание (2026) — архив

> **Статус:** архив, материалы не обновляются. Актуальные материалы — в каталоге [`edition-2`](../edition-2/README.md).

Программные материалы к изданию:

> Босенко, Т. М. Нереляционные базы данных : учебник / Т. М. Босенко. — Санкт-Петербург : Лань, 2026. — 244 с. — ISBN 978-5-507-56310-4.

Страница книги: [lanbook.ru](https://lanbook.ru/catalog/informatika/nerelyatsionnye-bazy-dannykh/)

## Практические работы 1-го издания

| Глава | Тетрадь | Приложение | Стек 1-го издания |
|---|---|---|---|
| 2. MongoDB | [glava_02.ipynb](practice/glava_02.ipynb) | Б. Класс `OnlineStore` | PyMongo, MongoDB Atlas |
| 3. Redis | [glava_03_Redis.ipynb](practice/glava_03_Redis.ipynb) | В. Система реального времени | redis-py, fakeredis |
| 4. Cassandra | [glava_04_Cassandra.ipynb](practice/glava_04_Cassandra.ipynb) | Г. Подсистема метрик IoT | DataStax Astra DB, astrapy |
| 5. Neo4j | [glava_05_Neo4j.ipynb](practice/glava_05_Neo4j.ipynb) | Д. Рекомендательная система | Neo4j Sandbox, GDS |
| 6. Elasticsearch | [glava_06_Elasticsearch.ipynb](practice/glava_06_Elasticsearch.ipynb) | Е. Поисковый сервис | Elastic Cloud |
| 7. Векторные БД | [glava_07.ipynb](practice/glava_07.ipynb) | Ж. Семантический поиск | ChromaDB |
| 8. Проектирование | [glava_08.ipynb](practice/glava_08.ipynb) | И. Банковская система (CQRS) | Нотация C4, Mermaid |

## Примечания

- Учётные данные облачных сервисов, ранее присутствовавшие в тетрадях, заменены заглушками. Подставляйте собственные значения через переменные окружения и не публикуйте их в репозитории.
- Тетради 1-го издания рассчитаны на облачные сервисы (MongoDB Atlas, Astra DB, Elastic Cloud, Neo4j Sandbox), доступ к которым может меняться. Во 2-м издании все работы выполняются на локальном стенде Docker Compose.
