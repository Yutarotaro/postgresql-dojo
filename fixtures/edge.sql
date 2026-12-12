INSERT INTO customers VALUES (6,'Nao','Tokyo','2024-04-01'),(7,'Kai',NULL,'2024-04-02');
INSERT INTO products VALUES
(7,'Pencil','stationery',200,ARRAY['sale'],'{"color":"blue","weight":10}'),
(8,'Box','home',0,ARRAY['gift'],'{"color":null}');
INSERT INTO orders VALUES
(108,6,'2024-01-02T23:30:00Z','paid'),(109,6,'2024-03-01T00:00:00Z','paid'),
(110,3,'2024-02-01T10:00:00Z','paid'),(111,7,'2024-03-02T00:00:00Z','pending');
INSERT INTO order_items VALUES (108,7,6,200),(109,8,1,0),(110,1,1,500),(111,7,1,200);
INSERT INTO employees VALUES (7,'Intern',4);
