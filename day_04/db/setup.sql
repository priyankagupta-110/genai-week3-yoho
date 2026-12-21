-- 1. Create tables
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    status VARCHAR(50) NOT NULL,
    total_amount NUMERIC(10, 2) NOT NULL,
    order_date DATE NOT NULL
);

CREATE TABLE order_items (
    item_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_name VARCHAR(100) NOT NULL,
    quantity INT NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL
);

-- 2. Insert 20 sample orders across customers 1 to 5
INSERT INTO orders (order_id, customer_id, status, total_amount, order_date) VALUES
(101, 1, 'Delivered', 4500.00, '2026-11-01'),
(102, 1, 'Shipped', 1299.00, '2026-12-10'),
(103, 1, 'Processing', 899.50, '2026-12-18'),
(104, 1, 'Delivered', 2400.00, '2026-10-15'),
(105, 2, 'Delivered', 3200.00, '2026-11-05'),
(106, 2, 'Cancelled', 750.00, '2026-11-20'),
(107, 2, 'Shipped', 5400.00, '2026-12-14'),
(108, 2, 'Pending', 1100.00, '2026-12-20'),
(109, 3, 'Delivered', 950.00, '2026-10-28'),
(110, 3, 'Delivered', 1800.00, '2026-11-18'),
(111, 3, 'Shipped', 2150.00, '2026-12-12'),
(112, 3, 'Processing', 640.00, '2026-12-19'),
(113, 4, 'Delivered', 7800.00, '2026-11-02'),
(114, 4, 'Delivered', 1450.00, '2026-11-25'),
(115, 4, 'Shipped', 3100.00, '2026-12-15'),
(116, 4, 'Pending', 490.00, '2026-12-21'),
(117, 5, 'Delivered', 6200.00, '2026-10-30'),
(118, 5, 'Returned', 1999.00, '2026-11-12'),
(119, 5, 'Shipped', 4100.00, '2026-12-16'),
(120, 5, 'Processing', 2750.00, '2026-12-21');

-- 3. Insert sample order items
INSERT INTO order_items (order_id, product_name, quantity, unit_price) VALUES
(101, 'Wireless Mechanical Keyboard', 1, 3500.00),
(101, 'USB-C Hub', 1, 1000.00),
(102, 'Ergonomic Mouse', 1, 1299.00),
(103, 'Laptop Stand', 1, 899.50),
(104, '27-inch Monitor Arm', 1, 2400.00),
(105, 'Noise Cancelling Headphones', 1, 3200.00),
(106, 'Webcam Cover & Cleaning Kit', 3, 250.00),
(107, '4K Webcam', 1, 5400.00),
(108, 'Desk Mat XL', 1, 1100.00),
(109, 'Braided HDMI Cable', 2, 475.00),
(110, 'Portable SSD 500GB', 1, 1800.00),
(111, 'Bluetooth Speaker', 1, 2150.00),
(112, 'Phone Tripod', 1, 640.00),
(113, 'Standing Desk Converter', 1, 7800.00),
(114, 'LED Desk Lamp', 1, 1450.00),
(115, 'Docking Station', 1, 3100.00),
(116, 'Cable Organizer Box', 1, 490.00),
(117, 'Ultrawide Light Bar', 2, 3100.00),
(118, 'Wireless Charger Pad', 1, 1999.00),
(119, 'Condenser Microphone', 1, 4100.00),
(120, 'Studio Monitor Speakers', 1, 2750.00);

-- 4. Create read-only database user and grant SELECT only
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'assistant_readonly') THEN
        CREATE ROLE assistant_readonly LOGIN PASSWORD 'readonly_pass';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE assistant_db TO assistant_readonly;
GRANT USAGE ON SCHEMA public TO assistant_readonly;
GRANT SELECT ON orders, order_items TO assistant_readonly;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON orders, order_items FROM assistant_readonly;
