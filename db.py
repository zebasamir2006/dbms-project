import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Zeba@123",
        database="vehicle_rental"
    )