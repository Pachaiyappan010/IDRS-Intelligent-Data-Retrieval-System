-- ============================================================
-- IDRS - Intelligent Data Retrieval System
-- Enhanced Schema
-- ============================================================

PRAGMA foreign_keys = ON;

-- Drop tables if they already exist
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS customers;

-- ============================================================
-- CUSTOMERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS customers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    email       TEXT    UNIQUE NOT NULL,
    country     TEXT    NOT NULL,
    city        TEXT    NOT NULL,
    phone       TEXT,
    join_date   TEXT    NOT NULL
);
CREATE INDEX idx_customers_country ON customers(country);
CREATE INDEX idx_customers_city    ON customers(city);

-- ============================================================
-- CATEGORIES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE
);

-- ============================================================
-- PRODUCTS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    category_id INTEGER NOT NULL,
    price       REAL    NOT NULL,
    stock       INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY(category_id) REFERENCES categories(id)
);
CREATE INDEX idx_products_category ON products(category_id);

-- ============================================================
-- ORDERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    amount      REAL    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'completed',
    order_date  TEXT    NOT NULL,
    FOREIGN KEY(customer_id) REFERENCES customers(id)
);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date     ON orders(order_date);
CREATE INDEX idx_orders_amount   ON orders(amount);
CREATE INDEX idx_orders_status   ON orders(status);

-- ============================================================
-- ORDER ITEMS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS order_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    INTEGER NOT NULL,
    product_id  INTEGER NOT NULL,
    quantity    INTEGER NOT NULL DEFAULT 1,
    unit_price  REAL    NOT NULL,
    FOREIGN KEY(order_id)   REFERENCES orders(id),
    FOREIGN KEY(product_id) REFERENCES products(id)
);
CREATE INDEX idx_order_items_order   ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);

-- ============================================================
-- INSERT CUSTOMERS (30 records)
-- ============================================================
INSERT INTO customers (name, email, country, city, phone, join_date) VALUES
('Alice Johnson',    'alice@example.com',    'USA',     'New York',    '555-1001', '2022-01-15'),
('Bob Smith',        'bob@example.com',      'Canada',  'Toronto',     '555-1002', '2022-02-20'),
('Carlos Mendez',    'carlos@example.com',   'Brazil',  'Sao Paulo',   '555-1003', '2022-03-10'),
('Diana Prince',     'diana@example.com',    'Canada',  'Vancouver',   '555-1004', '2022-04-05'),
('Ethan Brown',      'ethan@example.com',    'USA',     'Chicago',     '555-1005', '2022-05-18'),
('Fiona Campbell',   'fiona@example.com',    'Canada',  'Montreal',    '555-1006', '2022-06-22'),
('Grace Kim',        'grace@example.com',    'USA',     'Los Angeles', '555-1007', '2022-07-30'),
('Hassan Ali',       'hassan@example.com',   'Canada',  'Calgary',     '555-1008', '2022-08-14'),
('Irene Perez',      'irene@example.com',    'Mexico',  'Mexico City', '555-1009', '2022-09-01'),
('James Lee',        'james@example.com',    'USA',     'Houston',     '555-1010', '2022-10-17'),
('Karen White',      'karen@example.com',    'UK',      'London',      '555-1011', '2022-11-05'),
('Liam Turner',      'liam@example.com',     'UK',      'Manchester',  '555-1012', '2022-12-20'),
('Maya Patel',       'maya@example.com',     'India',   'Mumbai',      '555-1013', '2023-01-08'),
('Nathan Fox',       'nathan@example.com',   'USA',     'Dallas',      '555-1014', '2023-02-14'),
('Olivia Green',     'olivia@example.com',   'Canada',  'Ottawa',      '555-1015', '2023-03-25'),
('Patrick Dunn',     'patrick@example.com',  'Ireland', 'Dublin',      '555-1016', '2023-04-11'),
('Quinn Adams',      'quinn@example.com',    'USA',     'Seattle',     '555-1017', '2023-05-07'),
('Rachel Stone',     'rachel@example.com',   'UK',      'Birmingham',  '555-1018', '2023-06-19'),
('Samuel Okafor',    'samuel@example.com',   'Nigeria', 'Lagos',       '555-1019', '2023-07-03'),
('Tina Zhang',       'tina@example.com',     'China',   'Shanghai',    '555-1020', '2023-08-22'),
('Umar Sheikh',      'umar@example.com',     'India',   'Delhi',       '555-1021', '2023-09-15'),
('Vera Novak',       'vera@example.com',     'Germany', 'Berlin',      '555-1022', '2023-10-30'),
('William Moore',    'william@example.com',  'USA',     'Phoenix',     '555-1023', '2023-11-12'),
('Xena Cruz',        'xena@example.com',     'Mexico',  'Guadalajara', '555-1024', '2023-12-01'),
('Yuki Tanaka',      'yuki@example.com',     'Japan',   'Tokyo',       '555-1025', '2024-01-18'),
('Zara Ahmed',       'zara@example.com',     'UAE',     'Dubai',       '555-1026', '2024-02-05'),
('Aaron Davis',      'aaron@example.com',    'USA',     'Miami',       '555-1027', '2024-03-10'),
('Bella Ross',       'bella@example.com',    'Canada',  'Edmonton',    '555-1028', '2024-04-15'),
('Chen Wei',         'chen@example.com',     'China',   'Beijing',     '555-1029', '2024-05-20'),
('Deepa Sharma',     'deepa@example.com',    'India',   'Bangalore',   '555-1030', '2024-06-08');

-- ============================================================
-- INSERT CATEGORIES
-- ============================================================
INSERT INTO categories (name) VALUES
('Electronics'),
('Clothing'),
('Books'),
('Home & Kitchen'),
('Sports');

-- ============================================================
-- INSERT PRODUCTS (25 records)
-- ============================================================
INSERT INTO products (name, category_id, price, stock) VALUES
('Laptop Pro 15',       1, 1299.99, 45),
('Wireless Earbuds',    1,   89.99, 200),
('Smartphone X12',      1,  799.99, 80),
('Smart Watch',         1,  249.99, 120),
('USB-C Hub',           1,   49.99, 300),
('Men T-Shirt',         2,   19.99, 500),
('Women Jacket',        2,   79.99, 150),
('Running Shoes',       2,   99.99, 200),
('Jeans Classic',       2,   59.99, 250),
('Winter Coat',         2,  149.99, 80),
('Python Programming',  3,   45.00, 100),
('Data Structures',     3,   40.00, 75),
('Machine Learning',    3,   55.00, 60),
('Web Development',     3,   42.00, 90),
('Database Systems',    3,   38.00, 85),
('Coffee Maker',        4,   69.99, 130),
('Air Fryer',           4,  119.99, 95),
('Blender Pro',         4,   89.99, 110),
('Pressure Cooker',     4,   99.99, 70),
('Dinner Set 12pc',     4,   59.99, 60),
('Yoga Mat',            5,   29.99, 400),
('Dumbbells 10kg',      5,   54.99, 180),
('Cycling Helmet',      5,   69.99, 90),
('Tennis Racket',       5,   89.99, 55),
('Football',            5,   34.99, 220);

-- ============================================================
-- INSERT ORDERS (50 records)
-- ============================================================
INSERT INTO orders (customer_id, amount, status, order_date) VALUES
(1,  120.50, 'completed', '2024-01-02'),
(1,   75.00, 'completed', '2024-02-20'),
(1,  340.00, 'completed', '2024-03-15'),
(2,   90.00, 'completed', '2024-02-15'),
(2,  150.00, 'completed', '2024-03-05'),
(2,  220.00, 'pending',   '2024-04-10'),
(3,  210.75, 'completed', '2024-03-10'),
(3,   55.00, 'completed', '2024-04-22'),
(4,  300.00, 'completed', '2024-01-25'),
(4,   88.50, 'cancelled', '2024-02-28'),
(5,  180.00, 'completed', '2024-03-18'),
(5,  420.00, 'completed', '2024-04-05'),
(5,   65.75, 'pending',   '2024-05-01'),
(6,   95.50, 'completed', '2024-02-08'),
(6,  175.00, 'completed', '2024-03-30'),
(7,  220.00, 'completed', '2024-01-30'),
(7,  510.00, 'completed', '2024-04-18'),
(8,  160.00, 'completed', '2024-03-22'),
(8,   72.25, 'pending',   '2024-05-05'),
(9,  390.00, 'completed', '2024-02-12'),
(9,  115.00, 'completed', '2024-04-25'),
(10, 250.00, 'completed', '2024-01-20'),
(10, 430.00, 'completed', '2024-03-08'),
(11, 180.50, 'completed', '2024-02-05'),
(11, 300.00, 'completed', '2024-04-12'),
(12,  95.00, 'cancelled', '2024-03-14'),
(13, 560.00, 'completed', '2024-01-08'),
(13, 145.00, 'completed', '2024-03-25'),
(14, 275.00, 'completed', '2024-02-18'),
(14, 490.00, 'completed', '2024-04-30'),
(15, 105.00, 'completed', '2024-01-28'),
(15, 230.00, 'completed', '2024-03-11'),
(16, 315.00, 'completed', '2024-02-22'),
(17, 155.00, 'completed', '2024-04-07'),
(17, 285.00, 'completed', '2024-05-03'),
(18, 195.00, 'pending',   '2024-05-08'),
(19, 420.00, 'completed', '2024-01-15'),
(20, 345.00, 'completed', '2024-03-20'),
(21, 185.00, 'completed', '2024-02-25'),
(22, 640.00, 'completed', '2024-04-01'),
(23, 270.00, 'completed', '2024-03-05'),
(24, 130.00, 'completed', '2024-04-22'),
(25, 895.00, 'completed', '2024-01-12'),
(25, 240.00, 'completed', '2024-03-28'),
(26, 580.00, 'completed', '2024-02-10'),
(27, 175.00, 'completed', '2024-04-14'),
(28, 320.00, 'completed', '2024-05-02'),
(29, 460.00, 'completed', '2024-03-17'),
(30, 135.00, 'pending',   '2024-05-10'),
(30, 290.00, 'completed', '2024-04-26');

-- ============================================================
-- INSERT ORDER ITEMS (sample linking orders to products)
-- ============================================================
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1,  2,  1,  89.99),
(1,  21, 1,  29.99),
(2,  11, 1,  45.00),
(3,  3,  1, 799.99),
(4,  12, 2,  40.00),
(5,  7,  1,  79.99),
(6,  4,  1, 249.99),
(7,  5,  3,  49.99),
(8,  21, 1,  29.99),
(9,  1,  1,1299.99),
(10, 8,  1,  99.99),
(11, 16, 2,  69.99),
(12, 3,  1, 799.99),
(13, 22, 1,  54.99),
(14, 6,  4,  19.99),
(15, 9,  2,  59.99),
(16, 17, 2, 119.99),
(17, 1,  1,1299.99),
(18, 18, 1,  89.99),
(19, 13, 3,  55.00),
(20, 2,  2,  89.99),
(21, 14, 2,  42.00),
(22, 3,  1, 799.99),
(23, 7,  1,  79.99),
(24, 1,  1,1299.99),
(25, 10, 2, 149.99),
(26, 4,  1, 249.99),
(27, 25, 3,  34.99),
(28, 5,  5,  49.99),
(29, 16, 1,  69.99),
(30, 23, 1,  69.99),
(31, 12, 2,  40.00),
(32, 19, 2,  99.99),
(33, 2,  3,  89.99),
(34, 24, 1,  89.99),
(35, 15, 2,  38.00),
(36, 20, 1,  59.99),
(37, 3,  1, 799.99),
(38, 4,  1, 249.99),
(39, 22, 2,  54.99),
(40, 1,  1,1299.99),
(41, 17, 2, 119.99),
(42, 8,  1,  99.99),
(43, 3,  1, 799.99),
(44, 2,  2,  89.99),
(45, 1,  1,1299.99),
(46, 16, 2,  69.99),
(47, 9,  3,  59.99),
(48, 3,  1, 799.99),
(49, 13, 2,  55.00),
(50, 15, 3,  38.00);
