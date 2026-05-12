class Car:
    def __init__(self, brand, model, year,km,fuel,gear,price):
        self.brand = brand
        self.model = model
        self.year = year
        self.km = km
        self.fuel = fuel
        self.gear = gear
        self.price = price

    def __str__(self):
        return f"{self.brand} {self.model} ({self.year}) - {self.km} km - {self.price} TL"

class User:
    def __init__(self, firstname, lastname,email,password,balance):
        self.firstname = firstname
        self.lastname = lastname
        self.email = email
        self.password = password
        self.role = "customer"
        self.discount = 0
        self.balance = balance

    def __str__(self):
        return f"{self.firstname} {self.lastname} - Role: {self.role.upper()} - Balance: {self.balance} TL"

