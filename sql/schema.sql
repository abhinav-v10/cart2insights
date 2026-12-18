-- ============================================================
-- Cart2Insights - database schema (MySQL)
-- One CREATE TABLE per table in the ER diagram (docs/er_diagram.png).
-- Parent tables come first so foreign keys can point to them.
-- Statements are separated by semicolons; lines starting with -- are comments.
-- ============================================================

-- Remove old tables first (children before parents) so this file can be re-run safely
DROP TABLE IF EXISTS order_reviews;
DROP TABLE IF EXISTS order_payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS category_translation;
DROP TABLE IF EXISTS sellers;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS geolocation;

-- geolocation: one row per zip code prefix (after cleaning)
CREATE TABLE geolocation (
    geolocation_zip_code_prefix INT PRIMARY KEY,
    geolocation_lat DOUBLE,
    geolocation_lng DOUBLE,
    geolocation_city VARCHAR(100),
    geolocation_state CHAR(2)
);

-- customers: customer_id is one id per order; customer_unique_id is the real person
-- (zip code is a logical link to geolocation only, so no FOREIGN KEY here)
CREATE TABLE customers (
    customer_id VARCHAR(40) PRIMARY KEY,
    customer_unique_id VARCHAR(40) NOT NULL,
    customer_zip_code_prefix INT,
    customer_city VARCHAR(100),
    customer_state CHAR(2)
);

CREATE TABLE sellers (
    seller_id VARCHAR(40) PRIMARY KEY,
    seller_zip_code_prefix INT,
    seller_city VARCHAR(100),
    seller_state CHAR(2)
);

CREATE TABLE category_translation (
    product_category_name VARCHAR(100) PRIMARY KEY,
    product_category_name_english VARCHAR(100)
);

CREATE TABLE products (
    product_id VARCHAR(40) PRIMARY KEY,
    product_category_name VARCHAR(100),
    product_name_length INT,
    product_description_length INT,
    product_photos_qty INT,
    product_weight_g DOUBLE,
    product_length_cm DOUBLE,
    product_height_cm DOUBLE,
    product_width_cm DOUBLE,
    category_english VARCHAR(100),
    FOREIGN KEY (product_category_name) REFERENCES category_translation (product_category_name)
);

CREATE TABLE orders (
    order_id VARCHAR(40) PRIMARY KEY,
    customer_id VARCHAR(40) NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    order_purchase_timestamp DATETIME NOT NULL,
    order_approved_at DATETIME,
    order_delivered_carrier_date DATETIME,
    order_delivered_customer_date DATETIME,
    order_estimated_delivery_date DATETIME,
    purchase_month CHAR(7),
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
);

-- order_items: composite primary key (an order can have several items)
CREATE TABLE order_items (
    order_id VARCHAR(40) NOT NULL,
    order_item_id INT NOT NULL,
    product_id VARCHAR(40) NOT NULL,
    seller_id VARCHAR(40) NOT NULL,
    shipping_limit_date DATETIME,
    price DOUBLE NOT NULL,
    freight_value DOUBLE NOT NULL,
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES orders (order_id),
    FOREIGN KEY (product_id) REFERENCES products (product_id),
    FOREIGN KEY (seller_id) REFERENCES sellers (seller_id)
);

-- order_payments: an order can be paid in several parts
CREATE TABLE order_payments (
    order_id VARCHAR(40) NOT NULL,
    payment_sequential INT NOT NULL,
    payment_type VARCHAR(20) NOT NULL,
    payment_installments INT NOT NULL,
    payment_value DOUBLE NOT NULL,
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);

-- order_reviews: review_id can repeat across orders, so the key is (review_id, order_id)
CREATE TABLE order_reviews (
    review_id VARCHAR(40) NOT NULL,
    order_id VARCHAR(40) NOT NULL,
    review_score INT NOT NULL,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date DATETIME,
    review_answer_timestamp DATETIME,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);
