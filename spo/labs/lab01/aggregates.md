# Агрегаты предметной области варианта

```mermaid
classDiagram
    class Order["Заказ (документ)"] {
        <<агрегат>>
        order_id : long
        items : Item[]
    }
    class Item["Позиция"] {
        product_id : long
        qty : int
    }
    Order "1" *-- "1..*" Item : содержит
```
