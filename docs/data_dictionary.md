# Data Dictionary

Source: Olist Brazilian e-commerce dataset (9 tables, orders from Sep 2016 to Oct 2018).
**PK** = primary key, **FK** = foreign key. Column names below are the *cleaned* names (two misspelled
source columns, `product_name_lenght` and `product_description_lenght`, are renamed during cleaning).

## customers (99,441 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| customer_id | text | PK | Id given to a customer for ONE order (changes with every order) |
| customer_unique_id | text | | Id of the real person; use this to count customers and repeat buyers |
| customer_zip_code_prefix | int | logical FK -> geolocation | First 5 digits of the zip code |
| customer_city | text | | City name (cleaned to lower case) |
| customer_state | text | | Two-letter Brazilian state code |

## orders (99,441 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| order_id | text | PK | Unique order id |
| customer_id | text | FK -> customers | Who placed the order |
| order_status | text | | delivered, shipped, canceled, unavailable, invoiced, processing, created, approved |
| order_purchase_timestamp | datetime | | When the customer placed the order |
| order_approved_at | datetime | | When payment was approved |
| order_delivered_carrier_date | datetime | | When the order was handed to the carrier |
| order_delivered_customer_date | datetime | | When the customer received the order |
| order_estimated_delivery_date | datetime | | Delivery date promised to the customer |
| purchase_month | text | | (added in cleaning) purchase month as `YYYY-MM`, used for monthly trends |

## order_items (112,650 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| order_id | text | PK, FK -> orders | Order the item belongs to |
| order_item_id | int | PK | Item number inside the order (1, 2, 3...) |
| product_id | text | FK -> products | Product bought |
| seller_id | text | FK -> sellers | Seller who sold it |
| shipping_limit_date | datetime | | Deadline for the seller to hand the item to the carrier |
| price | float | | Item price (BRL) |
| freight_value | float | | Shipping cost for this item (BRL) |

## order_payments (103,886 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| order_id | text | PK, FK -> orders | Order paid |
| payment_sequential | int | PK | Payment number when an order is paid in several parts |
| payment_type | text | | credit_card, boleto, voucher, debit_card |
| payment_installments | int | | Number of installments chosen |
| payment_value | float | | Amount paid (BRL) |

## order_reviews (99,224 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| review_id | text | PK (with order_id) | Review id (can repeat across orders in the raw data) |
| order_id | text | PK, FK -> orders | Order reviewed |
| review_score | int | | 1 (worst) to 5 (best) |
| review_comment_title | text | | Optional title (mostly empty) |
| review_comment_message | text | | Optional comment (often empty) |
| review_creation_date | datetime | | When the satisfaction survey was sent |
| review_answer_timestamp | datetime | | When the customer answered |

## products (32,951 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| product_id | text | PK | Unique product id |
| product_category_name | text | FK -> category_translation | Category in Portuguese |
| product_name_length | float | | Number of characters in the product name (renamed from `lenght`) |
| product_description_length | float | | Number of characters in the description (renamed from `lenght`) |
| product_photos_qty | float | | Number of photos |
| product_weight_g | float | | Weight in grams |
| product_length_cm / product_height_cm / product_width_cm | float | | Package size |
| category_english | text | | (added in cleaning) English category name |

## sellers (3,095 rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| seller_id | text | PK | Unique seller id |
| seller_zip_code_prefix | int | logical FK -> geolocation | Zip code prefix |
| seller_city | text | | City (cleaned to lower case) |
| seller_state | text | | State code |

## geolocation (1,000,163 raw rows)
| Column | Type | Key | Meaning |
|---|---|---|---|
| geolocation_zip_code_prefix | int | PK (after cleaning) | Zip code prefix |
| geolocation_lat / geolocation_lng | float | | Latitude / longitude (averaged per zip after cleaning) |
| geolocation_city / geolocation_state | text | | City / state |

## category_translation (71 rows raw, 74 after cleaning adds pc_gamer, portable kitchen and `unknown`)
| Column | Type | Key | Meaning |
|---|---|---|---|
| product_category_name | text | PK | Portuguese category name |
| product_category_name_english | text | | English category name |

## Relationships
- customers 1 --- N orders
- orders 1 --- N order_items, order_payments; orders 1 --- 1 order_reviews (after cleaning)
- products 1 --- N order_items; sellers 1 --- N order_items
- category_translation 1 --- N products (enforced after cleaning added 3 missing categories)
- geolocation 1 --- N customers/sellers (logical only, not enforced: a few zip codes are missing)

ER diagram: `er_diagram.png`
