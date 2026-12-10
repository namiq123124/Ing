import pymysql

def connect_database():
    conn = pymysql.connect(
        user='root',
        password='3r43m@2008_A',
        host='localhost'
    )
    cursor = conn.cursor()

    cursor.execute('CREATE DATABASE IF NOT EXISTS veb')
    cursor.execute("use veb")
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(20), surname VARCHAR(20), username VARCHAR(60), password VARCHAR(20))")
    return cursor, conn