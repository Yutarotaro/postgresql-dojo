-- このファイルにSQLを一から書いてください。
SELECT
	id,
	COALESCE(city, 'unknown') AS city
FROM customers
ORDER BY id ASC;

