-- Aurelia Jewels: SQL analysis
-- Database: data/processed/aurelia_jewels.db  (tables: sales, products, customers)
-- Run ONE query at a time in DB Browser for SQLite (Execute SQL tab).
-- Query 1: Total revenue
SELECT ROUND(SUM(Revenue), 2) AS total_revenue
FROM sales;

-- Query 2: Number of orders
SELECT COUNT(*) AS rows_count,
       COUNT(DISTINCT Order_ID) AS unique_orders
FROM sales;

-- Query 3: Average order value
SELECT ROUND(AVG(Revenue), 2) AS avg_order_value
FROM sales;

-- Query 4: Top 10 selling products (by units)
SELECT Product_Name, Category,
       SUM(Quantity) AS total_units,
       ROUND(SUM(Revenue), 2) AS total_revenue
FROM sales
GROUP BY Product_ID, Product_Name, Category
ORDER BY total_units DESC
LIMIT 10;

-- Query 5: Highest-revenue category
SELECT Category,
       ROUND(SUM(Revenue), 2) AS total_revenue,
       SUM(Quantity) AS total_units,
       COUNT(*) AS orders,
       ROUND(SUM(Revenue) * 100.0 / (SELECT SUM(Revenue) FROM sales), 1) AS revenue_share_pct
FROM sales
GROUP BY Category
ORDER BY total_revenue DESC;

-- Query 6: Monthly revenue
SELECT Year_Month,
       ROUND(SUM(Revenue), 2) AS monthly_revenue,
       COUNT(*) AS orders
FROM sales
GROUP BY Year_Month
ORDER BY Year_Month;

-- Query 7: Top 10 cities by revenue
SELECT City, State,
       ROUND(SUM(Revenue), 2) AS total_revenue,
       COUNT(*) AS orders
FROM sales
GROUP BY City, State
ORDER BY total_revenue DESC
LIMIT 10;

-- Query 8: High-quantity products (more than 500 units)
SELECT Product_Name, Category,
       SUM(Quantity) AS total_units,
       ROUND(SUM(Revenue), 2) AS total_revenue
FROM sales
GROUP BY Product_ID, Product_Name, Category
HAVING SUM(Quantity) > 500
ORDER BY total_units DESC;

-- Query 9: Discount vs revenue
SELECT Discount,
       COUNT(*) AS orders,
       ROUND(AVG(Quantity), 2) AS avg_quantity,
       ROUND(SUM(Revenue), 2) AS total_revenue,
       ROUND(AVG(Revenue), 2) AS avg_order_value
FROM sales
GROUP BY Discount
ORDER BY Discount;

-- Query 10: Top 5 highest-sales months
SELECT Year_Month,
       ROUND(SUM(Revenue), 2) AS monthly_revenue
FROM sales
GROUP BY Year_Month
ORDER BY monthly_revenue DESC
LIMIT 5;

-- Query 10b: Strongest calendar months over all 3 years
SELECT Month, Month_Name,
       ROUND(SUM(Revenue), 2) AS total_revenue
FROM sales
GROUP BY Month, Month_Name
ORDER BY total_revenue DESC
LIMIT 5;

-- JOIN 1: Revenue by age group (sales + customers)
SELECT c.Age_Group,
       ROUND(SUM(s.Revenue), 2) AS total_revenue,
       COUNT(*) AS orders
FROM sales AS s
JOIN customers AS c ON s.Customer_ID = c.Customer_ID
GROUP BY c.Age_Group
ORDER BY total_revenue DESC;

-- JOIN 2: Revenue by category and gender (sales + products + customers)
SELECT p.Category, c.Gender,
       ROUND(SUM(s.Revenue), 2) AS total_revenue
FROM sales AS s
JOIN products AS p ON s.Product_ID = p.Product_ID
JOIN customers AS c ON s.Customer_ID = c.Customer_ID
GROUP BY p.Category, c.Gender
ORDER BY p.Category, c.Gender;