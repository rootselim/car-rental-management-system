from database import DatabaseManager
from moduls import Car,User
from email_service import EmailService
import sys

email_service =  EmailService()
db = DatabaseManager()
car_id = []

def list_available_car():
    cars = db.list_Cars()
    print(f"{'CAR ID':<20} | {'BRAND':<20} | {'MODEL':<20} | {'YEAR':<20} | {'KM':<20} | {'FUEL':<20} | {'GEAR':<20} | {'DAILY RATE':<20}\n")
    for item in cars:
        car_id.append(item[0])
        if item[7]:
            print(f"{item[0]:<20} | {item[1]:<20} | {item[2]:<20} | {item[3]:<20} | {item[4]:<20} | {item[5]:<20} | {item[6]:<20} | {item[8]:<20}TL")
        else:
            continue

def admin_panel():
    print("""

    1 - DEFINE DISCOUNT TO CUSTOMER
    2 - ADD NEW CAR    
    3 - SHOW TOTAL PRICE
    4 - SHOW CUSTOMER LIST
    5 - NOTIFY LATE RETURNS
    6 - EXIT
    """)
    select = int(input("Select your option : "))
    return select


def customer_panel():
    print("""
    1 - LIST CAR
    2 - RENT A CAR
    3 - RETURN A CAR
    4 - SHOW MY_INFO
    5 - SEARCH BY CAR PROPERTIES
    6 - SET BALANCE
    7 - EXIT
    """)

    select = int(input("Select your option : "))
    return select



user = None
while True:

    choose = int(input("""
    1-LOG IN   
    2-REGISTER   
    3-EXIT :"""))

    if choose == 1:
        email = input("Enter your email : ")
        password = input("Enter your password : ")
        user = db.login(email,password)


    elif choose == 2:
        print("You redirect to create a new account...")
        while True:
            firstname = input("Enter your first name : ")
            lastname = input("Enter your last name : ")
            email = input("Enter your email : ")
            password = input("Enter your password : ")
            while True:
                try:
                    balance = int(input("Enter your balance : "))
                    break
                except ValueError as e:
                    print("Balance must be Integer.Try Again!", e)
            new_user = User(firstname,lastname,email,password,balance)
            result = db.add_new_user(new_user)
            if result:
                email_service.welcome_email(new_user)
                break
            else:
                continue


    elif choose == 3:
        print("GOODBYE!")
        break


    else:
        print("Invalid input")
        continue


    if user:
        if user[5].lower() == "admin":
            print("WELCOME TO ADMIN PANEL,", user[1], "!")
            while True:
                selected_option = admin_panel()

                if selected_option == 1:
                    customers = db.show_Customers()
                    print(f"{'CUSTOMER ID':<20} | {'NAME':<20} | {'LASTNAME':<20}")
                    for item in customers:
                        print(f"{item[0]:<20} | {item[1]:<20} | {item[2]:<20}")
                    while True:
                        try:
                            selected_id = int(input("Select customer by id : "))
                            discount = int(input("Enter discount : "))
                            break
                        except ValueError as e:
                            print("Balance must be Integer.Try Again!", e)

                    db.define_Discount(selected_id,discount)


                elif selected_option == 2:
                    brand = input("Enter car brand : ")
                    model = input("Enter car model : ")
                    while True:
                        try:
                            year = int(input("Enter car year : "))
                            km = int(input("Enter car km : "))
                            break
                        except ValueError as e:
                            print("Balance must be Integer.Try Again!", e)
                    fuel = input("Enter car fuel : ")
                    gear = input("Enter car gear : ")
                    price = int(input("Enter car price : "))
                    new_car = Car(brand,model,year,km,fuel,gear,price)
                    result = db.add_new_car(new_car,user[5])
                    if result:
                        print("New car added successfully!")


                elif selected_option == 3:
                    total_price = db.show_Total_Price()
                    print("TOTAL PRICE : {}".format(total_price))

                elif selected_option == 4:
                    customers = db.show_Customers()
                    print(f"{'CUSTOMER ID':<20} | {'NAME':<20} | {'LASTNAME':<20}")
                    for item in customers:
                        print(f"{item[0]:<20} | {item[1]:<20} | {item[2]:<20}")

                elif selected_option == 5:
                    is_there_late_return = False
                    emails = db.notify_Late_Returns()
                    if len(emails)>0:
                        is_there_late_return = True

                    if is_there_late_return:
                        for email in emails:
                            email_service.send_email(email)
                    else:
                        print("There are no overdue cars.")

                elif selected_option == 6:
                    break
                else:
                    print("Invalid input")


        elif user[5].lower() == "customer":
            print("WELCOME TO CUSTOMER PANEL,", user[1], "!")

            while True:
                selected_option = customer_panel()
                if selected_option == 1:
                    list_available_car()


                elif selected_option == 2:
                    list_available_car()
                    rented = False
                    while True:
                        try:
                            selected_car = int(input("SELECT CAR ID FOR RENT : "))
                            day = int(input("HOW MANY DAY WOULD YOU LIKE TO RENT : "))
                            break
                        except ValueError as e:
                            print("Values must be Integer.Try Again!", e)
                    if selected_car in car_id:
                        result = db.rent_a_Car(user[0],selected_car,day)
                        rented = result
                    else:
                        print("CAR NOT FOUND")
                    if rented:
                        email_service.thanks_for_rent(user[1],user[3])


                elif selected_option == 3:
                    db.return_Car(user[0])


                elif selected_option == 4:
                    user_info = db.show_Customer_Info(user[0])
                    print(f"{'USER ID':<20} | {'FIRST NAME':<20} | {'LAST NAME':<20} | {'EMAIL':<20} | {'ROLE':<20} | {'DISCOUNT':<20} | {'BALANCE':<20}\n")
                    print(f"{user_info[0]:<20} | {user_info[1]:<20} | {user_info[2]:<20} | {user_info[3]:<20} | {user_info[5]:<20} | {user_info[6]:<20} | {user_info[7]:<20}\n")

                elif selected_option == 5:
                    property_id = 0
                    while True:
                        try:
                            select_property = int(input("Select property : 1 - KM  2 - NAME  3 - GEAR "))
                            property_id = select_property
                            break
                        except ValueError as e:
                            print("Values must be Integer.Try Again!", e)

                    if select_property == 1:
                        value = db.search_car_by_properties("km")
                        for i in value:
                            print(f"{i[0]:<20} | {i[1]:<20} | {i[2]:<20} | {i[3]:<20} | {i[4]:<20} | {i[5]:<20} | {i[6]:<20} | {i[7]:<20}")

                    elif select_property == 2:
                        value = db.search_car_by_properties("car name")
                        for i in value:
                            print(f"{i[0]:<20} | {i[1]:<20} | {i[2]:<20} | {i[3]:<20} | {i[4]:<20} | {i[5]:<20} | {i[6]:<20} | {i[7]:<20}")


                    elif select_property == 3:
                        value = db.search_car_by_properties("gear")
                        for i in value:
                            print(f"{i[0]:<20} | {i[1]:<20} | {i[2]:<20} | {i[3]:<20} | {i[4]:<20} | {i[5]:<20} | {i[6]:<20} | {i[7]:<20}")

                    else:
                        print("Invalid input")

                elif selected_option == 6:
                    while True:
                        try:
                            balance = int(input("Enter BALANCE : "))
                            if balance <= 0:
                                print("BALANCE MUST BE POSITIVE")
                            else:
                                db.set_Balance(user[0],balance)
                        except ValueError as e:
                            print("Values must be Integer.Try Again!", e)
                elif selected_option == 7:
                    break

        else:
            print("CRITICAL DATABASE ERROR.SYSTEM SHUTTING DOWN")
            if db.cursor:
                db.cursor.close()
            if db.conn:
                db.conn.close()
            sys.exit("EMERGENCY SHUTTING DOWN WORKING")
















