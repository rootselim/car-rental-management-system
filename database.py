import os

import psycopg2
from psycopg2 import sql
from psycopg2.errors import UniqueViolation
import bcrypt
from datetime import datetime, timedelta
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    filename='car_rental_system.log',
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    encoding='utf-8'
)

class DatabaseManager:
    def __init__(self):
        try:
            self.conn = psycopg2.connect(
                database=os.getenv("DB_NAME"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT"),
            )
            self.cursor = self.conn.cursor()
            logging.info("Database connection established successfully.")
        except psycopg2.Error as error:
            logging.error(f"Database connection failed: {error}")
            print("Database connection failed. Please contact the system administrator.")

    def __del__(self):
        if self.conn:
            self.cursor.close()
            self.conn.close()
            logging.info("Database connection closed.")

    def login(self, email, password):
        user_login = None
        input_hash_byte = password.encode("utf-8")
        try:
            sql = "SELECT * FROM users WHERE email = %s"
            self.cursor.execute(sql, (email,))
            user_login = self.cursor.fetchone()
        except psycopg2.Error as error:
            self.conn.rollback()
            logging.error(f"Login error for email {email}: {error}")
            print("An unexpected error occurred during the login process.")
            return None

        if user_login:
            db_pass = user_login[4]
            db_hash_byte = db_pass.encode("utf-8")
            if bcrypt.checkpw(input_hash_byte, db_hash_byte):
                logging.info(f"Login successful: {email} (User ID: {user_login[0]})")
                print(f"Successfully logged in! Hello {user_login[1]}")
                return user_login
            else:
                logging.warning(f"Failed login attempt (Wrong Password): {email}")
                print("Wrong password. Please try again.")
                return None
        else:
            logging.warning(f"Failed login attempt (Email not found): {email}")
            print("User not found. Please check your email.")
            return None

    def add_new_car(self, car, is_admin):
        if is_admin == "admin":
            try:
                sql = "INSERT INTO cars (car_brand,car_model,car_year,car_km,car_fuel,car_gear,car_price) VALUES (%s,%s,%s,%s,%s,%s,%s)"
                values = (car.brand, car.model, car.year, car.km, car.fuel, car.gear, car.price)
                self.cursor.execute(sql, values)
                self.conn.commit()
                logging.info(f"New car added: {car.brand} {car.model}")
                print("Successfully added the new car to the database!")
                return True
            except psycopg2.Error as error:
                self.conn.rollback()
                logging.error(f"Error adding new car: {error}")
                print("An error occurred while adding the car. Please check inputs.")
                return False
        else:
            logging.warning("Unauthorized access attempt to add_new_car.")
            print("Access denied. You are not authorized to add vehicles.")
            return False

    def add_new_user(self, user):
        hash_user_password = bcrypt.hashpw(user.password.encode("utf-8"), bcrypt.gensalt())
        secure_password = hash_user_password.decode("utf-8")
        try:
            sql = "INSERT INTO users (first_name,last_name,email,password,role,discount,balance) VALUES (%s,%s,%s,%s,%s,%s,%s)"
            values = (user.firstname, user.lastname, user.email, secure_password, user.role, user.discount,
                      user.balance)
            self.cursor.execute(sql, values)
            self.conn.commit()
            logging.info(f"New user created: {user.email}")
            print("Successfully created user!")
            return True
        except UniqueViolation as error:
            self.conn.rollback()
            logging.warning(f"Registration failed - Email already exists: {user.email}")
            print("Email already exists! Please use a different email.")
        except psycopg2.Error as error:
            self.conn.rollback()
            logging.error(f"Error creating new user: {error}")
            print("An unexpected error occurred during registration.")

    def search_car_by_properties(self, property):
        try:
            if property.lower() == "car name":
                name = input("Enter car name: ")
                sql = "SELECT * FROM cars WHERE COALESCE(car_brand, '') || ' ' || COALESCE(car_model, '') ILIKE %s"
                search = f"%{name}%"
                self.cursor.execute(sql, (search,))
                logging.info(f"Search performed by name: {name}")
                return self.cursor.fetchall()

            elif property.lower() == "km":
                while True:
                    try:
                        km = int(input("Please enter the maximum mileage (in km): "))
                        break
                    except ValueError:
                        print("Please enter a valid integer")

                sql = "SELECT * FROM cars WHERE car_km <= %s"
                self.cursor.execute(sql, (km,))
                logging.info(f"Search performed by mileage: {km} km")
                return self.cursor.fetchall()

            elif property.lower() == "gear":
                gear = input("Please choose your preferred transmission type (Manuel/Automatic): ")
                sql = "SELECT * FROM cars WHERE car_gear = %s"
                self.cursor.execute(sql, (gear.lower(),))
                logging.info(f"Search performed by gear type: {gear}")
                return self.cursor.fetchall()
        except psycopg2.Error as error:
            self.conn.rollback()
            logging.error(f"Search error ({property}): {error}")
            print("An error occurred during the search.")
            return []
        return "Invalid input."

    def rent_a_Car(self, user_id, car_id, how_many_day):
        control = []
        user_balance = 0
        total_price = 0
        discount_rate = 0
        try:
            self.cursor.execute("SELECT car_price FROM cars WHERE car_id = %s", (car_id,))
            total_price = self.cursor.fetchone()[0] * how_many_day

            self.cursor.execute("SELECT balance FROM users Where user_id = %s", (user_id,))
            user_balance = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT discount FROM users Where user_id = %s", (user_id,))
            discount_rate = self.cursor.fetchone()[0]
            control.append(True)
        except psycopg2.Error as error:
            self.conn.rollback()
            logging.error(f"Rental pre-check error for User ID {user_id}: {error}")
            print("System error during rental pre-check.")

        if all(control):
            if total_price > user_balance + discount_rate:
                logging.warning(f"Insufficient balance: User {user_id} - Required: {total_price}")
                print("You don't have enough money to Rent!")
            else:
                try:
                    sql = "INSERT INTO rented_cars (user_id,car_id,return_date,total_price) VALUES (%s,%s,%s,%s)"
                    delivery_date = datetime.now() + timedelta(days=how_many_day)
                    self.cursor.execute(sql, (user_id, car_id, delivery_date, total_price))

                    self.cursor.execute("UPDATE cars SET is_available = FALSE WHERE car_id = %s", (car_id,))

                    if discount_rate >= total_price:
                        update_discount = "UPDATE users SET discount = discount - %s WHERE user_id = %s"
                        self.cursor.execute(update_discount, (total_price, user_id,))
                    else:
                        update_user_balance = "UPDATE users SET balance = balance - (%s-%s) WHERE user_id = %s"
                        self.cursor.execute(update_user_balance, (total_price, discount_rate, user_id))
                        update_discount = "UPDATE users SET discount = 0 WHERE user_id = %s"

                        self.cursor.execute(update_discount, (user_id,))
                    self.conn.commit()
                    logging.info(f"RENTAL SUCCESSFUL: User {user_id}, Car {car_id}, Total: {total_price}")
                    print("Successfully rented a car!")
                    return True
                except psycopg2.Error as error:
                    self.conn.rollback()
                    logging.error(f"Rental transaction error: {error}")
                    print("An error occurred while renting the car. Transaction cancelled.")
                    return False
        return None

    def return_Car(self, user_id):
        try:
            sql = "SELECT rent_id FROM rented_cars Where user_id = %s AND is_returned = FALSE"
            self.cursor.execute(sql, (user_id,))
            if self.cursor.fetchone():
                how_many_km = int(input("HOW MANY KM DID YOU USE : "))

                self.cursor.execute("SELECT car_id FROM rented_cars WHERE user_id = %s AND is_returned = FALSE",(user_id,))
                id = self.cursor.fetchone()[0]

                self.cursor.execute("UPDATE cars SET car_km = car_km + %s WHERE car_id = %s", (how_many_km, id))
                self.cursor.execute("UPDATE cars SET is_available = TRUE WHERE car_id = %s", (id,))
                self.cursor.execute("UPDATE rented_cars SET is_returned = TRUE WHERE car_id = %s AND user_id = %s",(id, user_id))

                self.conn.commit()
                logging.info(f"RETURN SUCCESSFUL: User {user_id}, Car {id}, Added KM: {how_many_km}")
                print("The car has been successfully returned. Thank you!")
            else:
                print("You don't have a rented car!")
        except Exception as error:
            self.conn.rollback()
            logging.error(f"Return transaction error for User {user_id}: {error}")
            print("An error occurred while returning the car.")

    def list_Cars(self):
        try:
            self.cursor.execute("SELECT * FROM cars ORDER BY 1")
            logging.info("Car list retrieved.")
            return self.cursor.fetchall()
        except psycopg2.Error as error:
            logging.error(f"Error listing cars: {error}")
            print("Error retrieving the car list.")
            return []

    def show_Customers(self):
        try:
            self.cursor.execute("SELECT * FROM users WHERE role = 'customer'")
            logging.info("Customer list retrieved by admin.")
            return self.cursor.fetchall()
        except psycopg2.Error as error:
            logging.error(f"Error listing customers: {error}")
            print("Error retrieving the customer list.")

    def define_Discount(self, customer_id, discount):
        try:
            sql = "UPDATE users SET discount = discount + %s WHERE user_id = %s"
            self.cursor.execute(sql, (discount, customer_id))
            self.conn.commit()
            logging.info(f"Discount defined: User {customer_id}, Amount: {discount}")
            print("Successfully defined discount!")
        except psycopg2.Error as error:
            self.conn.rollback()
            logging.error(f"Error defining discount: {error}")
            print("Error occurred while defining discount.")

    def show_Customer_Info(self, user_id):
        try:
            self.cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
            logging.info(f"Customer info retrieved for User ID: {user_id}")
            return self.cursor.fetchone()
        except psycopg2.Error as error:
            logging.error(f"Error retrieving customer info: {error}")

    def show_Total_Price(self):
        try:
            self.cursor.execute("SELECT SUM(total_price) FROM rented_cars")
            total = self.cursor.fetchone()[0]
            logging.info(f"Total revenue calculated: {total}")
            return total
        except psycopg2.Error as error:
            logging.error(f"Error calculating total revenue: {error}")

    def set_Balance(self, user_id, balance):
        try:
            sql = "UPDATE users SET balance = balance + %s WHERE user_id = %s"
            self.cursor.execute(sql, (balance, user_id))
            self.conn.commit()
            logging.info(f"Balance updated for User {user_id}, Amount: {balance}")
            print("Successfully updated balance!")
        except psycopg2.Error as error:
            logging.error(f"Error setting balance: {error}")
            print("Error occurred while updating balance.")

    def notify_Late_Returns(self):
        try:
            emails = []
            sql = "SELECT user_id FROM rented_cars WHERE is_returned = false AND CURRENT_DATE > DATE(return_date)"
            sql_get_email = "SELECT email FROM users WHERE user_id = %s"
            self.cursor.execute(sql)
            users = self.cursor.fetchall()
            for user in users:
                self.cursor.execute(sql_get_email, (user[0],))
                mail = self.cursor.fetchone()[0]
                emails.append(mail)
            return emails
        except psycopg2.Error as error:
            logging.error(f"Error notifying Late Returns: {error}")
            print("Error occurred while notifying Late Returns.")
            return False

