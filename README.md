# 🚗 Car Rental Management System (Backend)

A robust, Object-Oriented (OOP) terminal-based car rental backend system built with Python and PostgreSQL. This project demonstrates core backend architecture principles including database management, secure authentication, automated background tasks, and systematic logging.

## ⚙️ Tech Stack & Key Features

This system is built using a modern Python stack and follows industry best practices:

*   **Core Technologies:** Python 3.13.12 with `psycopg2` for PostgreSQL integration.
*   **Security:** Industry-standard password hashing using `bcrypt` and environment isolation via `python-dotenv`.
*   **Automation:** Automated email notifications using `smtplib` and comprehensive system tracking with `logging`.
*   **Database Logic:** Custom relational architecture with automated table creation and dynamic date handling (`CURRENT_DATE`).

## 🚀 Setup and Installation

Follow these steps to get the system running on your local machine:

1. **Clone & Navigate:**
   ```bash
   git clone [https://github.com/rootselim/car-rental-management-system.git](https://github.com/rootselim/car-rental-management-system.git)
   cd car-rental-management-system

2. **Install Dependencies:**
pip install psycopg2-binary bcrypt python-dotenv

4. **Configure Environment:**
   Create a `.env` file in the root directory and add your credentials:
   ```env
   DB_NAME=YourDatabaseName
   DB_USER=postgres
   DB_PASSWORD=YourPassword
   DB_HOST=localhost
   DB_PORT=5432
   EMAIL_ADDRESS=your_email@gmail.com
   EMAIL_APP_PASSWORD=your_16_digit_app_password
   
5. **Run Application**:
   python main.py



## 🏗️ System Architecture

The project is organized into modular components to ensure scalability and maintainability:

*   **DatabaseManager:** Handles connection pooling and executes SQL scripts for data manipulation.
*   **AuthSystem:** Manages the secure registration and login flow with hashed password validation.
*   **RentalCore:** The engine of the system; handles business logic for car availability and transaction management.
*   **EmailService:** A background task handler that monitors deadlines and dispatches automated alerts.

---
*Developed by rootselim*







   
