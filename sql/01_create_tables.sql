-- =====================================================
-- SMARTDESK - IT SERVICE MANAGEMENT
-- Author: Letícia Valentim Reges
-- Description: Tables and relationships
-- =====================================================

USE smartdesk;

-- 01. Departments
CREATE TABLE IF NOT EXISTS departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 02. Roles
CREATE TABLE IF NOT EXISTS roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

-- 03. Users
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    department_id INT NOT NULL,
    role_id INT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (department_id)
        REFERENCES departments(department_id),

    FOREIGN KEY (role_id)
        REFERENCES roles(role_id)
);

-- 04. Categories
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- 05. Priorities
CREATE TABLE IF NOT EXISTS priorities (
    priority_id INT AUTO_INCREMENT PRIMARY KEY,
    priority_name VARCHAR(50) NOT NULL UNIQUE
);

-- 06. Ticket Status
CREATE TABLE IF NOT EXISTS ticket_status (
    status_id INT AUTO_INCREMENT PRIMARY KEY,
    status_name VARCHAR(50) NOT NULL UNIQUE
);

-- 07. SLA Policies
CREATE TABLE IF NOT EXISTS sla_policies (
    sla_id INT AUTO_INCREMENT PRIMARY KEY,
    priority_id INT NOT NULL UNIQUE,
    response_time_minutes INT NOT NULL,
    resolution_time_minutes INT NOT NULL,

    FOREIGN KEY (priority_id)
        REFERENCES priorities(priority_id)
);

-- 08. Tickets
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    requester_id INT NOT NULL,
    assigned_to INT,
    category_id INT NOT NULL,
    priority_id INT NOT NULL,
    status_id INT NOT NULL,

    support_level ENUM('N1', 'N2', 'N3') DEFAULT 'N1',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    first_response_at DATETIME,
    resolved_at DATETIME,
    closed_at DATETIME,

    FOREIGN KEY (requester_id)
        REFERENCES users(user_id),

    FOREIGN KEY (assigned_to)
        REFERENCES users(user_id),

    FOREIGN KEY (category_id)
        REFERENCES categories(category_id),

    FOREIGN KEY (priority_id)
        REFERENCES priorities(priority_id),

    FOREIGN KEY (status_id)
        REFERENCES ticket_status(status_id)
);

-- 09. Ticket History
CREATE TABLE IF NOT EXISTS ticket_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    ticket_id INT NOT NULL,
    changed_by INT NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    old_value TEXT,
    new_value TEXT,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (ticket_id)
        REFERENCES tickets(ticket_id),

    FOREIGN KEY (changed_by)
        REFERENCES users(user_id)
);

-- 10. Satisfaction Surveys
CREATE TABLE IF NOT EXISTS satisfaction_surveys (
    survey_id INT AUTO_INCREMENT PRIMARY KEY,
    ticket_id INT NOT NULL UNIQUE,
    rating INT NOT NULL,
    comments TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (rating BETWEEN 1 AND 5),

    FOREIGN KEY (ticket_id)
        REFERENCES tickets(ticket_id)
);

-- =====================================================
-- DATABASE VALIDATION
-- =====================================================

SHOW TABLES;