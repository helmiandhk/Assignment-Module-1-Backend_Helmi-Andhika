--Query 1 (Top 3 most expensive Electronics products that are still in stock)
SELECT p.product_id, p.name, p.price, p.stock
FROM products p
JOIN categories c ON c.category_id = p.category_id
WHERE c.name = 'Electronics'
  AND p.stock > 0
ORDER BY p.price DESC
LIMIT 3;

--Query 2 (5 most recent non-cancelled orders worth at least Rp 500.000)
SELECT order_id, user_id, ordered_at, status, total_amount
FROM orders
WHERE status <> 'cancelled'
  AND total_amount >= 500000
ORDER BY ordered_at DESC
LIMIT 5;

--Query 3 (5 cheapest products under Rp 300.000 that are in stock)
SELECT product_id, name, price
FROM products
WHERE price < 300000
  AND stock > 0
ORDER BY price ASC, name ASC
LIMIT 5;

--Query 4 (JOIN: items of Helmi Andhika's first order)
SELECT o.order_id,
       u.name AS customer,
       p.name AS product_name,
       oi.quantity,
       oi.unit_price,
       oi.quantity * oi.unit_price AS line_total
FROM orders o
JOIN users       u  ON u.user_id    = o.user_id
JOIN order_items oi ON oi.order_id  = o.order_id
JOIN products    p  ON p.product_id = oi.product_id
WHERE u.email = 'helmi.andhika@example.com'
ORDER BY o.ordered_at, p.name
LIMIT 2;

--Query 5 (Aggregate: total spending per customer (excluding cancelled orders))
SELECT u.user_id,
       u.name,
       COUNT(o.order_id)   AS total_orders,
       SUM(o.total_amount) AS total_spent
FROM users u
JOIN orders o ON o.user_id = u.user_id
WHERE o.status <> 'cancelled'
GROUP BY u.user_id, u.name
ORDER BY total_spent DESC
LIMIT 5;
