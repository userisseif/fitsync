SET search_path TO fitsync, public;

DROP TABLE IF EXISTS booking;
DROP TABLE IF EXISTS service;
DROP TABLE IF EXISTS room;
DROP TABLE IF EXISTS staff;
DROP TABLE IF EXISTS member;

CREATE TABLE member (
    member_id VARCHAR(5) PRIMARY KEY,
    member_name VARCHAR(80) NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE staff (
    staff_id VARCHAR(5) PRIMARY KEY,
    staff_name VARCHAR(80) NOT NULL,
    staff_role VARCHAR(50) NOT NULL,
    specialty VARCHAR(100) NOT NULL
);

CREATE TABLE room (
    room_id VARCHAR(5) PRIMARY KEY,
    room_name VARCHAR(80) NOT NULL UNIQUE,
    area VARCHAR(60) NOT NULL,
    capacity INT NOT NULL CHECK (capacity > 0)
);

CREATE TABLE service (
    service_id VARCHAR(5) PRIMARY KEY,
    service_name VARCHAR(100) NOT NULL,
    category VARCHAR(40) NOT NULL,
    intensity VARCHAR(4) NOT NULL CHECK (intensity IN ('Low', 'Med', 'High')),
    duration_min INT NOT NULL CHECK (duration_min > 0),
    price NUMERIC(8,2) NOT NULL CHECK (price >= 0),
    staff_id VARCHAR(5) NOT NULL REFERENCES staff(staff_id)
);

CREATE TABLE booking (
    member_id VARCHAR(5) NOT NULL REFERENCES member(member_id),
    service_id VARCHAR(5) NOT NULL REFERENCES service(service_id),
    booking_date DATE NOT NULL,
    booking_time TIME NOT NULL,
    room_id VARCHAR(5) NOT NULL REFERENCES room(room_id),
    status VARCHAR(20) NOT NULL CHECK (status IN ('Confirmed', 'Pending', 'Completed', 'Cancelled')),
    PRIMARY KEY (member_id, service_id, booking_date, booking_time)
);
