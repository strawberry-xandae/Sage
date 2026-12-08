# Advanced SQL and Database Programmability in PostgreSQL
### A Step-by-Step Tutorial for BSIT 3rd Year Simulation

---

## 0. Setup: Sample Database Creation and Data

Run this first. It creates a small **company / sales** database used throughout every section below.

```sql
-- =========================================================
-- 0.1 Database creation
-- =========================================================
DROP DATABASE IF EXISTS company_db;
CREATE DATABASE company_db;
-- Connect to it before continuing: \c company_db

-- =========================================================
-- 0.2 Schema
-- =========================================================
DROP TABLE IF EXISTS order_items, orders, employees, departments, customers, products, audit_log CASCADE;

CREATE TABLE departments (
    dept_id     SERIAL PRIMARY KEY,
    dept_name   VARCHAR(50) NOT NULL,
    budget      NUMERIC(12,2) NOT NULL DEFAULT 0
);

CREATE TABLE employees (
    emp_id       SERIAL PRIMARY KEY,
    first_name   VARCHAR(50) NOT NULL,
    last_name    VARCHAR(50) NOT NULL,
    dept_id      INT REFERENCES departments(dept_id),
    manager_id   INT REFERENCES employees(emp_id),
    salary       NUMERIC(10,2) NOT NULL,
    hire_date    DATE NOT NULL
);

CREATE TABLE customers (
    customer_id   SERIAL PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    city          VARCHAR(50),
    join_date     DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE products (
    product_id   SERIAL PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category     VARCHAR(50),
    unit_price   NUMERIC(10,2) NOT NULL,
    stock_qty    INT NOT NULL DEFAULT 0
);

CREATE TABLE orders (
    order_id     SERIAL PRIMARY KEY,
    customer_id  INT REFERENCES customers(customer_id),
    emp_id       INT REFERENCES employees(emp_id),
    order_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    status       VARCHAR(20) NOT NULL DEFAULT 'PENDING'
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id      INT REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id    INT REFERENCES products(product_id),
    quantity      INT NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(10,2) NOT NULL
);

-- table used later for triggers/audit demo
CREATE TABLE audit_log (
    audit_id     SERIAL PRIMARY KEY,
    table_name   VARCHAR(50),
    action       VARCHAR(10),
    row_id       INT,
    action_time  TIMESTAMP DEFAULT NOW(),
    details      TEXT
);

-- =========================================================
-- 0.3 Sample data
-- =========================================================
INSERT INTO departments (dept_name, budget) VALUES
('Sales', 500000),
('IT', 800000),
('HR', 200000),
('Finance', 350000);

INSERT INTO employees (first_name, last_name, dept_id, manager_id, salary, hire_date) VALUES
('Juan', 'Dela Cruz', 2, NULL, 90000, '2018-01-15'),   -- 1: IT head
('Maria', 'Santos', 1, NULL, 85000, '2017-03-10'),      -- 2: Sales head
('Pedro', 'Reyes', 2, 1, 55000, '2020-06-01'),          -- 3
('Ana', 'Lopez', 2, 1, 58000, '2021-02-20'),            -- 4
('Jose', 'Garcia', 1, 2, 40000, '2019-09-15'),          -- 5
('Liza', 'Torres', 1, 2, 42000, '2022-01-10'),          -- 6
('Mark', 'Cruz', 3, NULL, 60000, '2016-05-05'),         -- 7: HR head
('Nina', 'Ramos', 4, NULL, 65000, '2015-11-11'),        -- 8: Finance head
('Carlo', 'Bautista', 3, 7, 35000, '2023-03-01'),       -- 9
('Ella', 'Mendoza', 4, 8, 38000, '2023-07-19');         -- 10

INSERT INTO customers (customer_name, city, join_date) VALUES
('Robinsons Corp', 'Manila', '2019-01-01'),
('SM Trading', 'Quezon City', '2020-05-12'),
('Ayala Ventures', 'Makati', '2018-08-23'),
('Cebu Traders', 'Cebu City', '2021-11-02'),
('Davao Supply Co', 'Davao City', '2022-04-17');

INSERT INTO products (product_name, category, unit_price, stock_qty) VALUES
('Laptop', 'Electronics', 45000, 30),
('Wireless Mouse', 'Electronics', 500, 200),
('Office Chair', 'Furniture', 3500, 50),
('Standing Desk', 'Furniture', 8000, 20),
('Printer', 'Electronics', 6500, 15),
('Notebook Pack', 'Supplies', 150, 500),
('Ballpen Box', 'Supplies', 100, 800);

INSERT INTO orders (customer_id, emp_id, order_date, status) VALUES
(1, 3, '2024-01-10', 'COMPLETED'),
(2, 3, '2024-01-15', 'COMPLETED'),
(1, 4, '2024-02-01', 'COMPLETED'),
(3, 4, '2024-02-10', 'PENDING'),
(4, 3, '2024-03-05', 'COMPLETED'),
(5, 4, '2024-03-20', 'CANCELLED'),
(2, 3, '2024-04-01', 'COMPLETED'),
(3, 4, '2024-04-12', 'PENDING');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 2, 45000),
(1, 2, 5, 500),
(2, 3, 4, 3500),
(3, 5, 1, 6500),
(3, 6, 10, 150),
(4, 1, 1, 45000),
(5, 4, 3, 8000),
(5, 2, 10, 500),
(6, 7, 20, 100),
(7, 1, 1, 45000),
(7, 3, 2, 3500),
(8, 6, 15, 150);
```

Verify it loaded:
```sql
SELECT * FROM departments;
SELECT * FROM employees;
```

---

## 1. Advanced JOINs

**Concept:** A JOIN combines rows from two or more tables based on a related column. `INNER JOIN` keeps only rows that match on both sides. `LEFT JOIN` keeps every row from the left table and fills in `NULL` where there's no match on the right (`RIGHT JOIN` is the mirror image). `FULL OUTER JOIN` keeps everything from both sides, matched or not. A `SELF JOIN` joins a table to itself — useful for hierarchical data like an employee-to-manager relationship. `CROSS JOIN` pairs every row of one table with every row of another (a Cartesian product), so it should be used deliberately, not by accident.

Covers INNER, LEFT/RIGHT OUTER, FULL OUTER, CROSS, and self joins.

```sql
-- INNER JOIN: employees with their department name
SELECT e.first_name, e.last_name, d.dept_name
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id;

-- LEFT JOIN: all customers, even those with no orders
SELECT c.customer_name, o.order_id, o.order_date
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id;

-- RIGHT JOIN: all orders, even if customer record were missing (flip of above)
SELECT o.order_id, c.customer_name
FROM customers c
RIGHT JOIN orders o ON c.customer_id = o.customer_id;

-- FULL OUTER JOIN: every department and every employee, matched or not
SELECT d.dept_name, e.first_name
FROM departments d
FULL OUTER JOIN employees e ON d.dept_id = e.dept_id;

-- SELF JOIN: employee-manager relationship
SELECT emp.first_name AS employee, mgr.first_name AS manager
FROM employees emp
LEFT JOIN employees mgr ON emp.manager_id = mgr.emp_id;

-- CROSS JOIN: every product paired with every customer (Cartesian product) - use sparingly
SELECT c.customer_name, p.product_name
FROM customers c
CROSS JOIN products p
LIMIT 10;

-- Multi-table JOIN: order details report
SELECT o.order_id, c.customer_name, p.product_name, oi.quantity, oi.unit_price,
       (oi.quantity * oi.unit_price) AS line_total
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
ORDER BY o.order_id;
```

**Discussion points:** difference between INNER (matched rows only) vs OUTER (preserves one/both sides with NULLs); why self-joins need aliases; why CROSS JOIN explodes row counts.

---

## 2. Subqueries and Correlated Subqueries

**Concept:** A subquery is a query nested inside another query, used to feed a value, a list, or a derived table into the outer query. A regular subquery runs once, independently of the outer query. A **correlated** subquery references a column from the outer query, so it conceptually re-evaluates once per outer row — this is what lets you compare each row to a value calculated specifically for its own group (e.g., "employees who earn more than *their own* department's average").

```sql
-- Scalar subquery: employees earning above the company average
SELECT first_name, last_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);

-- Subquery in FROM (derived table): department average salaries
SELECT dept_id, avg_salary
FROM (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
) AS dept_avg
WHERE avg_salary > 45000;

-- IN subquery: customers who have placed at least one order
SELECT customer_name
FROM customers
WHERE customer_id IN (SELECT DISTINCT customer_id FROM orders);

-- NOT IN / NOT EXISTS: customers with NO orders
SELECT customer_name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
);

-- CORRELATED subquery: employees earning more than their own department's average
SELECT e.first_name, e.last_name, e.salary, e.dept_id
FROM employees e
WHERE e.salary > (
    SELECT AVG(e2.salary)
    FROM employees e2
    WHERE e2.dept_id = e.dept_id   -- references outer query = correlated
);

-- Correlated EXISTS: departments that have at least one employee hired after 2020
SELECT dept_name
FROM departments d
WHERE EXISTS (
    SELECT 1 FROM employees e
    WHERE e.dept_id = d.dept_id AND e.hire_date > '2020-01-01'
);
```

**Discussion point:** a correlated subquery re-runs once *per outer row* because it references a column from the outer query — contrast with a plain subquery that runs once.

---

## 3. Common Table Expressions (CTEs)

**Concept:** A CTE, written with `WITH ... AS (...)`, is a named, temporary result set that exists only for the duration of one query. It makes complex queries readable by breaking them into logical, sequential steps instead of nesting nested subqueries inside each other. A **recursive CTE** (`WITH RECURSIVE`) can reference itself, which is exactly what's needed for hierarchical or graph-like data — such as walking up or down an org chart of employees and managers.

```sql
-- Basic CTE: simplify a multi-step calculation
WITH dept_totals AS (
    SELECT dept_id, SUM(salary) AS total_salary
    FROM employees
    GROUP BY dept_id
)
SELECT d.dept_name, dt.total_salary
FROM departments d
JOIN dept_totals dt ON d.dept_id = dt.dept_id;

-- Multiple CTEs chained together
WITH order_totals AS (
    SELECT order_id, SUM(quantity * unit_price) AS order_total
    FROM order_items
    GROUP BY order_id
),
customer_totals AS (
    SELECT o.customer_id, SUM(ot.order_total) AS lifetime_value
    FROM orders o
    JOIN order_totals ot ON o.order_id = ot.order_id
    GROUP BY o.customer_id
)
SELECT c.customer_name, ct.lifetime_value
FROM customers c
JOIN customer_totals ct ON c.customer_id = ct.customer_id
ORDER BY ct.lifetime_value DESC;

-- RECURSIVE CTE: build the employee -> manager org chart
WITH RECURSIVE org_chart AS (
    -- anchor member: top-level managers (no manager)
    SELECT emp_id, first_name, last_name, manager_id, 1 AS level
    FROM employees
    WHERE manager_id IS NULL

    UNION ALL

    -- recursive member: employees whose manager is already in org_chart
    SELECT e.emp_id, e.first_name, e.last_name, e.manager_id, oc.level + 1
    FROM employees e
    JOIN org_chart oc ON e.manager_id = oc.emp_id
)
SELECT * FROM org_chart ORDER BY level, emp_id;
```

**Discussion point:** recursive CTEs need an *anchor* (base case) and a *recursive* member joined with `UNION ALL`; PostgreSQL stops when the recursive member returns no new rows.

---

## 4. Set Operations

**Concept:** Set operations combine the *results* of two separate SELECT statements, rather than joining tables on a key. `UNION` merges two result sets and removes duplicates; `UNION ALL` merges without removing duplicates (and is faster, since it skips the dedup step). `INTERSECT` returns only rows present in both result sets. `EXCEPT` returns rows from the first result set that do **not** appear in the second. Both sides of a set operation must have the same number of columns with compatible data types.

```sql
-- UNION: combine two distinct lists (duplicates removed)
SELECT first_name AS name FROM employees
UNION
SELECT customer_name FROM customers;

-- UNION ALL: keep duplicates (faster, no dedup step)
SELECT city FROM customers
UNION ALL
SELECT dept_name FROM departments;

-- INTERSECT: cities that appear in both customers' cities and... (demo with two employee subsets)
SELECT dept_id FROM employees WHERE salary > 50000
INTERSECT
SELECT dept_id FROM employees WHERE hire_date < '2020-01-01';

-- EXCEPT: departments that have NO employees earning over 50000
SELECT dept_id FROM departments
EXCEPT
SELECT dept_id FROM employees WHERE salary > 50000;
```

**Discussion point:** all set operations require the same number of columns with compatible types on both sides.

---

## 5. Advanced Aggregation

**Concept:** Beyond a basic `GROUP BY`, PostgreSQL supports several ways to summarize data at multiple levels in a single query. `HAVING` filters *groups* after aggregation (as opposed to `WHERE`, which filters rows before aggregation). `ROLLUP` produces subtotals along a hierarchy plus a grand total. `CUBE` produces subtotals for every possible combination of the grouping columns. `GROUPING SETS` lets you specify exactly which combinations of groupings you want, without computing the full cube. The `FILTER` clause lets one aggregate function count/sum only rows matching a condition, without needing a separate subquery per condition.

```sql
-- GROUP BY with HAVING
SELECT dept_id, COUNT(*) AS emp_count, AVG(salary) AS avg_salary
FROM employees
GROUP BY dept_id
HAVING COUNT(*) > 1;

-- GROUPING SETS: multiple grouping levels in one query
SELECT dept_id, EXTRACT(YEAR FROM hire_date) AS hire_year, COUNT(*)
FROM employees
GROUP BY GROUPING SETS ((dept_id), (hire_year), ())
ORDER BY dept_id;

-- ROLLUP: hierarchical subtotals + grand total
SELECT dept_id, COUNT(*) AS emp_count, SUM(salary) AS total_salary
FROM employees
GROUP BY ROLLUP (dept_id)
ORDER BY dept_id;

-- CUBE: all possible combinations of grouping columns
SELECT dept_id, EXTRACT(YEAR FROM hire_date) AS hire_year, COUNT(*)
FROM employees
GROUP BY CUBE (dept_id, hire_year);

-- FILTER clause: conditional aggregation
SELECT dept_id,
       COUNT(*) FILTER (WHERE salary > 50000) AS high_earners,
       COUNT(*) FILTER (WHERE salary <= 50000) AS others
FROM employees
GROUP BY dept_id;
```

**Discussion point:** ROLLUP produces subtotals along a hierarchy (dept → grand total); CUBE produces every combination; GROUPING SETS lets you pick exactly which combinations you want.

---

## 6. Window Functions

**Concept:** A window function performs a calculation across a set of related rows (a "window") *without collapsing them into a single output row*, unlike `GROUP BY`. `OVER (PARTITION BY ... ORDER BY ...)` defines the window: `PARTITION BY` splits rows into groups (like a mini GROUP BY), and `ORDER BY` inside the `OVER()` clause defines the sequence used for ranking or running calculations. `ROW_NUMBER`, `RANK`, and `DENSE_RANK` assign positions within a partition; `LAG`/`LEAD` look at a previous/next row's value; `NTILE` buckets rows into equal groups; and aggregate functions like `SUM()` can be used as window functions too, to get running totals or percentage-of-group figures.

```sql
-- ROW_NUMBER, RANK, DENSE_RANK: rank employees by salary within department
SELECT first_name, dept_id, salary,
       ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS row_num,
       RANK()       OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS dense_rnk
FROM employees;

-- Running total of order values by date
SELECT o.order_id, o.order_date,
       SUM(oi.quantity * oi.unit_price) OVER (ORDER BY o.order_date) AS running_total
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, o.order_date, oi.quantity, oi.unit_price
ORDER BY o.order_date;

-- LAG / LEAD: compare each employee's salary to the next-highest paid peer
SELECT first_name, dept_id, salary,
       LAG(salary)  OVER (PARTITION BY dept_id ORDER BY salary) AS prev_salary,
       LEAD(salary) OVER (PARTITION BY dept_id ORDER BY salary) AS next_salary
FROM employees;

-- NTILE: split employees into 4 salary quartile buckets
SELECT first_name, salary, NTILE(4) OVER (ORDER BY salary) AS quartile
FROM employees;

-- Aggregate window function: % of department salary budget each employee represents
SELECT first_name, dept_id, salary,
       ROUND(salary / SUM(salary) OVER (PARTITION BY dept_id) * 100, 2) AS pct_of_dept
FROM employees;
```

**Discussion point:** window functions don't collapse rows like GROUP BY — every original row is kept, with the calculation added alongside it. `PARTITION BY` = grouping; `ORDER BY` inside `OVER()` = the row sequence used for ranking/running calcs.

---

## 6.1 CASE Expressions and IF Conditionals

**Concept:** These are two different tools that are easy to mix up. `CASE` is a SQL **expression** — it works inside a `SELECT`, `WHERE`, `ORDER BY`, or anywhere a value is expected, and it just returns a value based on conditions. `IF ... THEN ... ELSE ... END IF` is a procedural **control-flow statement** — it only works inside `plpgsql` code (functions, procedures, `DO` blocks) and it decides which block of statements to *execute*, not which value to return. In short: use `CASE` when you're shaping query output; use `IF` when you're branching program logic.

```sql
-- Simple CASE: categorize salary into bands, directly in a SELECT
SELECT first_name, salary,
       CASE
           WHEN salary >= 80000 THEN 'Executive'
           WHEN salary >= 50000 THEN 'Senior'
           WHEN salary >= 40000 THEN 'Mid'
           ELSE 'Junior'
       END AS salary_band
FROM employees;

-- CASE used inside an aggregate (a common "pivot-style" pattern)
SELECT dept_id,
       SUM(CASE WHEN salary >= 50000 THEN 1 ELSE 0 END) AS high_earners,
       SUM(CASE WHEN salary < 50000 THEN 1 ELSE 0 END) AS low_earners
FROM employees
GROUP BY dept_id;

-- CASE in ORDER BY: put PENDING orders first, then COMPLETED, then CANCELLED
SELECT order_id, status
FROM orders
ORDER BY CASE status
             WHEN 'PENDING' THEN 1
             WHEN 'COMPLETED' THEN 2
             WHEN 'CANCELLED' THEN 3
         END;

-- Simple form of CASE (compares one expression against values)
SELECT product_name,
       CASE category
           WHEN 'Electronics' THEN 'Tech Item'
           WHEN 'Furniture' THEN 'Office Item'
           ELSE 'General Supply'
       END AS category_label
FROM products;

-- IF / ELSIF / ELSE inside a PL/pgSQL function: branching program logic
CREATE OR REPLACE FUNCTION classify_employee(p_salary NUMERIC)
RETURNS TEXT AS $$
BEGIN
    IF p_salary >= 80000 THEN
        RETURN 'Executive';
    ELSIF p_salary >= 50000 THEN
        RETURN 'Senior';
    ELSIF p_salary >= 40000 THEN
        RETURN 'Mid';
    ELSE
        RETURN 'Junior';
    END IF;
END;
$$ LANGUAGE plpgsql;

SELECT first_name, salary, classify_employee(salary) AS band
FROM employees;

-- IF used to control which action a procedure takes (not just what value to return)
CREATE OR REPLACE PROCEDURE update_order_status(p_order_id INT)
LANGUAGE plpgsql
AS $$
DECLARE
    v_total_qty INT;
BEGIN
    SELECT SUM(quantity) INTO v_total_qty FROM order_items WHERE order_id = p_order_id;

    IF v_total_qty IS NULL THEN
        RAISE NOTICE 'Order % has no items yet', p_order_id;
    ELSIF v_total_qty > 50 THEN
        UPDATE orders SET status = 'BULK-REVIEW' WHERE order_id = p_order_id;
    ELSE
        UPDATE orders SET status = 'COMPLETED' WHERE order_id = p_order_id;
    END IF;
END;
$$;

CALL update_order_status(1);
SELECT * FROM orders WHERE order_id = 1;
```

**Discussion point:** a common student mistake is trying to use `IF` directly inside a plain `SELECT` statement — that only works in `plpgsql` code. Conversely, `CASE` cannot execute a statement like an `UPDATE` or `RAISE` — it can only produce a value. Pairing this section right after window functions is deliberate: `CASE` is often combined with aggregation (as shown above) to do "pivot-style" reporting.

---

## 7. Views

**Concept:** A view is a saved SELECT query that behaves like a virtual table. It doesn't store data itself — every time you query the view, PostgreSQL re-runs the underlying query against the live tables. Views are useful for hiding complexity (naming a frequently-used join once), enforcing a consistent way of looking at data, and restricting which columns/rows certain users can see. Simple, single-table views can be directly `UPDATE`d/`INSERT`ed into; views built on joins or aggregates generally cannot, unless supported by `INSTEAD OF` triggers.

```sql
-- Simple view: reusable "order summary" query
CREATE VIEW order_summary AS
SELECT o.order_id, c.customer_name, o.order_date, o.status,
       SUM(oi.quantity * oi.unit_price) AS order_total
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, c.customer_name, o.order_date, o.status;

-- Use it like a table
SELECT * FROM order_summary WHERE status = 'COMPLETED';

-- Updatable view example (simple, single-table, no aggregation)
CREATE VIEW active_employees AS
SELECT emp_id, first_name, last_name, dept_id, salary
FROM employees
WHERE salary > 0;

UPDATE active_employees SET salary = salary * 1.05 WHERE emp_id = 3;

-- Replace a view's definition
CREATE OR REPLACE VIEW order_summary AS
SELECT o.order_id, c.customer_name, o.order_date, o.status,
       SUM(oi.quantity * oi.unit_price) AS order_total,
       COUNT(oi.order_item_id) AS item_count
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, c.customer_name, o.order_date, o.status;

DROP VIEW IF EXISTS active_employees;
```

**Discussion point:** a plain view stores only the *query*, not the data — it re-executes every time it's selected from. Views involving joins/aggregates are usually **not** directly updatable (would need an `INSTEAD OF` trigger, or `WITH CHECK OPTION` for simple filtered views).

---

## 8. Materialized Views (Introductory)

**Concept:** Unlike a regular view, a materialized view physically **stores** the result of its query on disk, like a snapshot. Reading from it is fast because PostgreSQL doesn't have to recompute anything — but that also means the data goes stale as soon as the underlying tables change, until you explicitly run `REFRESH MATERIALIZED VIEW`. This trade-off (speed vs. freshness) makes materialized views a good fit for expensive reports or dashboards that don't need to reflect every change instantly.

```sql
-- Materialized view: physically stores the result, must be refreshed manually
CREATE MATERIALIZED VIEW mv_customer_sales AS
SELECT c.customer_id, c.customer_name, SUM(oi.quantity * oi.unit_price) AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY c.customer_id, c.customer_name;

SELECT * FROM mv_customer_sales ORDER BY total_spent DESC;

-- Data changes underneath do NOT auto-update the materialized view
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (2, 2, 3, 500);

-- Must refresh manually:
REFRESH MATERIALIZED VIEW mv_customer_sales;

-- Optional: CONCURRENTLY refresh (requires a unique index, allows reads during refresh)
CREATE UNIQUE INDEX idx_mv_customer_sales_id ON mv_customer_sales (customer_id);
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_customer_sales;
```

**Discussion point:** regular view = always live but recomputed every query (good for small/simple queries); materialized view = fast to read (precomputed) but can go stale until refreshed — good for heavy reports/dashboards.

---

## 9. User-Defined Functions (UDFs)

**Concept:** A user-defined function packages reusable logic — a calculation, a lookup, or a whole query — behind a name that can be called from inside SQL statements, just like a built-in function (`SUM()`, `NOW()`, etc.). Functions written in `plpgsql` (PostgreSQL's procedural language) can declare variables, run conditional logic, and query tables internally. A function always returns something: a single value (scalar), or, with `RETURNS TABLE`, a whole result set that can be queried like a table.

```sql
-- Simple scalar function: compute annual salary
CREATE OR REPLACE FUNCTION get_annual_salary(monthly_salary NUMERIC)
RETURNS NUMERIC AS $$
BEGIN
    RETURN monthly_salary * 12;
END;
$$ LANGUAGE plpgsql;

SELECT first_name, salary, get_annual_salary(salary) AS annual_salary
FROM employees;

-- Function that queries a table and returns a computed value
CREATE OR REPLACE FUNCTION get_dept_headcount(p_dept_id INT)
RETURNS INT AS $$
DECLARE
    v_count INT;
BEGIN
    SELECT COUNT(*) INTO v_count FROM employees WHERE dept_id = p_dept_id;
    RETURN v_count;
END;
$$ LANGUAGE plpgsql;

SELECT dept_name, get_dept_headcount(dept_id) AS headcount FROM departments;

-- Table-valued function: returns a set of rows
CREATE OR REPLACE FUNCTION get_employees_by_dept(p_dept_id INT)
RETURNS TABLE (emp_id INT, full_name TEXT, salary NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT e.emp_id, e.first_name || ' ' || e.last_name, e.salary
    FROM employees e
    WHERE e.dept_id = p_dept_id;
END;
$$ LANGUAGE plpgsql;

SELECT * FROM get_employees_by_dept(2);
```

**Discussion point:** functions always **return a value** (scalar, table, or void) and can be used inside `SELECT`; PostgreSQL's default procedural language is `plpgsql`.

---

## 10. Stored Procedures (Parameters and Return Values)

**Concept:** A stored procedure is similar to a function but is meant to *perform an action* rather than return a value to be used in a query — it's invoked with `CALL`, not embedded inside a `SELECT`. Procedures accept `IN` parameters (input), `OUT` parameters (a way to return a result back to the caller), and `INOUT` parameters (both). Critically, procedures (unlike functions) can contain their own `COMMIT`/`ROLLBACK` statements, which makes them suited for multi-step business processes such as "place an order" or "process a payment."

```sql
-- Basic procedure with IN parameters: give a raise
CREATE OR REPLACE PROCEDURE give_raise(p_emp_id INT, p_percent NUMERIC)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE employees
    SET salary = salary + (salary * p_percent / 100)
    WHERE emp_id = p_emp_id;

    RAISE NOTICE 'Employee % salary updated', p_emp_id;
END;
$$;

CALL give_raise(5, 10);   -- give employee #5 a 10% raise

-- Procedure with an OUT parameter (a "return value")
CREATE OR REPLACE PROCEDURE place_order(
    p_customer_id INT,
    p_emp_id INT,
    OUT new_order_id INT
)
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO orders (customer_id, emp_id, order_date, status)
    VALUES (p_customer_id, p_emp_id, CURRENT_DATE, 'PENDING')
    RETURNING order_id INTO new_order_id;
END;
$$;

CALL place_order(1, 3, NULL);  -- PostgreSQL displays the OUT value in the result
```

**Discussion point:** functions vs procedures — a **procedure** is invoked with `CALL`, can run transaction control (`COMMIT`/`ROLLBACK`) inside it, and doesn't have to return a value; a **function** is invoked inside a query/expression and always returns something.

---

## 11. Transactions, COMMIT and ROLLBACK

**Concept:** A transaction groups multiple statements into a single all-or-nothing unit of work, following the **ACID** properties (Atomicity, Consistency, Isolation, Durability). `BEGIN` starts a transaction; `COMMIT` makes all changes inside it permanent; `ROLLBACK` undoes everything since `BEGIN` as if it never happened. This matters anywhere multiple related changes must succeed or fail together — e.g., deducting stock *and* creating an order should never happen only halfway. `SAVEPOINT` adds a checkpoint inside a longer transaction, so you can undo just part of the work without discarding everything.

```sql
-- Basic transaction block
BEGIN;

UPDATE products SET stock_qty = stock_qty - 2 WHERE product_id = 1;
INSERT INTO orders (customer_id, emp_id, status) VALUES (2, 4, 'PENDING');

-- check things look right, then finalize
COMMIT;

-- Rollback example: undo everything since BEGIN
BEGIN;

UPDATE employees SET salary = salary * 2 WHERE dept_id = 2;  -- oops, mistake
SELECT * FROM employees WHERE dept_id = 2;                    -- notice the error

ROLLBACK;   -- nothing was actually saved

-- SAVEPOINT: partial rollback within a larger transaction
BEGIN;

UPDATE departments SET budget = budget + 10000 WHERE dept_id = 1;
SAVEPOINT before_risky_update;

UPDATE departments SET budget = budget - 999999 WHERE dept_id = 2;  -- mistake
ROLLBACK TO SAVEPOINT before_risky_update;  -- undo just this part

COMMIT;  -- the dept_id = 1 update is kept
```

**Discussion point:** transactions guarantee **ACID** behavior; `ROLLBACK TO SAVEPOINT` lets you undo part of a transaction without losing everything already done.

---

## 12. Exception Handling

**Concept:** PL/pgSQL lets a function or procedure catch and respond to errors instead of letting them crash the whole operation, using a `BEGIN ... EXCEPTION WHEN <condition> THEN ... END` block. Common conditions include `division_by_zero`, `no_data_found`, and `unique_violation`, or the generic `OTHERS` to catch anything unhandled. `RAISE EXCEPTION` throws a custom error (halting execution unless it's caught further up), while `RAISE NOTICE` or `RAISE WARNING` just prints an informational message without stopping anything.

```sql
CREATE OR REPLACE FUNCTION safe_divide(a NUMERIC, b NUMERIC)
RETURNS NUMERIC AS $$
BEGIN
    RETURN a / b;
EXCEPTION
    WHEN division_by_zero THEN
        RAISE NOTICE 'Cannot divide by zero, returning NULL';
        RETURN NULL;
END;
$$ LANGUAGE plpgsql;

SELECT safe_divide(10, 0);
SELECT safe_divide(10, 2);

-- Exception handling in a procedure with a custom message
CREATE OR REPLACE PROCEDURE deduct_stock(p_product_id INT, p_qty INT)
LANGUAGE plpgsql
AS $$
DECLARE
    v_current_stock INT;
BEGIN
    SELECT stock_qty INTO v_current_stock FROM products WHERE product_id = p_product_id;

    IF v_current_stock < p_qty THEN
        RAISE EXCEPTION 'Insufficient stock: only % left', v_current_stock;
    END IF;

    UPDATE products SET stock_qty = stock_qty - p_qty WHERE product_id = p_product_id;

EXCEPTION
    WHEN no_data_found THEN
        RAISE NOTICE 'Product % does not exist', p_product_id;
END;
$$;

CALL deduct_stock(1, 5);
CALL deduct_stock(1, 9999);  -- triggers the custom RAISE EXCEPTION
```

**Discussion point:** `EXCEPTION WHEN <condition> THEN ...` catches specific error types; `RAISE EXCEPTION` throws a custom error and aborts (unless caught); `RAISE NOTICE`/`WARNING` just prints a message without stopping execution.

---

## 13. Triggers and Trigger Functions

**Concept:** A trigger automatically runs a function whenever a specified event (`INSERT`, `UPDATE`, `DELETE`) happens on a table — no explicit call needed. In PostgreSQL, you write the logic as a **trigger function** (returning type `TRIGGER`) and then attach it to a table with `CREATE TRIGGER`. `BEFORE` triggers run before the change is applied and can inspect/modify the incoming row (via `NEW`) or reject it entirely (by raising an exception); `AFTER` triggers run once the change has already happened, and are typically used for side effects like logging to an audit table. `OLD` and `NEW` give access to the row's previous and new values in row-level triggers.

```sql
-- Trigger function: log every salary update into audit_log
CREATE OR REPLACE FUNCTION log_salary_change()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.salary <> OLD.salary THEN
        INSERT INTO audit_log (table_name, action, row_id, details)
        VALUES ('employees', 'UPDATE', OLD.emp_id,
                'Salary changed from ' || OLD.salary || ' to ' || NEW.salary);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_salary_audit
AFTER UPDATE ON employees
FOR EACH ROW
EXECUTE FUNCTION log_salary_change();

-- Test it
UPDATE employees SET salary = 60000 WHERE emp_id = 3;
SELECT * FROM audit_log;

-- BEFORE INSERT trigger: auto-validate stock before an order_item is inserted
CREATE OR REPLACE FUNCTION check_stock_before_order()
RETURNS TRIGGER AS $$
DECLARE
    v_stock INT;
BEGIN
    SELECT stock_qty INTO v_stock FROM products WHERE product_id = NEW.product_id;
    IF v_stock < NEW.quantity THEN
        RAISE EXCEPTION 'Not enough stock for product %', NEW.product_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_check_stock
BEFORE INSERT ON order_items
FOR EACH ROW
EXECUTE FUNCTION check_stock_before_order();

-- This should fail (product 1 has 30 in stock, minus earlier deductions)
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (4, 1, 99999, 45000);

DROP TRIGGER trg_check_stock ON order_items;
```

**Discussion point:** `BEFORE` triggers can modify/reject the incoming row (`NEW`); `AFTER` triggers react once the change is committed to the table; `OLD`/`NEW` are only available inside row-level triggers, not statement-level.

---

## 14. Cursors (Introductory)

**Concept:** A cursor lets procedural code (inside `plpgsql`) step through a query's result set one row at a time — `OPEN` starts it, `FETCH` pulls the next row into variables, and `CLOSE` releases it. This is useful when the logic for each row genuinely needs to branch or accumulate state in a way that's awkward to express as a single set-based SQL statement (e.g., applying different bonus rules per employee). In practice, cursors are used sparingly in PostgreSQL — set-based operations (JOINs, window functions, CASE expressions) are almost always faster and simpler, so cursors are best understood as a bridge concept before students move fully into set-based thinking.

```sql
-- Cursor inside a PL/pgSQL block: loop through employees one at a time
DO $$
DECLARE
    emp_cursor CURSOR FOR SELECT emp_id, first_name, salary FROM employees ORDER BY emp_id;
    v_emp_id INT;
    v_name   VARCHAR;
    v_salary NUMERIC;
BEGIN
    OPEN emp_cursor;
    LOOP
        FETCH emp_cursor INTO v_emp_id, v_name, v_salary;
        EXIT WHEN NOT FOUND;

        RAISE NOTICE 'Employee: % (%) - Salary: %', v_name, v_emp_id, v_salary;
    END LOOP;
    CLOSE emp_cursor;
END $$;

-- Cursor used to apply conditional logic per row (bonus calculation demo)
DO $$
DECLARE
    emp_cursor CURSOR FOR SELECT emp_id, salary FROM employees;
    v_emp_id INT;
    v_salary NUMERIC;
    v_bonus  NUMERIC;
BEGIN
    OPEN emp_cursor;
    LOOP
        FETCH emp_cursor INTO v_emp_id, v_salary;
        EXIT WHEN NOT FOUND;

        IF v_salary > 50000 THEN
            v_bonus := v_salary * 0.10;
        ELSE
            v_bonus := v_salary * 0.05;
        END IF;

        RAISE NOTICE 'Emp % gets bonus of %', v_emp_id, v_bonus;
    END LOOP;
    CLOSE emp_cursor;
END $$;
```

**Discussion point:** cursors process result sets row-by-row instead of set-based — useful conceptually to teach, but in real PostgreSQL work, set-based SQL (JOINs, window functions) is almost always preferred for performance. Cursors matter most for procedural, per-row logic that can't be expressed as one query.

---

## 15. Why PostgreSQL Instead of MySQL Workbench for This Topic List

Every single concept above runs natively and cleanly in PostgreSQL. Several of them are either missing, limited, or awkward in MySQL — which matters a lot for a simulation built specifically around "advanced SQL and database programmability."

| Concept | PostgreSQL | MySQL / MySQL Workbench |
|---|---|---|
| Window functions | Full support since v9.4; rich (NTILE, FILTER, frame clauses) | Supported only from MySQL 8.0+; fewer extras |
| CTEs (incl. recursive) | Full support, mature | `WITH RECURSIVE` only from MySQL 8.0+ |
| `GROUPING SETS`, `CUBE`, `ROLLUP` | All three supported | Only `ROLLUP` is supported; no `CUBE` or `GROUPING SETS` |
| Materialized views | Native `CREATE MATERIALIZED VIEW` + `REFRESH` | **Not supported at all** — must be faked with a regular table and manual triggers/events |
| Stored procedures vs. functions | Clear split: procedures (`CALL`, can `COMMIT`/`ROLLBACK` internally) vs. functions (return values, usable in `SELECT`) | Historically blurred the two; transaction control inside routines is more limited |
| Set operations | `UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT` all native | `INTERSECT` and `EXCEPT` only added in MySQL 8.0.31 (very recent); many student installs still lack them |
| Triggers | `BEFORE`/`AFTER` for `INSERT`/`UPDATE`/`DELETE`, full `OLD`/`NEW` access, can raise custom exceptions | Supported, but only one trigger per table/event/timing in older versions; less flexible exception raising |
| Procedural language | `plpgsql` — a full procedural language with rich exception handling (`EXCEPTION WHEN ... THEN`), custom conditions, `RAISE` levels | MySQL's procedural SQL is comparatively limited; error/condition handling (`DECLARE HANDLER`) is clunkier to teach |
| Data integrity / standards compliance | Very strict adherence to the SQL standard, strong constraint enforcement by default | Historically more permissive by default (e.g., silently truncating/coercing invalid data unless strict mode is explicitly turned on) |
| Cost | Free, fully open-source, no separate "Workbench" needed — psql/pgAdmin ship with it | Free too, but Workbench is a separate GUI layer with its own quirks |

**In short:** the topic list in this simulation — especially materialized views, `GROUPING SETS`/`CUBE`, full recursive CTEs, and clean function-vs-procedure semantics — maps almost one-to-one onto PostgreSQL's actual feature set. Several of these either don't exist in MySQL at all (materialized views, `CUBE`) or were only added in very recent MySQL versions, meaning students on slightly older MySQL Workbench installs could hit errors that have nothing to do with their SQL logic. PostgreSQL lets the whole outline run exactly as written, on one consistent engine, which is exactly what you want in a live classroom simulation where debugging "is this a syntax issue or a database-support issue" wastes valuable class time.

---

## 16. Suggested Flow for a Classroom Simulation

1. Run Section 0 to build the shared database.
2. Sections 1–6 (JOINs → Window Functions): pure querying, safe to run repeatedly, good for live "guess the output" exercises.
3. Sections 7–8 (Views/Materialized Views): show the live-vs-cached distinction with a visible `INSERT` + `REFRESH`.
4. Sections 9–11 (Functions/Procedures/Transactions): have students write one new function/procedure themselves using the same schema (e.g., `apply_discount(order_id, pct)`).
5. Sections 12–14 (Exceptions/Triggers/Cursors): demonstrate failure cases live (e.g., insufficient stock) so students see exception handling and triggers actually firing, then inspect `audit_log`.

Each section is self-contained and can be copy-pasted directly into `psql` or pgAdmin's query tool.
