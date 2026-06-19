#!/usr/bin/env python3
import csv
import random
from pathlib import Path

random.seed(42)

# Create environment/data/ if missing
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

questions = [
    "Find all customers who placed orders in 2023",
    "What is the total revenue by product category?",
    "List employees hired after January 1 2020",
    "Show the top 5 products by sales volume",
    "Which departments have more than 10 employees?",
    "Get the average order value per customer",
    "Find orders that were shipped late",
    "List all suppliers from Germany",
    "What is the monthly sales trend for this year?",
    "Find customers who have never placed an order",
    "Show products with stock below reorder level",
    "Calculate the profit margin for each product",
    "List all active promotions and their discount rates",
    "Find the most popular product in each category",
    "Show employee performance metrics for Q4",
    "Get all invoices overdue by more than 30 days",
    "Find duplicate customer records by email",
    "List orders with more than 5 line items",
    "Show the top 10 customers by lifetime value",
    "Find products that have never been ordered",
    "What is the average delivery time by region?",
    "List all managers and their direct reports",
    "Show monthly new customer acquisition counts",
    "Find orders cancelled within 24 hours of placement",
    "Get the total discount given per sales rep",
]

sqls = [
    "SELECT * FROM customers c JOIN orders o ON c.id = o.customer_id WHERE YEAR(o.order_date) = 2023",
    "SELECT category, SUM(price * quantity) AS revenue FROM products p JOIN order_items oi ON p.id = oi.product_id GROUP BY category",
    "SELECT * FROM employees WHERE hire_date > '2020-01-01'",
    "SELECT product_id, SUM(quantity) AS total FROM order_items GROUP BY product_id ORDER BY total DESC LIMIT 5",
    "SELECT department_id, COUNT(*) AS cnt FROM employees GROUP BY department_id HAVING cnt > 10",
    "SELECT customer_id, AVG(total_amount) AS avg_order FROM orders GROUP BY customer_id",
    "SELECT * FROM orders WHERE shipped_date > expected_date",
    "SELECT * FROM suppliers WHERE country = 'Germany'",
    "SELECT MONTH(order_date) AS month, SUM(total_amount) AS sales FROM orders WHERE YEAR(order_date) = YEAR(CURDATE()) GROUP BY month",
    "SELECT * FROM customers WHERE id NOT IN (SELECT DISTINCT customer_id FROM orders)",
    "SELECT * FROM products WHERE stock_quantity < reorder_level",
    "SELECT product_id, (selling_price - cost_price) / selling_price * 100 AS margin FROM products",
    "SELECT * FROM promotions WHERE is_active = 1",
    "SELECT category, product_id, COUNT(*) AS orders FROM order_items oi JOIN products p ON oi.product_id = p.id GROUP BY category, product_id",
    "SELECT employee_id, SUM(sales_amount) AS total FROM sales WHERE quarter = 4 GROUP BY employee_id",
    "SELECT * FROM invoices WHERE due_date < DATE_SUB(CURDATE(), INTERVAL 30 DAY) AND status != 'paid'",
    "SELECT email, COUNT(*) AS cnt FROM customers GROUP BY email HAVING cnt > 1",
    "SELECT order_id, COUNT(*) AS items FROM order_items GROUP BY order_id HAVING items > 5",
    "SELECT customer_id, SUM(total_amount) AS ltv FROM orders GROUP BY customer_id ORDER BY ltv DESC LIMIT 10",
    "SELECT * FROM products WHERE id NOT IN (SELECT DISTINCT product_id FROM order_items)",
    "SELECT region, AVG(DATEDIFF(delivered_date, order_date)) AS avg_days FROM orders GROUP BY region",
    "SELECT m.name AS manager, e.name AS report FROM employees e JOIN employees m ON e.manager_id = m.id",
    "SELECT MONTH(created_at) AS month, COUNT(*) AS new_customers FROM customers GROUP BY month",
    "SELECT * FROM orders WHERE status = 'cancelled' AND TIMESTAMPDIFF(HOUR, order_date, cancelled_date) <= 24",
    "SELECT sales_rep_id, SUM(discount_amount) AS total_discount FROM orders GROUP BY sales_rep_id",
]

rows = []
for i, (q, s) in enumerate(zip(questions, sqls)):
    split = "train" if random.random() < 0.8 else "val"
    rows.append({"id": i + 1, "question": q, "sql": s, "split": split})

# Ensure at least 3 val rows for meaningful tests
val_count = sum(1 for r in rows if r["split"] == "val")
if val_count < 3:
    for r in rows:
        if r["split"] == "train" and val_count < 3:
            r["split"] = "val"
            val_count += 1

with open("environment/data/queries.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "question", "sql", "split"])
    writer.writeheader()
    writer.writerows(rows)

train_count = sum(1 for r in rows if r["split"] == "train")
val_count = sum(1 for r in rows if r["split"] == "val")
print(f"Created queries.csv with {len(rows)} rows ({train_count} train, {val_count} val)")
