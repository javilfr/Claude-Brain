-- Q1: revenue by country
select country, sum(line) as revenue_cents from (
  select c.country as country, oi.quantity * oi.unit_price_cents as line
  from order_items oi, orders o, customers c
  where oi.order_id = o.id and o.customer_id = c.id and o.status = 'paid'
) group by country order by 2 desc, 1 asc

-- Q2: best sellers
select name, units from (
  select p.name as name, sum(oi.quantity) as units
  from products p join order_items oi on oi.product_id = p.id
  where oi.order_id in (select id from orders where status = 'paid')
  group by p.id
) order by units desc, name limit 3

-- Q3: never bought
select name from customers
where id not in (select customer_id from orders where status = 'paid' and customer_id is not null)
order by name

-- Q4: months of 2026
with m(month) as (values ('2026-01'),('2026-02'),('2026-03'),('2026-04'),('2026-05'),('2026-06'),
                         ('2026-07'),('2026-08'),('2026-09'),('2026-10'),('2026-11'),('2026-12'))
select m.month, (select coalesce(sum(oi.quantity * oi.unit_price_cents), 0)
                 from orders o join order_items oi on oi.order_id = o.id
                 where o.status = 'paid' and substr(o.ordered_at, 1, 7) = m.month) as revenue_cents
from m order by m.month

-- Q5: average order
select c.name, round(sum(oi.quantity * oi.unit_price_cents) * 1.0 / count(distinct o.id)) as avg_order_cents
from customers c join orders o on o.customer_id = c.id and o.status = 'paid'
join order_items oi on oi.order_id = o.id
group by c.id order by avg_order_cents desc, c.name

-- Q6: first purchase
select c.name, substr(min(o.ordered_at), 1, 10) as first_order,
       cast(round(julianday(substr(min(o.ordered_at), 1, 10)) - julianday(c.created_at)) as integer) as days_to_first
from customers c join orders o on o.customer_id = c.id
where o.status = 'paid'
group by c.id
order by 3, 1
