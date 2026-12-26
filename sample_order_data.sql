INSERT INTO categories (name, description)
VALUES ('Electronics', 'Gadgets and devices');

INSERT INTO products (category_id, name, description, price, stock)
SELECT category_id, 'Wireless Bluetooth Earbuds', 'Bluetooth 5.5 earbuds', 349000, 120
FROM categories WHERE name = 'Electronics';

INSERT INTO products (category_id, name, description, price, stock)
SELECT category_id, 'Mechanical Keyboard 75%', 'Hot-swappable 75% keyboard', 799000, 45
FROM categories WHERE name = 'Electronics';

INSERT INTO orders (user_id, total_amount, status)
SELECT user_id, 1148000, 'paid' FROM users WHERE email = 'helmi@example.com';

INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT (SELECT order_id FROM orders LIMIT 1), product_id, 1, price
FROM products;