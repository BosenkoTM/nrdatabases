#!/usr/bin/env bash
# Демонстрационная (тестовая) база данных сквозного примера «Колледж: производственная практика».
# Одинакова у всех обучающихся: преподаватель показывает на ней приёмы работы, обучающиеся выполняют
# пробные запросы, не затрагивая базы своего варианта (practice_db, practice_doc, practice_log, practice_olap).
#
# Использование: ./load_demo.sh [all|pg|mongo|redis|cassandra|clickhouse|neo4j|opensearch|status]
#   all        — создать (пересоздать) демонстрационные базы во всех СУБД стенда
#   <СУБД>     — пересоздать демонстрационную базу одной СУБД (например, после экспериментов)
#   status     — вывести объёмы данных демонстрационных баз
set -euo pipefail
cd "$(dirname "$0")"
D=demo/data
PG="docker exec -i edu-postgres psql -U dba_admin"
MONGO_URI="mongodb://dba_admin:ChangeMe_Mongo2027!@127.0.0.1:27017/demo_doc?authSource=admin&directConnection=true"
CH="docker exec -i edu-clickhouse clickhouse-client --user dba_admin --password ChangeMe_Ch2027!"
OS="https://127.0.0.1:9200"; OSA='admin:ChangeMe_Os2027!'
NEO_DEMO="docker exec -i edu-neo4j-demo cypher-shell -u neo4j -p ChangeMe_Neo2027!"

prepare() {   # демонстрационный набор формируется детерминированно генератором (одинаков у всех)
  if [ ! -f "$D/pg_relational.sql" ]; then
    python3 ../tools/variant_gen.py --demo "$D"
    python3 ../tools/demo_seed.py "$D"
  fi
}

wait_for() {   # ожидание готовности службы после запуска стенда (до 3 минут)
  local name="$1"; shift
  for i in $(seq 1 60); do "$@" >/dev/null 2>&1 && return 0; sleep 3; done
  echo "Служба $name не готова: проверьте docker compose ps"; exit 1
}

load_pg() {
  echo "== PostgreSQL: база demo_db"
  wait_for PostgreSQL docker exec edu-postgres pg_isready -U dba_admin
  $PG -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = 'demo_db'" | grep -q 1 \
    || $PG -d postgres -c "CREATE DATABASE demo_db"
  docker exec edu-postgres mkdir -p /tmp/demo
  for f in students.csv attendance.csv pg_relational.sql; do docker cp "$D/$f" edu-postgres:/tmp/demo/ >/dev/null; done
  docker cp demo/pg_schema.sql edu-postgres:/tmp/demo/ >/dev/null
  $PG -d demo_db -q -f /tmp/demo/pg_schema.sql
}

load_mongo() {
  echo "== MongoDB: база demo_doc"
  wait_for MongoDB docker exec edu-mongodb mongosh --quiet "$MONGO_URI" --eval 'if (!db.hello().isWritablePrimary) quit(1)'
  docker exec edu-mongodb mongosh --quiet "$MONGO_URI" --eval '
    db.dropDatabase();
    db.createCollection("reports", { validator: { $jsonSchema: {
      bsonType: "object", required: ["student_id", "enterprise_inn", "status", "submitted_at"],
      properties: {
        student_id: { bsonType: ["int", "long", "double"], minimum: 1 },
        enterprise_inn: { bsonType: "string", pattern: "^[0-9]{10}$" },
        status: { enum: ["draft", "submitted", "approved", "rejected"] },
        score: { bsonType: ["int", "double"], minimum: 0, maximum: 100 },
        submitted_at: { bsonType: "date" } } } },
      validationLevel: "strict", validationAction: "error" });' >/dev/null
  docker exec edu-mongodb mkdir -p /tmp/demo
  docker cp "$D/enterprises.json" edu-mongodb:/tmp/demo/ >/dev/null
  docker cp "$D/reports.json" edu-mongodb:/tmp/demo/ >/dev/null
  docker exec edu-mongodb mongoimport --quiet --uri "$MONGO_URI" --collection enterprises --jsonArray --file /tmp/demo/enterprises.json
  docker exec edu-mongodb mongoimport --quiet --uri "$MONGO_URI" --collection reports --jsonArray --file /tmp/demo/reports.json
  docker exec edu-mongodb mongosh --quiet "$MONGO_URI" --eval '
    db.enterprises.createIndex({ inn: 1 }, { unique: true });
    db.reports.createIndex({ status: 1, submitted_at: -1, score: 1 }, { name: "idx_reports_esr" });
    db.reports.createIndex({ enterprise_inn: 1 });' >/dev/null
}

load_redis() {
  echo "== Redis: логическая база 1"
  wait_for Redis docker exec edu-redis redis-cli PING
  docker exec edu-redis redis-cli -n 1 FLUSHDB >/dev/null
  # срок жизни кэша в демонстрационной базе — 7 суток, чтобы ключи сохранялись между занятиями
  sed -E 's/ EX [0-9]+$/ EX 604800/' "$D/redis_seed.txt" | docker exec -i edu-redis redis-cli -n 1 >/dev/null
}

load_cassandra() {
  echo "== Cassandra: пространство ключей demo_log"
  # узел в статусе UN ещё может не принимать подключения CQL: ожидание до 5 минут
  for i in $(seq 1 100); do docker exec edu-cassandra cqlsh -e "DESCRIBE KEYSPACES" >/dev/null 2>&1 && break; sleep 3; done
  docker exec -i edu-cassandra cqlsh 127.0.0.1 9042 << 'EOF'
CREATE KEYSPACE IF NOT EXISTS demo_log
WITH replication = {'class': 'NetworkTopologyStrategy', 'datacenter1': 1};
CREATE TABLE IF NOT EXISTS demo_log.attendance_by_student (
    student_id BIGINT, year_month TEXT, event_ts TIMESTAMP, enterprise_id TEXT, check_type TEXT, status TEXT,
    PRIMARY KEY ((student_id, year_month), event_ts)
) WITH CLUSTERING ORDER BY (event_ts DESC);
TRUNCATE demo_log.attendance_by_student;
EOF
  docker cp "$D/attendance.csv" edu-cassandra:/tmp/demo_attendance.csv >/dev/null
  docker exec edu-cassandra cqlsh -e "COPY demo_log.attendance_by_student (student_id, year_month, event_ts, enterprise_id, check_type, status) FROM '/tmp/demo_attendance.csv' WITH HEADER = true" | tail -n 1
}

load_clickhouse() {
  echo "== ClickHouse: база demo_olap"
  wait_for ClickHouse $CH --query "SELECT 1"
  $CH --multiquery << 'EOF'
CREATE DATABASE IF NOT EXISTS demo_olap;
DROP TABLE IF EXISTS demo_olap.attendance_events;
CREATE TABLE demo_olap.attendance_events (
    event_ts      DateTime,
    enterprise_id LowCardinality(String),
    student_id    UInt64,
    group_code    LowCardinality(String),
    status        Enum8('present' = 1, 'absent' = 2, 'remote' = 3)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_ts)
ORDER BY (enterprise_id, student_id, event_ts);
EOF
  $CH --query "INSERT INTO demo_olap.attendance_events FORMAT CSVWithNames" < "$D/ch_attendance.csv"
}

load_neo4j() {
  echo "== Neo4j: отдельный экземпляр edu-neo4j-demo (порты 7475 и 7688)"
  docker compose -f docker-compose.yml -f demo/docker-compose.demo.yml up -d neo4j-demo >/dev/null 2>&1
  until $NEO_DEMO "RETURN 1;" >/dev/null 2>&1; do sleep 3; done
  $NEO_DEMO "MATCH (n) DETACH DELETE n;" >/dev/null
  $NEO_DEMO << 'EOF' >/dev/null
CREATE CONSTRAINT student_id_uq IF NOT EXISTS FOR (s:Student) REQUIRE s.id IS UNIQUE;
CREATE CONSTRAINT competence_code_uq IF NOT EXISTS FOR (c:Competence) REQUIRE c.code IS UNIQUE;
CREATE CONSTRAINT enterprise_inn_uq IF NOT EXISTS FOR (e:Enterprise) REQUIRE e.inn IS UNIQUE;
EOF
  docker cp "$D/graph.cypher" edu-neo4j-demo:/tmp/graph.cypher >/dev/null
  docker exec edu-neo4j-demo cypher-shell -u neo4j -p ChangeMe_Neo2027! -f /tmp/graph.cypher >/dev/null
}

load_opensearch() {
  echo "== OpenSearch: индексы demo-reports и demo-audit-logs"
  wait_for OpenSearch curl -skf -u "$OSA" "$OS/_cluster/health?wait_for_status=yellow&timeout=5s"
  curl -sk -u "$OSA" -X DELETE "$OS/demo-reports,demo-audit-logs?ignore_unavailable=true" >/dev/null
  curl -sk -u "$OSA" -X PUT "$OS/demo-reports" -H "Content-Type: application/json" -d '{
    "settings": { "number_of_shards": 1, "number_of_replicas": 0,
      "analysis": { "filter": { "ru_stop": { "type": "stop", "stopwords": "_russian_" },
                                "ru_stemmer": { "type": "stemmer", "language": "russian" } },
                    "analyzer": { "ru_custom": { "type": "custom", "char_filter": ["html_strip"], "tokenizer": "standard",
                                                 "filter": ["lowercase", "ru_stop", "ru_stemmer"] } } } },
    "mappings": { "dynamic": "strict", "properties": {
      "report_id": { "type": "keyword" }, "group_code": { "type": "keyword" }, "status": { "type": "keyword" },
      "submitted_at": { "type": "date" }, "body_ru": { "type": "text", "analyzer": "ru_custom" }, "tags": { "type": "keyword" } } } }' >/dev/null
  curl -sk -u "$OSA" -X PUT "$OS/demo-audit-logs" -H "Content-Type: application/json" -d '{
    "settings": { "number_of_shards": 1, "number_of_replicas": 0 },
    "mappings": { "properties": { "@timestamp": { "type": "date" }, "db_engine": { "type": "keyword" },
      "src_ip": { "type": "ip" }, "user": { "type": "keyword" }, "action": { "type": "keyword" },
      "target_user": { "type": "keyword" }, "severity": { "type": "keyword" }, "docs_read": { "type": "long" } } } }' >/dev/null
  curl -sk -u "$OSA" -X POST "$OS/demo-reports/_bulk?refresh=wait_for" -H "Content-Type: application/x-ndjson" \
    --data-binary @"$D/reports_bulk.ndjson" | grep -o '"errors":[a-z]*'
  curl -sk -u "$OSA" -X POST "$OS/demo-audit-logs/_bulk?refresh=wait_for" -H "Content-Type: application/x-ndjson" \
    --data-binary @"$D/audit_events.ndjson" | grep -o '"errors":[a-z]*'
}

status() {
  echo "PostgreSQL demo_db:"
  $PG -d demo_db -c "SELECT 'students' AS table_name, count(*) FROM students UNION ALL SELECT 'student', count(*) FROM student
    UNION ALL SELECT 'enterprise', count(*) FROM enterprise UNION ALL SELECT 'placement', count(*) FROM placement
    UNION ALL SELECT 'report', count(*) FROM report UNION ALL SELECT 'attendance', count(*) FROM attendance;"
  echo "MongoDB demo_doc:"
  docker exec edu-mongodb mongosh --quiet "$MONGO_URI" --eval 'print("enterprises", db.enterprises.countDocuments(), "reports", db.reports.countDocuments())'
  echo "Redis (база 1): $(docker exec edu-redis redis-cli -n 1 DBSIZE) ключей"
  echo "Cassandra demo_log: $(docker exec edu-cassandra cqlsh -e 'SELECT count(*) FROM demo_log.attendance_by_student;' 2>/dev/null | sed -n 4p | tr -d ' ') строк"
  echo "ClickHouse demo_olap: $($CH --query 'SELECT count() FROM demo_olap.attendance_events') строк"
  echo "Neo4j demo: $($NEO_DEMO --format plain 'MATCH (n) RETURN count(n);' 2>/dev/null | tail -n 1) узлов"
  echo "OpenSearch: demo-reports $(curl -sk -u "$OSA" "$OS/demo-reports/_count" | grep -o '"count":[0-9]*'), demo-audit-logs $(curl -sk -u "$OSA" "$OS/demo-audit-logs/_count" | grep -o '"count":[0-9]*')"
}

prepare
case "${1:-all}" in
  all)        load_pg; load_mongo; load_redis; load_clickhouse; load_opensearch; load_cassandra; load_neo4j; status ;;
  pg)         load_pg ;;
  mongo)      load_mongo ;;
  redis)      load_redis ;;
  cassandra)  load_cassandra ;;
  clickhouse) load_clickhouse ;;
  neo4j)      load_neo4j ;;
  opensearch) load_opensearch ;;
  status)     status ;;
  *) echo "Укажите: all|pg|mongo|redis|cassandra|clickhouse|neo4j|opensearch|status"; exit 1 ;;
esac
