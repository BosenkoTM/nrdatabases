# ER-диаграмма предметной области варианта

```mermaid
erDiagram
    КЛИЕНТ ||--o{ ЗАКАЗ : "оформляет"
    ЗАКАЗ ||--|{ ПОЗИЦИЯ : "содержит"
    ТОВАР ||--o{ ПОЗИЦИЯ : "входит"
    КЛИЕНТ {
        bigint client_id PK
        string full_name
    }
    ЗАКАЗ {
        bigint order_id PK
        bigint client_id FK
        date created_at
    }
```
