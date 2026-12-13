-- このファイルにSQLを一から書いてください。
SELECT
  customer_id,
  COUNT(id) AS order_count
FROM orders
GROUP BY customer_id,status
HAVING COUNT(id) >= 2
ORDER BY customer_id;

