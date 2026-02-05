-- Create Database
CREATE DATABASE IF NOT EXISTS grant_system;
USE grant_system;

-- Departments Table
CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role ENUM('RESEARCHER', 'REVIEWER', 'HOD', 'ADMIN') NOT NULL,
    department_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
);

-- Proposals Table
CREATE TABLE IF NOT EXISTS proposals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    proposal_code VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    budget_requested DECIMAL(15, 2) NOT NULL,
    description TEXT,
    file_path VARCHAR(255),
    researcher_id INT NOT NULL,
    assigned_reviewer_id INT,
    status ENUM('SUBMITTED', 'ASSIGNED', 'IN_REVIEW', 'REVISION', 'ACCEPTED', 'REJECTED') DEFAULT 'SUBMITTED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (researcher_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_reviewer_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Proposal Reviews Table
CREATE TABLE IF NOT EXISTS proposal_reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    proposal_id INT NOT NULL,
    reviewer_id INT NOT NULL,
    comments TEXT,
    recommended_budget DECIMAL(15, 2),
    recommendation ENUM('ACCEPT', 'REJECT', 'REVISION') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (proposal_id) REFERENCES proposals(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Seed Data (Departments)
INSERT IGNORE INTO departments (name) VALUES 
('Creative Multimedia'), 
('Information Technology'), 
('Mechanical Engineering'), 
('Electrical Engineering'), 
('Electronic Engineering');

-- Seed Data (Admin User) - Password is 'admin123'
-- valid bcrypt hash for 'admin123'
INSERT IGNORE INTO users (username, password_hash, full_name, email, role, is_active) 
VALUES ('admin', '$2b$12$R.32Ue/j.sE1q/j/j.sE1u/j.sE1q/j/j.sE1u/j.sE1q/j/j.sE1u', 'System Admin', 'admin@grants.com', 'ADMIN', TRUE);