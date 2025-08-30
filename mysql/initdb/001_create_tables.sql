-- This file runs automatically the FIRST time the MySQL container starts.
-- It creates the demo database and a simple 'users' table.

CREATE DATABASE IF NOT EXISTS demo_db;
USE demo_db;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Optional sample data
INSERT INTO users (name) VALUES ('Alice'), ('Bob');
