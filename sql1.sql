-- Reset database
DROP DATABASE IF EXISTS vehicle_rental;
CREATE DATABASE vehicle_rental;
USE vehicle_rental;

-- =============================
-- USERS TABLE
-- =============================
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role ENUM('admin','customer') NOT NULL,
    customer_id INT NULL
);

-- =============================
-- CUSTOMERS TABLE
-- =============================
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    license_no VARCHAR(50)
);

-- =============================
-- VEHICLES TABLE (EMPTY)
-- =============================
CREATE TABLE vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(50),
    brand VARCHAR(50),
    model VARCHAR(50),
    year INT,
    status VARCHAR(20),
    daily_rate DECIMAL(10,2)
);

-- =============================
-- RENTALS TABLE (EMPTY)
-- =============================
CREATE TABLE rentals (
    rental_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    vehicle_id INT,
    start_date DATE,
    end_date DATE,
    total_amount DECIMAL(10,2),
    status VARCHAR(20),

    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
        ON DELETE CASCADE
);

-- =============================
-- PAYMENTS TABLE (EMPTY)
-- =============================
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    rental_id INT,
    amount DECIMAL(10,2),
    payment_date DATE,
    method VARCHAR(50),

    FOREIGN KEY (rental_id) REFERENCES rentals(rental_id)
        ON DELETE CASCADE
);

-- =============================
-- MAINTENANCE TABLE (EMPTY)
-- =============================
CREATE TABLE maintenance (
    maintenance_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT,
    description VARCHAR(255),
    start_date DATE,
    end_date DATE,
    cost DECIMAL(10,2),

    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
        ON DELETE CASCADE
);

-- =============================
-- INSERT CUSTOMERS (ONLY 2)
-- =============================
INSERT INTO customers (name, email, phone, license_no) VALUES
('Ali', 'ali@gmail.com', '9876543210', 'LIC123'),
('Sarah', 'sarah@gmail.com', '9123456780', 'LIC456');

-- =============================
-- INSERT USERS
-- =============================

-- Admin
INSERT INTO users (email, password, role)
VALUES ('admin@rentwheels.com', 'admin123', 'admin');

-- Customers login
INSERT INTO users (email, password, role, customer_id) VALUES
('ali@gmail.com', '1234', 'customer', 1),
('sarah@gmail.com', '1234', 'customer', 2);
-- Reset database
DROP DATABASE IF EXISTS vehicle_rental;
CREATE DATABASE vehicle_rental;
USE vehicle_rental;

-- =============================
-- USERS TABLE
-- =============================
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role ENUM('admin','customer') NOT NULL,
    customer_id INT NULL
);

-- =============================
-- CUSTOMERS TABLE
-- =============================
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    license_no VARCHAR(50)
);

-- =============================
-- VEHICLES TABLE (EMPTY)
-- =============================
CREATE TABLE vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(50),
    brand VARCHAR(50),
    model VARCHAR(50),
    year INT,
    status VARCHAR(20),
    daily_rate DECIMAL(10,2)
);

-- =============================
-- RENTALS TABLE (EMPTY)
-- =============================
CREATE TABLE rentals (
    rental_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    vehicle_id INT,
    start_date DATE,
    end_date DATE,
    total_amount DECIMAL(10,2),
    status VARCHAR(20),

    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
        ON DELETE CASCADE
);

-- =============================
-- PAYMENTS TABLE (EMPTY)
-- =============================
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    rental_id INT,
    amount DECIMAL(10,2),
    payment_date DATE,
    method VARCHAR(50),

    FOREIGN KEY (rental_id) REFERENCES rentals(rental_id)
        ON DELETE CASCADE
);

-- =============================
-- MAINTENANCE TABLE (EMPTY)
-- =============================
CREATE TABLE maintenance (
    maintenance_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT,
    description VARCHAR(255),
    start_date DATE,
    end_date DATE,
    cost DECIMAL(10,2),

    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
        ON DELETE CASCADE
);

-- =============================
-- INSERT CUSTOMERS (ONLY 2)
-- =============================
INSERT INTO customers (name, email, phone, license_no) VALUES
('Ali', 'ali@gmail.com', '9876543210', 'LIC123'),
('Sarah', 'sarah@gmail.com', '9123456780', 'LIC456');

-- =============================
-- INSERT USERS
-- =============================

-- Admin
INSERT INTO users (email, password, role)
VALUES ('admin@rentwheels.com', 'admin123', 'admin');

-- Customers login
INSERT INTO users (email, password, role, customer_id) VALUES
('ali@gmail.com', '1234', 'customer', 1),
('sarah@gmail.com', '1234', 'customer', 2);
