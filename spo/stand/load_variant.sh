#!/usr/bin/env bash
# Загрузка данных индивидуального варианта (каталог variant/, создаётся блокнотом labs/lab00_variant_generator.ipynb)
# Данные загружаются в базы лабораторных работ (practice_*); демонстрационная база demo_* создаётся отдельно: ./load_demo.sh
# Использование: ./load_variant.sh pg|mongo|redis|cassandra|kafka|neo4j|opensearch|audit
set -euo pipefail
cd "$(dirname "$0")"
V=variant
[ -f "$V/variant.json" ] || { echo "Нет данных варианта: выполните labs/lab00_variant_generator.ipynb"; exit 1; }
MONGO_URI="mongodb://dba_admin:ChangeMe_Mongo2027!@127.0.0.1:27017/practice_doc?authSource=admin&directConnection=true"
OS="https://127.0.0.1:9200"; OSA='admin:ChangeMe_Os2027!'
case "${1:-}" in
  pg)          # ЛР 3: анкеты студентов
    docker cp "$V/students.csv" edu-postgres:/tmp/students.csv
    docker exec edu-postgres psql -U dba_admin -d practice_db -c "\copy students (full_name, group_code, profile) FROM '/tmp/students.csv' CSV HEADER"
    ;;
  mongo)       # ЛР 4 (данные используются в ЛР 5, 10, 14): предприятия и отчёты
    docker cp "$V/enterprises.json" edu-mongodb:/tmp/enterprises.json
    docker cp "$V/reports.json" edu-mongodb:/tmp/reports.json
    docker exec edu-mongodb mongoimport --uri "$MONGO_URI" --collection enterprises --jsonArray --file /tmp/enterprises.json
    docker exec edu-mongodb mongoimport --uri "$MONGO_URI" --collection reports --jsonArray --file /tmp/reports.json
    ;;
  redis)       # ЛР 6: сессии, кэш предприятий, рейтинг
    docker exec -i edu-redis redis-cli < "$V/redis_seed.txt" | sort | uniq -c
    ;;
  cassandra)   # ЛР 7: журнал посещаемости
    docker cp "$V/attendance.csv" edu-cassandra:/tmp/attendance.csv
    docker exec edu-cassandra cqlsh -e "COPY practice_log.attendance_by_student (student_id, year_month, event_ts, enterprise_id, check_type, status) FROM '/tmp/attendance.csv' WITH HEADER = true AND TTL = 31536000"
    ;;
  kafka)       # ЛР 7: поток событий для ClickHouse
    docker exec -i edu-kafka /opt/kafka/bin/kafka-console-producer.sh --bootstrap-server localhost:9092 \
      --topic practice.attendance.events < "$V/attendance_events.jsonl"
    echo "Отправлено событий: $(wc -l < "$V/attendance_events.jsonl")"
    ;;
  neo4j)       # ЛР 8: граф компетенций
    docker cp "$V/graph.cypher" edu-neo4j:/tmp/graph.cypher
    docker exec edu-neo4j cypher-shell -u neo4j -p 'ChangeMe_Neo2027!' -f /tmp/graph.cypher
    docker exec edu-neo4j cypher-shell -u neo4j -p 'ChangeMe_Neo2027!' "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS cnt;"
    ;;
  opensearch)  # ЛР 9: отчёты для полнотекстового поиска
    curl -sk -u "$OSA" -X POST "$OS/practice-reports-v1/_bulk?refresh=wait_for" -H "Content-Type: application/x-ndjson" \
      --data-binary @"$V/reports_bulk.ndjson" | grep -o '"errors":[a-z]*'
    ;;
  audit)       # ЛР 13: журнал аудита с учебным инцидентом
    curl -sk -u "$OSA" -X POST "$OS/db-audit-logs-2027.03.15/_bulk?refresh=wait_for" -H "Content-Type: application/x-ndjson" \
      --data-binary @"$V/audit_events.ndjson" | grep -o '"errors":[a-z]*'
    ;;
  *) echo "Укажите набор: pg|mongo|redis|cassandra|kafka|neo4j|opensearch|audit"; exit 1 ;;
esac
