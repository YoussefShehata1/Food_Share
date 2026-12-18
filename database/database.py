# database/database.py
# Layer 1 - the database layer.
# This file only talks to SQLite: connect, cursor, execute, commit, close.
# One plain function per query. No rules, no decisions, no messages.

import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'foodshare.db')


def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute('PRAGMA foreign_keys = ON')
    return con


def createTables():
    con = connect()
    cursor = con.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        userID INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS food (
        foodID INTEGER PRIMARY KEY AUTOINCREMENT,
        userID INTEGER NOT NULL,
        foodName TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        expiryDate TEXT NOT NULL,
        status TEXT DEFAULT 'Pending',
        FOREIGN KEY(userID) REFERENCES users(userID)
    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS reservations (
        reservationID INTEGER PRIMARY KEY AUTOINCREMENT,
        foodID INTEGER NOT NULL,
        userID INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        reservationDate TEXT NOT NULL,
        FOREIGN KEY(foodID) REFERENCES food(foodID),
        FOREIGN KEY(userID) REFERENCES users(userID)
    )''')
    columns = cursor.execute('PRAGMA table_info(food)').fetchall()
    column_names = [row[1] for row in columns]
    if 'status' not in column_names:
        cursor.execute("ALTER TABLE food ADD COLUMN status TEXT DEFAULT 'Approved'")
    con.commit()
    con.close()


# ---------------------------- users ----------------------------

def insertUser(name, email, password, role):
    con = connect()
    cursor = con.cursor()
    cursor.execute('INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)',
                   (name, email, password, role))
    con.commit()
    con.close()


def selectUserByEmail(email):
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT userID,name,password,role FROM users WHERE email=?', (email,))
    data = cursor.fetchone()
    con.close()
    return data


def selectUserByID(userID):
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT userID,name,email,role FROM users WHERE userID=?', (userID,))
    data = cursor.fetchone()
    con.close()
    return data


def selectNonAdminUsers():
    con = connect()
    cursor = con.cursor()
    cursor.execute("SELECT userID,name,email,role FROM users WHERE role!='Admin' ORDER BY userID")
    data = cursor.fetchall()
    con.close()
    return data


def countUsers():
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT COUNT(*) FROM users')
    total = cursor.fetchone()[0]
    con.close()
    return total


def countUsersByRole(role):
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT COUNT(*) FROM users WHERE role=?', (role,))
    total = cursor.fetchone()[0]
    con.close()
    return total


def deleteUser(userID):
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT foodID FROM food WHERE userID=?', (userID,))
    food_rows = cursor.fetchall()
    for row in food_rows:
        cursor.execute('DELETE FROM reservations WHERE foodID=?', (row[0],))
    cursor.execute('DELETE FROM reservations WHERE userID=?', (userID,))
    cursor.execute('DELETE FROM food WHERE userID=?', (userID,))
    cursor.execute('DELETE FROM users WHERE userID=?', (userID,))
    con.commit()
    con.close()


# ---------------------------- food ----------------------------

def insertFood(userID, foodName, quantity, expiryDate, status):
    con = connect()
    cursor = con.cursor()
    cursor.execute('''INSERT INTO food(userID,foodName,quantity,expiryDate,status)
                      VALUES(?,?,?,?,?)''', (userID, foodName, quantity, expiryDate, status))
    con.commit()
    con.close()


def selectFoodByProvider(userID):
    con = connect()
    cursor = con.cursor()
    cursor.execute('''SELECT foodID,foodName,quantity,expiryDate,status
                      FROM food WHERE userID=? ORDER BY foodID DESC''', (userID,))
    data = cursor.fetchall()
    con.close()
    return data


def selectFoodByID(foodID):
    con = connect()
    cursor = con.cursor()
    cursor.execute('''SELECT foodID,userID,foodName,quantity,expiryDate,status
                      FROM food WHERE foodID=?''', (foodID,))
    data = cursor.fetchone()
    con.close()
    return data


def selectFoodWithProvider():
    con = connect()
    cursor = con.cursor()
    cursor.execute('''SELECT food.foodID,food.foodName,food.quantity,food.expiryDate,
                             users.name,food.status
                      FROM food JOIN users ON food.userID=users.userID
                      ORDER BY food.foodID DESC''')
    data = cursor.fetchall()
    con.close()
    return data


def updateFood(foodID, foodName, quantity, expiryDate, status):
    con = connect()
    cursor = con.cursor()
    cursor.execute('''UPDATE food SET foodName=?,quantity=?,expiryDate=?,status=?
                      WHERE foodID=?''', (foodName, quantity, expiryDate, status, foodID))
    con.commit()
    con.close()


def updateFoodStatus(foodID, status):
    con = connect()
    cursor = con.cursor()
    cursor.execute('UPDATE food SET status=? WHERE foodID=?', (status, foodID))
    con.commit()
    con.close()


def reduceFoodQuantity(foodID, quantity):
    con = connect()
    cursor = con.cursor()
    cursor.execute('UPDATE food SET quantity=quantity-? WHERE foodID=?', (quantity, foodID))
    con.commit()
    con.close()


def deleteFood(foodID):
    con = connect()
    cursor = con.cursor()
    cursor.execute('DELETE FROM reservations WHERE foodID=?', (foodID,))
    cursor.execute('DELETE FROM food WHERE foodID=?', (foodID,))
    con.commit()
    con.close()


def countFood():
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT COUNT(*) FROM food')
    total = cursor.fetchone()[0]
    con.close()
    return total


def countFoodByStatus(status):
    con = connect()
    cursor = con.cursor()
    cursor.execute('SELECT COUNT(*) FROM food WHERE status=?', (status,))
    total = cursor.fetchone()[0]
    con.close()
    return total


# ---------------------------- reservations ----------------------------

def insertReservation(foodID, userID, quantity, reservationDate):
    con = connect()
    cursor = con.cursor()
    cursor.execute('''INSERT INTO reservations(foodID,userID,quantity,reservationDate)
                      VALUES(?,?,?,?)''', (foodID, userID, quantity, reservationDate))
    con.commit()
    con.close()


def selectReservationsByUser(userID):
    con = connect()
    cursor = con.cursor()
    cursor.execute('''SELECT food.foodName,reservations.quantity,reservations.reservationDate
                      FROM reservations JOIN food ON reservations.foodID=food.foodID
                      WHERE reservations.userID=?
                      ORDER BY reservations.reservationID DESC''', (userID,))
    data = cursor.fetchall()
    con.close()
    return data


def selectAllReservations():
    con = connect()
    cursor = con.cursor()
    cursor.execute('''SELECT reservations.reservationID,food.foodName,users.name,
                             reservations.quantity,reservations.reservationDate
                      FROM reservations JOIN food ON reservations.foodID=food.foodID
                      JOIN users ON reservations.userID=users.userID
                      ORDER BY reservations.reservationID DESC''')
    data = cursor.fetchall()
    con.close()
    return data
