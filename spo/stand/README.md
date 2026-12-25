# Учебный стенд «Колледж: производственная практика»

| Файл | Назначение | Листинг учебника |
|---|---|---|
| `docker-compose.yml` | 8 служб основного профиля + Kafka (профиль `streaming`), версии образов зафиксированы | 0.2 |
| `init.sh` | ключ MongoDB, каталоги резервных копий, `vm.max_map_count`, запуск, `rs.initiate`, демонстрационная база | 1.2 |
| `smoke_test.sh` | дымовой тест готовности всех СУБД | 1.6 |
| `load_demo.sh` | демонстрационная (тестовая) база данных `demo_*`, одинакова у всех | — |
| `load_variant.sh` | данные индивидуального варианта в базы `practice_*` | 0.3 |
| `demo/pg_schema.sql` | схема `demo_db`: анкеты `jsonb` и реляционная схема 3НФ (табл. 1.4) | — |
| `demo/docker-compose.demo.yml` | отдельный экземпляр Neo4j для демонстрационного графа (порты 7475, 7688) | — |
| `clickhouse/prometheus.xml` | конечная точка метрик ClickHouse (порт 9363) | гл. 8 |
| `ha-lab/` | Redis Master/Replica, 3 Sentinel, Prometheus, Grafana (ЛР 11) | прил. М |

```bash
./init.sh                # подготовка, запуск и демонстрационная база (около 2 мин)
./init.sh --kafka        # + брокер Kafka (ЛР 7)
./init.sh --no-demo      # без демонстрационной базы
./smoke_test.sh          # ALL SERVICES READY
./load_demo.sh status    # объёмы демонстрационной базы
docker compose down      # остановка с сохранением данных
docker compose -f docker-compose.yml -f demo/docker-compose.demo.yml down -v   # полное удаление вместе с демонстрационным графом
```

Для метрик ClickHouse добавьте в службу `clickhouse` строку тома
`- ./clickhouse/prometheus.xml:/etc/clickhouse-server/config.d/prometheus.xml:ro` и перезапустите службу.

Предупреждение `Found orphan containers (edu-neo4j-demo)` относится к экземпляру демонстрационного графа и ошибкой не является; ключ `--remove-orphans` не применяйте.

Порты: 5432, 27017, 6379, 9042, 8123, 9000, 7474, 7687, 9200, 5601; демонстрационный граф — 7475, 7688; ЛР 11 — 16379, 16380, 9090, 3000; ЛР 12 — 27018, 6380.
