-- このファイルにSQLを一から書いてください。
SELECT 
	category,
	COUNT(category) AS product_count,
	ROUND(AVG(price),2) AS average_price
FROM products
GROUP BY category
ORDER BY average_price DESC;
