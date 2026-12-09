CREATE DATABASE IF NOT EXISTS psychology_counselling_application;
USE psychology_counselling_application;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'jp') NOT NULL
);

CREATE TABLE IF NOT EXISTS student (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(150) NOT NULL,
    age INT,
    gender VARCHAR(20),
    jp_id INT NULL,
    FOREIGN KEY (jp_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS student_background (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    parent_name VARCHAR(150),
    occupation VARCHAR(150),
    financial_status VARCHAR(100),
    no_of_siblings INT,
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS student_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    medical_history TEXT,
    hosteller_dayscholar VARCHAR(50),
    screen_time VARCHAR(50),
    sleep_pattern VARCHAR(100),
    jp_observation TEXT,
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS issue_module (
    issue_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    issue_name VARCHAR(150),
    issue_type VARCHAR(100),
    issue_status VARCHAR(50),
    issue_date DATE,
    case_id VARCHAR(20),
    issue_description TEXT,
    FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS counselling_session (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    issue_id INT NOT NULL,
    session_no INT,
    counselling_status VARCHAR(50),
    analysis TEXT,
    remarks TEXT,
    session_date DATE,
    FOREIGN KEY (issue_id) REFERENCES issue_module(issue_id) ON DELETE CASCADE
);

-- Default demo users (4 admins, 5 counsellors)
INSERT INTO users (username, password, role) VALUES 
('admin', 'admin123', 'admin'),
('admin2', 'admin123', 'admin'),
('admin3', 'admin123', 'admin'),
('admin4', 'admin123', 'admin'),
('jp1', 'jp123', 'jp'),
('jp2', 'jp123', 'jp'),
('jp3', 'jp123', 'jp'),
('jp4', 'jp123', 'jp'),
('jp5', 'jp123', 'jp');
