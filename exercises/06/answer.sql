-- 再提出待ち。前回のSQLを修正し、コメントを外して提出してください。
SELECT
	category,
	COUNT(category) AS product_count,
	ROUND(AVG(price),2) AS average_price
FROM products
GROUP BY category
ORDER BY category;
