#!/usr/bin/env bash
# Подготовка и запуск учебного стенда (листинг 1.2 учебника).
# Запуск: ./init.sh            — подготовка + запуск 8 служб основного профиля + демонстрационная база данных
#         ./init.sh --kafka    — дополнительно брокер Kafka (профиль streaming)
#         ./init.sh --no-demo  — без создания демонстрационной базы данных (экономия памяти и времени)
set -euo pipefail
cd "$(dirname "$0")"
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

# 1. Каталоги резервных копий и ключ внутренней аутентификации MongoDB (не хранится в git)
mkdir -p backups/opensearch backups/neo4j backups/postgres backups/mongo
if [ ! -f mongo-keyfile ]; then
  openssl rand -base64 756 > mongo-keyfile
fi
chmod 400 mongo-keyfile
$SUDO chown 999:999 mongo-keyfile                 # UID процесса mongod в образе
$SUDO chown 1000:1000 backups/opensearch          # UID процесса OpenSearch
$SUDO chown 7474:7474 backups/neo4j               # UID процесса Neo4j

# 2. Параметр ядра для OpenSearch
$SUDO sysctl -w vm.max_map_count=262144 >/dev/null

# 3. Запуск
docker compose up -d
case " $* " in *" --kafka "*) docker compose --profile streaming up -d kafka ;; esac

# 4. Однократная инициализация набора реплик rs0
echo "Ожидание MongoDB..."
for i in $(seq 1 30); do
  if docker exec edu-mongodb mongosh --quiet "mongodb://dba_admin:ChangeMe_Mongo2027!@127.0.0.1:27017/admin?directConnection=true" \
       --eval 'db.adminCommand({ping:1}).ok' >/dev/null 2>&1; then break; fi
  sleep 2
done
docker exec edu-mongodb mongosh --quiet \
  "mongodb://dba_admin:ChangeMe_Mongo2027!@127.0.0.1:27017/admin?directConnection=true" \
  --eval 'try { rs.status().ok } catch (e) { rs.initiate({_id:"rs0", members:[{_id:0, host:"localhost:27017"}]}).ok }'
docker compose ps

# 5. Демонстрационная (тестовая) база данных сквозного примера во всех СУБД (stand/load_demo.sh)
case " $* " in
  *" --no-demo "*) echo "Демонстрационная база не создавалась: ./load_demo.sh all" ;;
  *) ./load_demo.sh all ;;
esac
