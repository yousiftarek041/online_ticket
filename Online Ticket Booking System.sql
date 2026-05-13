CREATE DATABASE IF NOT EXISTS Online_Ticket_Booking_System;
-- drop DATABASE IF EXISTS Online_Ticket_Booking_System;
USE Online_Ticket_Booking_System;

CREATE TABLE Admins(
Admin_id INT PRIMARY KEY AUTO_INCREMENT,
Admin_name VARCHAR(70) NOT NULL,
phone VARCHAR(20) UNIQUE,
Email VARCHAR(70) UNIQUE,
Password_hash VARCHAR(250)

);


INSERT INTO Admins (Admin_name, phone, Email, Password_hash) 
VALUES (
  'Admin', 
  '01001805409', 
  'yousif@gmail.com', 
  '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'  -- هذا hash لـ "123456789"
);
   
   
 

CREATE TABLE Events(
Event_id INT PRIMARY KEY AUTO_INCREMENT,
Event_name VARCHAR(100) NOT NULL,
Event_date DATE NOT NULL,
venue VARCHAR(100)NOT NULL,
Category VARCHAR(100),
Price DECIMAL(8,2)NOT NULL,
total_seats INT DEFAULT 0,
Descriptions TEXT,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);


CREATE TABLE Seats(
Seat_id INT PRIMARY KEY  AUTO_INCREMENT,
Event_id INT  ,
Seat_number VARCHAR(10) ,
Seat_type ENUM( 'Premium', 'Standard','Economy') ,
Seat_status ENUM('available','reserved','booked','sold') DEFAULT 'available',
FOREIGN KEY(Event_id) REFERENCES Events(Event_id)
);
CREATE INDEX idx_seats_event_status 
ON Seats(Event_id, Seat_status);

CREATE TABLE Customers(
Customer_id INT PRIMARY KEY AUTO_INCREMENT,
    First_name VARCHAR(50) NOT NULL,
    Last_name VARCHAR(50) NOT NULL,
    User_name VARCHAR(50) UNIQUE,
    Age INT NOT NULL,
    Email VARCHAR(50) UNIQUE NOT NULL,
    Phone VARCHAR(20) UNIQUE NOT NULL,
    Password_hash VARCHAR(250) NOT NULL,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);
CREATE TABLE Tickets(
Ticket_id INT PRIMARY KEY AUTO_INCREMENT,
Event_id INT NOT NULL ,
Customer_id INT NOT NULL,
Seat_id INT NOT NULL,
Ticket_type ENUM( 'Premium', 'Standard','Economy'),
Price DECIMAL(8,2)NOT NULL,
Total_amount DECIMAL(10,2),
Purchase_date DATETIME DEFAULT CURRENT_TIMESTAMP ,
FOREIGN KEY (Event_id) REFERENCES Events(Event_id),
FOREIGN KEY (Customer_id) REFERENCES Customers (Customer_id),
FOREIGN KEY (Seat_id) REFERENCES Seats (Seat_id)


);
CREATE INDEX idx_tickets_event_group 
ON Tickets(Event_id, Ticket_id);
CREATE INDEX idx_tickets_customer ON Tickets(Customer_id);



CREATE TABLE Reservation(
Reservation_id INT PRIMARY KEY AUTO_INCREMENT,
Event_id INT NOT NULL,
Customer_id INT NOT NULL,
Seat_id INT NOT NULL,
Reservation_date DATETIME  DEFAULT CURRENT_TIMESTAMP,
Seat_count INT,
Reservation_status ENUM('pending','confirmed','cancelled'),
FOREIGN KEY (Event_id) REFERENCES Events(Event_id),
FOREIGN KEY (Customer_id) REFERENCES Customers(Customer_id),
FOREIGN KEY (Seat_id) REFERENCES Seats(Seat_id)
);

CREATE INDEX idx_res_event_status 
ON Reservation(Event_id, Reservation_status);
CREATE INDEX idx_res_customer ON Reservation(Customer_id);

CREATE TABLE Payments (
    Payment_id INT PRIMARY KEY AUTO_INCREMENT,
    Customer_id INT,
    Ticket_id INT,
    Amount DECIMAL(10,2),
    Payment_date DATETIME  DEFAULT CURRENT_TIMESTAMP,
	Status ENUM('COMPLETED','PENDING') DEFAULT 'PENDING',
    FOREIGN KEY (Customer_id) REFERENCES Customers(Customer_id),
    FOREIGN KEY (Ticket_id) REFERENCES Tickets(Ticket_id)
);


CREATE INDEX idx_payment_customer ON Payments(Customer_id);
CREATE INDEX idx_payment_ticket ON Payments(Ticket_id);


INSERT INTO Events (Event_name, Event_date, venue, Category, Price, total_seats, Descriptions) VALUES
('Cairo Jazz Night',        '2026-06-10', 'Cairo Opera House',      'Music',       250.00, 300, 'Live jazz with top Egyptian artists'),
('Football Final Cup',      '2026-06-20', 'Cairo Stadium',          'Sports',      150.00, 600, 'National championship final'),
('Tech Summit 2026',        '2026-07-05', 'GEIC Convention Center', 'Conference',  500.00, 400, 'AI & Future Tech talks'),
('Comedy Night Live',       '2026-06-25', 'Alexandria Theater',     'Comedy',      200.00, 250, 'Stand-up comedy show'),
('Ballet Gala',             '2026-07-15', 'Cairo Opera House',      'Art',         350.00, 150, 'International ballet performance'),
('Rock Concert',            '2026-06-12', 'Zamalek Club',           'Music',       300.00, 500, 'Live rock bands'),
('Business Forum',          '2026-08-01', 'Nile Hilton Hall',       'Conference',  700.00, 200, 'Annual business leaders forum'),
('Food Festival',           '2026-07-20', 'Maadi Park',             'Festival',    100.00, 1000,'Taste cuisines from 30 countries'),
('Cinema Under Stars',      '2026-06-28', 'Katameya Heights',       'Cinema',      120.00, 350, 'Open air film screening'),
('Old Event Past',          '2025-12-01', 'Heliopolis Hall',        'Music',       180.00, 200, 'Already happened — for history queries'),
('Marathon Cairo',          '2026-06-18', 'Corniche Road',          'Sports',       80.00, 2000,'Annual city marathon'),
('Drama Festival',          '2026-09-10', 'Hanager Arts Center',    'Art',         220.00, 300, 'Arabic drama competition');


INSERT INTO Customers (First_name, Last_name, User_name, Age, Email, Phone, Password_hash) VALUES
('Ahmed',   'Hassan',   'ahmed_h',   28, 'ahmed@gmail.com',   '01011111111', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Sara',    'Mohamed',  'sara_m',    24, 'sara@gmail.com',    '01022222222', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Omar',    'Ali',      'omar_a',    32, 'omar@gmail.com',    '01033333333', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Nour',    'Khalil',   'nour_k',    22, 'nour@gmail.com',    '01044444444', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Yousif',  'Salem',    'yousif_s',  30, 'yousif@gmail.com',  '01055555555', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Layla',   'Ibrahim',  'layla_i',   26, 'layla@gmail.com',   '01066666666', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Khaled',  'Samir',    'khaled_s',  35, 'khaled@gmail.com',  '01077777777', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Dina',    'Fathy',    'dina_f',    21, 'dina@gmail.com',    '01088888888', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
-- هؤلاء لم يحجزوا أي تذكرة (لاختبار LEFT JOIN query)
('Mona',    'Tarek',    'mona_t',    29, 'mona@gmail.com',    '01099999999', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Tamer',   'Nabil',    'tamer_n',   40, 'tamer@gmail.com',   '01010101010', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW'),
('Hana',    'Zaki',     'hana_z',    19, 'hana@gmail.com',    '01012121212', '$2b$12$dE8B3PxhjvHd.Os9exzdcuYMlK8rocMtDcGrxccqFaCgZrOjYEiQW');



-- Event 1: Cairo Jazz Night (300 مقعد)
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) VALUES
(1,'A1','Premium','sold'),    (1,'A2','Premium','sold'),    (1,'A3','Premium','booked'),
(1,'B1','Standard','sold'),   (1,'B2','Standard','available'),(1,'B3','Standard','available'),
(1,'C1','Economy','available'),(1,'C2','Economy','available'),(1,'C3','Economy','available'),
(1,'C4','Economy','available'),(1,'C5','Economy','available');
 
-- Event 2: Football Final Cup (600 مقعد — كتير عشان > 100 available)
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) VALUES
(2,'A1','Premium','sold'),    (2,'A2','Premium','sold'),    (2,'A3','Premium','sold'),
(2,'A4','Premium','sold'),    (2,'A5','Premium','sold'),
(2,'B1','Standard','sold'),   (2,'B2','Standard','sold'),   (2,'B3','Standard','sold'),
(2,'B4','Standard','available'),(2,'B5','Standard','available'),(2,'B6','Standard','available'),
(2,'B7','Standard','available'),(2,'B8','Standard','available');
 
-- نضيف 120 مقعد available لـ Event 2 (عشان query > 100 seats)
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status)
SELECT 2, CONCAT('C', seq), 'Economy', 'available'
FROM (
  SELECT @row := @row + 1 AS seq
  FROM information_schema.columns, (SELECT @row := 0) r
  LIMIT 120
) AS nums;
 
-- Event 3: Tech Summit
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) VALUES
(3,'A1','Premium','sold'),    (3,'A2','Premium','sold'),
(3,'B1','Standard','sold'),   (3,'B2','Standard','sold'),  (3,'B3','Standard','booked'),
(3,'C1','Economy','available'),(3,'C2','Economy','available'),(3,'C3','Economy','available');
 
-- Event 4: Comedy Night
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) VALUES
(4,'A1','Premium','sold'),    (4,'A2','Premium','available'),
(4,'B1','Standard','sold'),   (4,'B2','Standard','available'),
(4,'C1','Economy','available'),(4,'C2','Economy','available');
 
-- Event 5: Ballet Gala
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) VALUES
(5,'A1','Premium','sold'),
(5,'B1','Standard','sold'),   (5,'B2','Standard','available'),
(5,'C1','Economy','available'),(5,'C2','Economy','available');
 
-- Event 6: Rock Concert (نضيف مقاعد كتيرة available)
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) VALUES
(6,'A1','Premium','sold'),    (6,'A2','Premium','sold'),
(6,'B1','Standard','sold'),   (6,'B2','Standard','sold'),
(6,'C1','Economy','available'),(6,'C2','Economy','available'),(6,'C3','Economy','available');
 
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status)
SELECT 6, CONCAT('D', seq), 'Economy', 'available'
FROM (
  SELECT @row2 := @row2 + 1 AS seq
  FROM information_schema.columns, (SELECT @row2 := 0) r
  LIMIT 150
) AS nums2;
 
-- Event 11: Marathon (مقاعد كتيرة available عشان > 100 query)
INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status)
SELECT 11, CONCAT('M', seq), 'Economy', 'available'
FROM (
  SELECT @row3 := @row3 + 1 AS seq
  FROM information_schema.columns, (SELECT @row3 := 0) r
  LIMIT 200
) AS nums3;


INSERT INTO Tickets (Event_id, Customer_id, Seat_id, Ticket_type, Price, Total_amount, Purchase_date) VALUES
-- ahmed_h: 5 tickets (Event 1,2,3,4,6)
(1, 1, 1,  'Premium',  250.00, 250.00, '2025-05-01 10:00:00'),
(2, 1, 3,  'Premium',  150.00, 150.00, '2025-05-02 11:00:00'),
(3, 1, 9,  'Premium',  500.00, 500.00, '2025-05-03 12:00:00'),
(4, 1, 19, 'Standard', 200.00, 200.00, '2025-05-04 13:00:00'),
(6, 1, 27, 'Premium',  300.00, 300.00, '2025-05-05 14:00:00'),
 
-- omar_a: 4 tickets (Event 1,2,4,5)
(1, 3, 2,  'Premium',  250.00, 250.00, '2025-05-06 09:00:00'),
(2, 3, 4,  'Premium',  150.00, 150.00, '2025-05-07 10:00:00'),
(4, 3, 20, 'Premium',  200.00, 200.00, '2025-05-08 11:00:00'),
(5, 3, 24, 'Premium',  350.00, 350.00, '2025-05-09 12:00:00'),
 
-- sara_m: 2 tickets (Event 2,3)
(2, 2, 5,  'Standard', 150.00, 150.00, '2025-05-10 08:00:00'),
(3, 2, 10, 'Standard', 500.00, 500.00, '2025-05-11 09:00:00'),
 
-- nour_k: 1 ticket (Event 6)
(6, 4, 28, 'Premium',  300.00, 300.00, '2025-05-12 15:00:00'),
 
-- yousif_s: 1 ticket (Event 3 — next 30 days)
(3, 5, 11, 'Standard', 500.00, 500.00, '2025-05-13 16:00:00'),
 
-- layla_i: 1 ticket (Event 1 — next 30 days)
(1, 6, 4,  'Standard', 250.00, 250.00, '2025-05-14 17:00:00'),
 
-- khaled_s: 1 ticket (Event 2)
(2, 7, 6,  'Standard', 150.00, 150.00, '2025-05-15 10:00:00'),
 
-- dina_f: 1 ticket (Event 5)
(5, 8, 25, 'Standard', 350.00, 350.00, '2025-05-16 11:00:00');




INSERT INTO Reservation (Event_id, Customer_id, Seat_id, Seat_count, Reservation_status) VALUES
-- Event 2 (Football) — أكتر reservations: 5
(2, 1, 7,  1, 'confirmed'),
(2, 2, 8,  1, 'pending'),
(2, 3, 9,  1, 'confirmed'),
(2, 4, 10, 1, 'confirmed'),
(2, 5, 11, 1, 'pending'),
 
-- Event 1 (Jazz) — 3 reservations
(1, 6, 12, 1, 'confirmed'),
(1, 7, 13, 1, 'cancelled'),
(1, 8, 14, 1, 'confirmed'),
 
-- Event 3 (Tech) — 2 reservations
(3, 1, 15, 1, 'pending'),
(3, 2, 16, 1, 'confirmed'),
 
-- Event 4 (Comedy) — 2 reservations
(4, 3, 17, 1, 'confirmed'),
(4, 4, 18, 1, 'cancelled'),
 
-- Event 6 (Rock) — 1 reservation
(6, 5, 29, 1, 'pending'),
 
-- Event 11 (Marathon) — 1 reservation
(11, 6, 30, 1, 'confirmed');
 
-- ──────────────────────────────────────────────────────────
--  6. PAYMENTS
-- ──────────────────────────────────────────────────────────
INSERT INTO Payments (Customer_id, Ticket_id, Amount, Status) VALUES
(1, 1,  250.00, 'COMPLETED'),
(1, 2,  150.00, 'COMPLETED'),
(1, 3,  500.00, 'COMPLETED'),
(1, 4,  200.00, 'PENDING'),
(1, 5,  300.00, 'COMPLETED'),
(3, 6,  250.00, 'COMPLETED'),
(3, 7,  150.00, 'PENDING'),
(3, 8,  200.00, 'COMPLETED'),
(3, 9,  350.00, 'COMPLETED'),
(2, 10, 150.00, 'COMPLETED'),
(2, 11, 500.00, 'PENDING'),
(4, 12, 300.00, 'COMPLETED'),
(5, 13, 500.00, 'COMPLETED'),
(6, 14, 250.00, 'PENDING'),
(7, 15, 150.00, 'COMPLETED'),
(8, 16, 350.00, 'COMPLETED');
 



-- List all available seats for a specific event

SELECT E.Event_name, S.Seat_id,S.Seat_number , S.Seat_type  
FROM Events E
JOIN Seats S
ON S.Event_id=E.Event_id
WHERE S.Seat_status='available';
 
 
 select * FROM Tickets;

-- Retrieve all customers who have booked tickets with event names
SELECT C.User_name ,E.Event_name
FROM Tickets T
JOIN  Customers C
	ON T.Customer_id=C.Customer_id
JOIN Events E
	ON T.Event_id=E.Event_id;
    
-- Count the number of tickets sold per event

SELECT E.Event_name , COUNT(T.Ticket_id) AS ticket_sold
FROM Events E
JOIN Tickets T
	ON T.Event_id=E.Event_id
GROUP BY E.Event_id, E.Event_name;

--  List events that have more than 500 tickets sold with event names

SELECT E.Event_name , COUNT(T.Ticket_id) AS ticket_sold
FROM Events E
JOIN Tickets T
	ON T.Event_id=E.Event_id
GROUP BY E.Event_id, E.Event_name
HAVING ( COUNT(T.Ticket_id) > 2);



-- Retrieve all Confirmed reservations with customer names and event details

SELECT C.User_name ,E.*
FROM Tickets T
JOIN  Customers C
	ON T.Customer_id=C.Customer_id
JOIN Events E
	ON T.Event_id=E.Event_id;
    
SELECT C.User_name ,E.*
FROM Reservation R
JOIN  Customers C
	ON R.Customer_id=C.Customer_id
JOIN Events E
	ON R.Event_id=E.Event_id
WHERE  R.Reservation_status='confirmed';




-- List all tickets for events in the next 30 days with event and customer details
SELECT T.Ticket_id,E.Event_name,E.Event_date,C.First_name,C.Last_name,C.Email,T.Seat_id,T.Ticket_type,T.Price,T.Total_amount

FROM Tickets T
JOIN Events E
	ON T.Event_id = E.Event_id
JOIN  Customers C 
	ON T.Customer_id = C.Customer_id
WHERE DATEDIFF(E.Event_date, CURDATE()) BETWEEN 0 AND 30;



-- Show all events with more than 100 available seats using GROUP BY and HAVING
SELECT E.Event_name ,COUNT(S.Seat_id) AS AVL_seat
FROM Events E
JOIN Seats S
ON S.Event_id=E.Event_id
WHERE S.Seat_status='available'
GROUP BY E.Event_id , E.Event_name
HAVING  (COUNT(S.Seat_id)>100);



-- List all customers who have reserved more than 3 tickets

SELECT C.User_name , COUNT(T.Ticket_id) AS SOLD
FROM Tickets T
JOIN  Customers C
	ON T.Customer_id=C.Customer_id
GROUP BY C.User_name ,C.Customer_id
HAVING (COUNT(T.Ticket_id)>3)
ORDER BY SOLD DESC;


-- List customers who have never booked a ticket


SELECT C.User_name 
FROM Customers C
LEFT JOIN Tickets T
ON C.Customer_id=T.Customer_id
WHERE T.Ticket_id IS NULL;

-- Find events that have more ticket reservations than the average reservations per event
SELECT E.Event_name, COUNT(R.Reservation_id) AS total_res
FROM Events E
JOIN Reservation R ON R.Event_id = E.Event_id
GROUP BY E.Event_id, E.Event_name
HAVING COUNT(R.Reservation_id) > (
    SELECT AVG(res_count)
    FROM (
        SELECT COUNT(*) AS res_count
        FROM Reservation
        GROUP BY Event_id
    ) AS sub
);

-- Classify each seat type as 'Premium', 'Standard', or 'Economy' based on Seat_type column



SELECT 
E.Event_name,
SUM(CASE WHEN S.Seat_type = 'Premium' THEN 1 ELSE 0 END) AS Premium_Seats,
SUM(CASE WHEN S.Seat_type = 'Standard' THEN 1 ELSE 0 END) AS Standard_Seats,
SUM(CASE WHEN S.Seat_type = 'Economy' THEN 1 ELSE 0 END) AS Economy_Seats
FROM Seats S
JOIN Events E
ON S.Event_id = E.Event_id
GROUP BY E.Event_id, E.Event_name;


