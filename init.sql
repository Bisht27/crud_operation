-- ============================================================
-- init.sql
-- This script creates the database and table required for the
-- Employee Management System project.
--
-- Run this script on the MySQL server (Private EC2 instance)
-- BEFORE starting the Flask application.
--
-- Usage:
--   mysql -u root -p < init.sql
-- ============================================================

-- Create the database if it does not already exist
CREATE DATABASE IF NOT EXISTS employee_management;

-- Switch to the newly created database
USE employee_management;

-- Create the employees table
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL
);

-- ============================================================
-- Create a dedicated MySQL user for the Flask application
-- This user will be used from the Public EC2 instance to
-- connect to the Private EC2 instance over the private network.
--
-- NOTE: '%' allows connections from any host within the
-- private subnet. For tighter security, replace '%' with the
-- exact private IP of the Public EC2 instance
-- (e.g., 'flaskuser'@'10.0.1.254').
-- ============================================================
CREATE USER IF NOT EXISTS 'flaskuser'@'%' IDENTIFIED BY 'Password@123';
GRANT ALL PRIVILEGES ON employee_management.* TO 'flaskuser'@'%';
FLUSH PRIVILEGES;

-- ============================================================
-- Optional: Insert a few sample records for quick testing
-- ============================================================
INSERT INTO employees (name, email, department, salary) VALUES
    ('John Doe', 'john.doe@example.com', 'Engineering', 65000.00),
    ('Jane Smith', 'jane.smith@example.com', 'Human Resources', 55000.00),
    ('Michael Brown', 'michael.brown@example.com', 'Finance', 60000.00);
