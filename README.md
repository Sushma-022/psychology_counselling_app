# 🧠 Psychology Counselling Application

A web-based student psychology counselling and case management system built with **Python (Flask)** and **MySQL**. It streamlines student registration, counsellor (JP) assignment, student background and behavioral history tracking, issue logging, and multi-session counselling records through role-based dashboards.

---

## ✨ Features

### 🔐 Role-Based Authentication
* **Admin Role:** Register new students and assign unassigned students to Junior Psychologists / Counsellors (JPs).
* **Counsellor (JP) Role:** View assigned students, inspect full student profiles, log background and behavioral history, create unique issue cases, and record session-by-session counselling notes.

### 📋 End-to-End Case Management
* **Student Background:** Tracks family details, parent occupation, financial status, and sibling count.
* **Student History:** Records medical history, accommodation type (Hosteller / Day Scholar), screen time, sleep patterns, and initial JP observations.
* **Issue Module:** Generates unique case IDs (`case_id`) per student issue along with issue type, status, date, and description.
* **Counselling Sessions:** Tracks sequential session numbers, dates, status, clinical analysis, and remarks linked to each issue.

---

## 🛠️ Tech Stack

* **Backend:** Python, Flask, Flask-Login
* **Frontend:** HTML5, CSS3, Jinja2 Templates
* **Database:** MySQL (XAMPP / MariaDB)
* **Connector:** `mysql-connector-python`

---

## 📂 Project Structure

```text
psychology_counselling_app/
├── templates/                  # HTML templates (login, dashboards, forms, detail views)
├── app.py                      # Main Flask application & routes
├── schema.sql                  # MySQL database & table setup script
├── requirements.txt            # Python dependencies
├── .gitignore                  # Ignored virtual environment & cache files
└── README.md                   # Project documentation
```

---

## 🚀 Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com
cd psychology_counselling_app
```

### 2. Create a Virtual Environment & Install Dependencies
```bash
python -m venv .venv
# Activate on Windows:
.venv\Scripts\activate

python -m pip install -r requirements.txt
```

### 3. Configure the MySQL Database
1. Start **Apache** and **MySQL** in **XAMPP Control Panel**.
2. Open **phpMyAdmin** (`http://localhost/phpmyadmin`).
3. Create a database named `psychology_counselling_application` and run the SQL script from `schema.sql` to create the tables and default users.
4. *(Optional)* Verify the MySQL port in `app.py` matches your local XAMPP MySQL port (configured to `3307` by default, or `3306` on standard setups):
   ```python
   db = mysql.connector.connect(
       host="localhost",
       port=3307,
       user="root",
       password="",
       database="psychology_counselling_application",
       buffered=True
   )
   ```

### 4. Run the Application
```bash
python app.py
```
Open your browser and navigate to **`http://127.0.0`**.

---

## 🔑 Default Demo Credentials

| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` |
| **Counsellor (JP)** | `jp1` | `jp123` |

*(Additional accounts `admin2`–`admin4` and `jp2`–`jp5` are also included in `schema.sql`.)*
