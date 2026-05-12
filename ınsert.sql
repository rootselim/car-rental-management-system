ALTER TABLE cars
ADD COLUMN car_price INT NOT NULL;

select * from cars

INSERT INTO cars(car_brand,car_model,car_year,car_km,car_fuel,car_gear,car_price)
VALUES 
	('AUDI','RS6',2021,13000,'gasoline','auto',11500),
	('AUDI','RS7',2026,1752,'gasoline','auto',15000),
	('AUDI','RS e-tron GT',2026,300,'electric','auto',20000),
	('BMW','M5',2025,4982,'gasoline','auto',14300),
	('FIAT','Egea Cross',2017,29321,'diesel','manuel',5200),
	('MERCEDES-BENZ','CLA350',2018,987,'gasoline','auto',8800),
	('HONDA', 'Civic 1.5 VTEC', 2022, 35000, 'diesel','manuel',3999),
	('RENAULT','Clio',2023,31022,'diesel','manuel',4400),
	('FIAT','Linea 1.3 Multijet',2011,45900,'diesel','manuel',4000),
	('TESLA', 'Model S Plaid', 2024, 3105, 'electric', 'auto', 9450),
	('TESLA', 'Model Y Long Range', 2023, 15000, 'electric', 'auto', 9999);



ALTER TABLE users
ADD COLUMN discount INT;













