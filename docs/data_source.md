# Источник данных

## Набор

- Название: eCommerce Events History in Cosmetics Shop.
- Страница: https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop
- Период: 2019-10-01 — 2020-02-29.
- Файлы: `2019-Oct.csv`, `2019-Nov.csv`, `2019-Dec.csv`, `2020-Jan.csv`,
  `2020-Feb.csv`.
- Grain: одно пользовательское событие с одним товаром.

## Проверенный объём

| Слой | Строк |
|---|---:|
| Raw CSV | 20 692 840 |
| Валидные строки до дедупликации | 20 692 709 |
| Точные дубли | 1 109 091 |
| Clean parquet | 19 583 618 |

131 строка с отрицательной ценой исключена, включая 126 purchase-событий на
−3 825,42. Положительные цены выше p99,9 = 230,16 не удалены.

## Как получить

```bash
kaggle datasets download \
  -d mkechinov/ecommerce-events-history-in-cosmetics-shop \
  -p data/raw --unzip
```

Данные не коммитятся. Пользователь должен принять условия и лицензию Kaggle dataset.

## Семантические ограничения

- Несколько purchase-событий одной сессии могут относиться к одному заказу.
- Стабильного `order_id` нет.
- `price` не содержит quantity, discount, tax, refund status или себестоимость.
- `category_code` и `brand` заполнены не для всех событий.
- Первое наблюдаемое событие не обязательно является первым lifetime-событием.
