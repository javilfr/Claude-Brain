-- Q1
SELECT c.country, SUM(i.quantity * i.unit_price_cents) AS revenue_cents
FROM orders o
JOIN customers c ON c.id = o.customer_id
JOIN order_items i ON i.order_id = o.id
WHERE o.status = 'paid'
GROUP BY c.country
ORDER BY revenue_cents DESC, c.country;

-- Q2
SELECT p.name, SUM(i.quantity) AS units
FROM order_items i
JOIN orders o ON o.id = i.order_id AND o.status = 'paid'
JOIN products p ON p.id = i.product_id
GROUP BY p.id, p.name
ORDER BY units DESC, p.name
LIMIT 3;

-- Q3
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
WHERE o.id IS NULL
ORDER BY c.name;

-- Q4
WITH RECURSIVE months(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM months WHERE n < 12),
sales AS (
  SELECT strftime('%Y-%m', o.ordered_at) AS month, SUM(i.quantity * i.unit_price_cents) AS cents
  FROM orders o JOIN order_items i ON i.order_id = o.id
  WHERE o.status = 'paid'
  GROUP BY month
)
SELECT '2026-' || printf('%02d', n) AS month, COALESCE(s.cents, 0) AS revenue_cents
FROM months LEFT JOIN sales s ON s.month = '2026-' || printf('%02d', n)
ORDER BY month;

-- Q5
WITH paid AS (
  SELECT o.id, o.customer_id, SUM(i.quantity * i.unit_price_cents) AS value
  FROM orders o JOIN order_items i ON i.order_id = o.id
  WHERE o.status = 'paid' AND o.customer_id IS NOT NULL
  GROUP BY o.id
)
SELECT c.name, ROUND(AVG(p.value)) AS avg_order_cents
FROM paid p JOIN customers c ON c.id = p.customer_id
GROUP BY c.id
ORDER BY avg_order_cents DESC, c.name;

-- Q6
WITH firsts AS (
  SELECT customer_id, date(MIN(ordered_at)) AS first_order
  FROM orders WHERE status = 'paid' AND customer_id IS NOT NULL
  GROUP BY customer_id
)
SELECT c.name, f.first_order, CAST(julianday(f.first_order) - julianday(c.created_at) AS INTEGER) AS days_to_first
FROM firsts f JOIN customers c ON c.id = f.customer_id
ORDER BY days_to_first, c.name;
