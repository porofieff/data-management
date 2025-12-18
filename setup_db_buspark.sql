CREATE DATABASE bus_park
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'en_US.UTF-8'
    LC_CTYPE = 'en_US.UTF-8'
    TEMPLATE = template0
    CONNECTION LIMIT = -1;

\c bus_park

DROP TABLE IF EXISTS drivers CASCADE;
DROP TABLE IF EXISTS buses CASCADE;
DROP TABLE IF EXISTS routes CASCADE;
DROP TABLE IF EXISTS bus_types CASCADE;

CREATE TABLE bus_types (
    type_id SERIAL PRIMARY KEY,
    type_name VARCHAR(50) UNIQUE NOT NULL,
    capacity INTEGER NOT NULL
);

CREATE TABLE routes (
    route_id SERIAL PRIMARY KEY,
    route_number VARCHAR(10) UNIQUE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    interval_minutes INTEGER NOT NULL CHECK (interval_minutes > 0),
    distance_km DECIMAL(6,2) NOT NULL CHECK (distance_km > 0)
);

CREATE TABLE buses (
    bus_id SERIAL PRIMARY KEY,
    bus_number VARCHAR(20) UNIQUE NOT NULL,
    type_id INTEGER NOT NULL REFERENCES bus_types(type_id) ON DELETE RESTRICT,
    route_id INTEGER REFERENCES routes(route_id) ON DELETE SET NULL,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE drivers (
    driver_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    class INTEGER NOT NULL CHECK (class IN (1, 2, 3)),
    experience_years INTEGER NOT NULL CHECK (experience_years >= 0),
    salary DECIMAL(10,2) NOT NULL CHECK (salary > 0),
    bus_id INTEGER UNIQUE REFERENCES buses(bus_id) ON DELETE SET NULL,
    hire_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_buses_route ON buses(route_id) WHERE is_active = TRUE;
CREATE INDEX idx_drivers_bus ON drivers(bus_id) WHERE is_active = TRUE;
CREATE INDEX idx_buses_active ON buses(is_active);
CREATE INDEX idx_drivers_active ON drivers(is_active);

INSERT INTO bus_types (type_name, capacity) VALUES 
    ('городской', 50),
    ('междугородный', 30),
    ('маршрутное такси', 15);

INSERT INTO routes (route_number, start_time, end_time, interval_minutes, distance_km) VALUES
    ('101', '06:00', '23:00', 15, 25.5),
    ('202', '05:30', '22:30', 20, 42.3),
    ('55', '07:00', '21:00', 10, 18.7),
    ('77', '08:00', '20:00', 30, 15.2),
    ('33', '06:30', '22:00', 25, 30.8);

INSERT INTO buses (bus_number, type_id, route_id) VALUES
    ('A123AA', 1, 1),
    ('B456BB', 2, 2),
    ('C789CC', 3, 1),
    ('D012DD', 1, 3),
    ('E345EE', 2, 4),
    ('F678FF', 3, 5),
    ('G901GG', 1, 2),
    ('H234HH', 2, 3);

INSERT INTO drivers (full_name, class, experience_years, salary, bus_id) VALUES
    ('Иванов Иван Иванович', 2, 5, 45000, 1),
    ('Петров Петр Петрович', 1, 2, 35000, 2),
    ('Сидорова Анна Владимировна', 3, 10, 55000, 3),
    ('Кузнецов Алексей Сергеевич', 2, 7, 48000, 4),
    ('Морозова Екатерина Дмитриевна', 1, 3, 38000, 5),
    ('Николаев Николай Николаевич', 3, 12, 60000, 6),
    ('Васильев Василий Васильевич', 2, 6, 47000, 7),
    ('Алексеева Ольга Игоревна', 1, 1, 32000, 8);

\dt

\d bus_types
\d routes
\d buses
\d drivers

SELECT 'Количество типов автобусов:' as info, COUNT(*) as count FROM bus_types;
SELECT 'Количество маршрутов:' as info, COUNT(*) as count FROM routes;
SELECT 'Количество автобусов:' as info, COUNT(*) as count FROM buses;
SELECT 'Количество водителей:' as info, COUNT(*) as count FROM drivers;

SELECT 
    d.full_name,
    d.class,
    b.bus_number,
    bt.type_name,
    r.route_number,
    r.distance_km
FROM drivers d
LEFT JOIN buses b ON d.bus_id = b.bus_id
LEFT JOIN bus_types bt ON b.type_id = bt.type_id
LEFT JOIN routes r ON b.route_id = r.route_id
WHERE d.is_active = TRUE
ORDER BY d.full_name;
