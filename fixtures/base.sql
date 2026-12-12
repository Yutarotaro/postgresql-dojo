INSERT INTO customers VALUES
(1,'Aoi','Tokyo','2024-01-01'),(2,'Ren','Osaka','2024-01-02'),
(3,'Mei','Tokyo','2024-02-01'),(4,'Sora',NULL,'2024-02-10'),(5,'Yui','Kyoto','2024-03-01');
INSERT INTO products VALUES
(1,'Notebook','stationery',500,ARRAY['paper','sale'],'{"color":"blue","weight":200}'),
(2,'Pen','stationery',200,ARRAY['writing'],'{"color":"black","weight":20}'),
(3,'Mug','home',1200,ARRAY['sale','gift'],'{"color":"blue","weight":300}'),
(4,'Lamp','home',3000,ARRAY['gift'],'{"color":"white","weight":800}'),
(5,'Book','media',1200,ARRAY['paper'],'{"weight":400}'),
(6,'Poster','media',800,ARRAY[]::text[],'{}');
INSERT INTO orders VALUES
(101,1,'2024-01-01T10:00:00Z','paid'),(102,2,'2024-01-02T10:00:00Z','paid'),
(103,1,'2024-01-03T10:00:00Z','pending'),(104,3,'2024-02-01T10:00:00Z','paid'),
(105,2,'2024-02-02T10:00:00Z','cancelled'),(106,1,'2024-02-03T10:00:00Z','paid'),
(107,4,'2024-02-04T10:00:00Z','paid');
INSERT INTO order_items VALUES
(101,1,2,500),(101,2,1,200),(102,3,1,1200),(103,4,1,3000),
(104,5,2,1200),(105,2,5,200),(106,3,1,1200),(106,1,1,450),(107,2,2,200);
INSERT INTO employees VALUES (1,'CEO',NULL),(2,'Lead A',1),(3,'Lead B',1),(4,'Dev A',2),(5,'Dev B',2),(6,'Dev C',3);
