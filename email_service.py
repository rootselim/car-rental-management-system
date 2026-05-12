import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

class EmailService:
    def __init__(self):
        self.sender_address = str(os.getenv("EMAIL_ADDRESS"))
        self.smtp_server = "smtp-relay.brevo.com"
        self.smtp_user = "aada4f001@smtp-brevo.com"
        self.smtp_port = 587
        self.password = str(os.getenv("EMAIL_APP_PASSWORD"))

    def welcome_email(self,user):
        text = """
            WELCOME TO MY RENT A CAR PROJECT.
        """
        msg = MIMEText(text, "plain")
        msg['Subject'] = "Welcome to My PROJECT"
        msg['From'] = self.sender_address
        msg['To'] = user.email
        self.execute(msg)

    def thanks_for_rent(self,first_name,email):
        text = """
        DEAR {},
        THANK YOU FOR CHOOSING US.
        Rental successful.
        """.format(first_name)
        msg = MIMEText(text, "plain")
        msg['Subject'] = "THANK YOU FOR CHOOSING US "
        msg['From'] = self.sender_address
        msg['To'] = email
        self.execute(msg)


    def send_email(self,email):
        text = """
            Dear Customer,
            According to our records, the return period for your rented vehicle has expired. Our system indicates that the vehicle has not yet been returned to our branch.
            Please be advised that late returns are subject to additional daily charges as per our rental agreement. We kindly request that you return the vehicle immediately to avoid any further fees.
            If you have already returned the vehicle, please disregard this notice. If you wish to extend your rental period or have encountered an unexpected issue, please contact our support team as soon as possible.
            Thank you for your prompt attention to this matter.
            Sincerely,
            Rent A Car Management    
        """
        msg = MIMEText(text, "plain")
        msg['Subject'] = "URGENT: Overdue Vehicle Return Notice"
        msg['From'] = self.sender_address
        msg["To"]  = email
        self.execute(msg)

    def execute(self,msg):
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.password)
                server.sendmail(self.sender_address, msg["To"], msg.as_string())
                server.quit()
        except Exception as e:
            print(e)
            print("Email Service Error")

