#!/usr/bin/env bash
set -euo pipefail
echo "[1/7] PostgreSQL:" && docker exec edu-postgres pg_isready -U dba_admin -d practice_db
echo "[2/7] Redis:"      && docker exec edu-redis redis-cli PING
echo "[3/7] MongoDB:"    && docker exec edu-mongodb mongosh --quiet -u dba_admin -p 'ChangeMe_Mongo2027!' --authenticationDatabase admin --eval "rs.status().members[0].stateStr"
echo "[4/7] Cassandra:"  && docker exec edu-cassandra nodetool status | grep -E '^UN'
echo "[5/7] ClickHouse:" && curl -sf "http://127.0.0.1:8123/ping"
echo "[6/7] Neo4j:"      && docker exec edu-neo4j cypher-shell -u neo4j -p 'ChangeMe_Neo2027!' --format plain "RETURN 'Neo4j OK' AS status;"
echo "[7/7] OpenSearch:" && curl -sk -u 'admin:ChangeMe_Os2027!' "https://127.0.0.1:9200/_cluster/health" | jq -r '.status'
echo "ALL SERVICES READY"
