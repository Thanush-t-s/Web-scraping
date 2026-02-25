import requests, selectorlib, smtplib, ssl, time
import sqlite3

from example import connection

URL = "https://programmer100.pythonanywhere.com/tours/"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'}



class Event:
    def scrape(self,url):
        """Scrape the page source from the url"""
        response = requests.get(url, headers=HEADERS)
        source = response.text
        return source

    def extract(self,source):
        extractor = selectorlib.Extractor.from_yaml_file("extract.yaml")
        value = extractor.extract(source)["tours"]
        return value


class Email:
def send(message):
    host = "smtp.gmail.com"
    port = 465

    username = "app8flask@gmail.com"
    password = "here_goes_your_gmail_password"

    receiver = "app8flask@gmail.com"
    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(host, port, context=context) as server:
        server.login(username, password)
        server.sendmail(username, receiver, message)

    print("Email was sent!")


class Database():
    def __init__(self, database_path):
        # Establish a connection and a cursor
        self.connection = sqlite3.connect(database_path)

    def store(self,extracted):
        row = [item.strip() for item in extracted.split(",")]

        cursor = self.connection.cursor()
        cursor.execute("INSERT INTO Events VALUES (?,?,?)", row)
        connection.commit()


    def read(self,extracted):
        row = extracted.split(",")
        row = [item.strip() for item in row]
        band, city, date = row
        cursor = self.connection.cursor()

        cursor.execute("SELECT * FROM Events WHERE Band=? AND City=? AND Date=?", (band,city,date))
        rows = cursor.fetchall()
        return rows

event = Event()

if __name__ == "__main__":
    while True:
        scraped = event.scrape(URL)
        extracted = event.extract(scraped)
        print(extracted)


        if extracted != "No upcoming tours":
            database = Database(database_path="data.db")
            row = database.read(extracted)
            if not row:
                email = Email()
                database.store(extracted)
                email.send(message="Hey, new event was found!")
        time.sleep(2)