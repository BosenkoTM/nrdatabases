# Справочник команд `mongosh`, `redis-cli`, `cqlsh`, ClickHouse SQL, Cypher и Query DSL

> Приложение С учебника. Комментарий к команде стоит строкой выше неё; в `mongosh` и Cypher комментарий начинается с `//`, в SQL и CQL — с `--`, в `bash` и `redis-cli` — с `#`.

## 1. MongoDB (`mongosh`)
```javascript
// Переключение базы данных
use practice_doc;
// Поиск с проекцией
db.enterprises.find({ quota: { $gte: 5 } }, { _id: 0, title: 1 });
// Атомарное изменение
db.enterprises.updateOne({ inn: "7701234567" }, { $inc: { quota: -1 } });
// Индекс по правилу ESR
db.reports.createIndex({ status: 1, submitted_at: -1, score: 1 });
// Проверка плана запроса
db.reports.find({ status: "approved" }).explain("executionStats");
db.reports.aggregate([{ $match: { status: "approved" } },
  { $group: { _id: "$enterprise_inn", cnt: { $sum: 1 } } }]);
// Состояние набора реплик и лаг
rs.status(); rs.printSecondaryReplicationInfo();
```

## 2. Redis / Valkey (`redis-cli`)
```bash
# Запись только при отсутствии ключа с TTL 300 с
SET cache:k1 "val" EX 300 NX
# Запись поля в хэш-таблицу
HSET session:u1 role "student"
# Остаток времени жизни ключа в секундах
TTL session:u1
# Безопасный неблокирующий перебор ключей
SCAN 0 MATCH session:* COUNT 100
# Диагностика RAM и снимков RDB/AOF
INFO memory; INFO persistence
# 10 последних медленных команд
SLOWLOG GET 10
# Асинхронный снимок памяти на диск
BGSAVE
# Настройка прав доступа ACL
ACL SETUSER u1 on >Pass ~session:* +@read +@write -@dangerous
```

## 3. Apache Cassandra (`cqlsh` и `nodetool`)
```sql
CREATE KEYSPACE ks WITH replication =
  {'class': 'NetworkTopologyStrategy', 'datacenter1': 3};
SELECT * FROM attendance_by_student
WHERE student_id = 101 AND year_month = '2027-03' LIMIT 20;
-- Установка уровня согласованности
CONSISTENCY LOCAL_QUORUM;
-- Включение трассировки координатора
TRACING ON;
```
```bash
# Состояние узлов кольца (ожидается UN)
nodetool status
# Статистика размеров партиций и Tombstones
nodetool tablestats ks.table
# Снятие моментального снимка (hardlinks)
nodetool snapshot -t snap1 ks
# Анти-энтропийное выравнивание реплик
nodetool repair
```

## 4. ClickHouse (`clickhouse-client`)
```sql
CREATE TABLE t (...) ENGINE = MergeTree()
PARTITION BY toYYYYMM(ts) ORDER BY (id, ts);
SELECT partition, count() AS parts,
       formatReadableSize(sum(data_compressed_bytes)) AS size
FROM system.parts WHERE active = 1 GROUP BY partition;
-- Снятие моментального снимка партиций
ALTER TABLE t FREEZE WITH NAME 'bkp1';
```

## 5. Neo4j (`Cypher`)
```cypher
CREATE CONSTRAINT student_id_uq IF NOT EXISTS
FOR (s:Student) REQUIRE s.id IS UNIQUE;
MERGE (s:Student {id: 101}) SET s.group = 'ИСП-31';
MATCH (s:Student {id: 101})-[r:HAS_SKILL]->(c:Competence)
WHERE r.level >= 4 RETURN c.title;
MATCH p = shortestPath(
  (s1:Student {id: 101})-[*..4]-(s2:Student {id: 102}))
RETURN p;
PROFILE MATCH (s:Student {id: 101}) RETURN s.name;
```

## 6. OpenSearch (`REST API / Query DSL`)
```json
GET /_cluster/health?pretty
GET /_cat/shards?v
POST /practice-reports-v1/_analyze
{ "analyzer": "ru_custom", "text": "резервное копирование" }
POST /practice-reports-v1/_search {
  "query": { "bool": {
    "filter": [{ "term": { "status": "approved" } }],
    "must": [{ "match": { "body_ru": "копирование" } }] } },
  "aggs": { "by_group": { "terms": { "field": "group_code" } } }
}
```

---

*Приложение С учебника «Нереляционные базы данных» (СПО).*
