# backend/backend.py
# Layer 2 - the backend layer.
# Every rule and every user-facing message lives here.
# It calls the database functions and never runs SQL itself.

from datetime import date
import database

# ---------------------------- messages ----------------------------

MSG_ENTER_CREDENTIALS = 'Please enter your email and password'
MSG_WRONG_LOGIN = 'Incorrect email or password'
MSG_FILL_ALL = 'Please fill in all fields'
MSG_INVALID_EMAIL = 'Please enter a valid email address'
MSG_PASSWORD_MISMATCH = 'Passwords do not match'
MSG_PASSWORD_SHORT = 'Password must be at least 6 characters'
MSG_EMAIL_TAKEN = 'This email is already registered'
MSG_ADMIN_REGISTER = 'Admin accounts cannot be registered'
MSG_REGISTERED = 'Account created successfully. You can now sign in.'
MSG_FILL_DONATION = 'Please fill in all donation details'
MSG_INVALID_DONATION = 'Enter a positive quantity and a valid future date (YYYY-MM-DD)'
MSG_DONATION_ADDED = 'Donation submitted. It will appear after admin approval.'
MSG_FILL_UPDATE = 'Enter the updated donation details'
MSG_INVALID_UPDATE = 'Check the quantity and expiry date'
MSG_NOT_OWNER = 'You can only change your own donations'
MSG_NO_SUCH_FOOD = 'This donation no longer exists'
MSG_DONATION_UPDATED = 'Updated. The donation is waiting for admin approval again.'
MSG_INVALID_RESERVE = 'Enter a valid quantity to reserve'
MSG_RESERVE_FAILED = 'Not enough food is available or the item has expired'
MSG_RESERVED = 'Food reserved successfully'
MSG_APPROVED = 'Donation approved. It is now visible to beneficiaries.'
MSG_REJECTED = 'Donation rejected.'
MSG_ADMIN_DELETE = 'Admin accounts cannot be deleted'
MSG_USER_DELETED = 'User account deleted'
MSG_NO_RESERVATIONS = 'You have no reservations yet.'

DEFAULT_ADMIN_NAME = 'Administrator'
DEFAULT_ADMIN_EMAIL = 'admin@foodshare.com'
DEFAULT_ADMIN_PASSWORD = 'admin123'
DEFAULT_ADMIN_ROLE = 'Admin'

VALID_ROLES = ('Provider', 'Beneficiary')


# ---------------------------- small helpers ----------------------------

def toNumber(text):
    # Turns a text from the screen into a whole number, or None when it is not one.
    try:
        return int(str(text).strip())
    except (TypeError, ValueError):
        return None


def readQuantityAndDate(quantityText, expiryText):
    # Returns (quantity, 'YYYY-MM-DD') or (None, None) when the values break the rules.
    try:
        quantity = int(str(quantityText).strip())
        expiry = date.fromisoformat(str(expiryText).strip())
    except (TypeError, ValueError):
        return None, None
    if quantity <= 0:
        return None, None
    if expiry < date.today():
        return None, None
    return quantity, expiry.isoformat()


def today():
    return date.today().isoformat()


# ---------------------------- setup ----------------------------

def prepareDatabase():
    # Creates the tables and makes sure the fixed admin account exists.
    database.createTables()
    if database.selectUserByEmail(DEFAULT_ADMIN_EMAIL) is None:
        database.insertUser(DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL,
                            DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_ROLE)


# ---------------------------- accounts ----------------------------

def registerUser(name, email, password, confirmPassword, role):
    name = name.strip()
    email = email.strip().lower()
    if name == '' or email == '' or password == '' or confirmPassword == '':
        return False, MSG_FILL_ALL, 'warning'
    if '@' not in email or '.' not in email:
        return False, MSG_INVALID_EMAIL, 'warning'
    if password != confirmPassword:
        return False, MSG_PASSWORD_MISMATCH, 'error'
    if len(password) < 6:
        return False, MSG_PASSWORD_SHORT, 'error'
    if role not in VALID_ROLES:
        return False, MSG_ADMIN_REGISTER, 'error'
    if database.selectUserByEmail(email) is not None:
        return False, MSG_EMAIL_TAKEN, 'error'
    database.insertUser(name, email, password, role)
    return True, MSG_REGISTERED, 'info'


def checkLoginFields(email, password):
    if email.strip() == '' or password == '':
        return False, MSG_ENTER_CREDENTIALS
    return True, ''


def loginUser(email, password):
    email = email.strip().lower()
    if email == '' or password == '':
        return False, MSG_ENTER_CREDENTIALS, None
    row = database.selectUserByEmail(email)
    if row is None or row[2] != password:
        return False, MSG_WRONG_LOGIN, None
    user = (row[0], row[1], row[3])
    return True, '', user


def deleteUserAccount(userID):
    number = toNumber(userID)
    if number is None:
        return False, 'User not found', 'error'
    row = database.selectUserByID(number)
    if row is None:
        return False, 'User not found', 'error'
    if row[3] == DEFAULT_ADMIN_ROLE:
        return False, MSG_ADMIN_DELETE, 'error'
    database.deleteUser(number)
    return True, MSG_USER_DELETED, 'info'


def getUsers(role='All'):
    rows = database.selectNonAdminUsers()
    if role == 'All':
        return rows
    result = []
    for row in rows:
        if row[3] == role:
            result.append(row)
    return result


def getStatistics():
    users = database.countUsers() - database.countUsersByRole(DEFAULT_ADMIN_ROLE)
    providers = database.countUsersByRole('Provider')
    beneficiaries = database.countUsersByRole('Beneficiary')
    donations = database.countFood()
    pending = database.countFoodByStatus('Pending')
    return users, providers, beneficiaries, donations, pending


# ---------------------------- donations ----------------------------

def addDonation(userID, foodName, quantityText, expiryText):
    foodName = foodName.strip()
    if foodName == '' or str(quantityText).strip() == '' or str(expiryText).strip() == '':
        return False, MSG_FILL_DONATION, 'warning'
    quantity, expiry = readQuantityAndDate(quantityText, expiryText)
    if quantity is None:
        return False, MSG_INVALID_DONATION, 'error'
    database.insertFood(userID, foodName, quantity, expiry, 'Pending')
    return True, MSG_DONATION_ADDED, 'info'


def updateDonation(userID, foodID, foodName, quantityText, expiryText):
    number = toNumber(foodID)
    food = None
    if number is not None:
        food = database.selectFoodByID(number)
    if food is None:
        return False, MSG_NO_SUCH_FOOD, 'error'
    if food[1] != userID:
        return False, MSG_NOT_OWNER, 'error'
    foodName = foodName.strip()
    if foodName == '' or str(quantityText).strip() == '' or str(expiryText).strip() == '':
        return False, MSG_FILL_UPDATE, 'warning'
    quantity, expiry = readQuantityAndDate(quantityText, expiryText)
    if quantity is None:
        return False, MSG_INVALID_UPDATE, 'error'
    database.updateFood(number, foodName, quantity, expiry, 'Pending')
    return True, MSG_DONATION_UPDATED, 'info'


def deleteDonation(userID, foodID):
    number = toNumber(foodID)
    food = None
    if number is not None:
        food = database.selectFoodByID(number)
    if food is None:
        return False, MSG_NO_SUCH_FOOD, 'error'
    if food[1] != userID:
        return False, MSG_NOT_OWNER, 'error'
    database.deleteFood(number)
    return True, '', 'none'


def getProviderDonations(userID):
    return database.selectFoodByProvider(userID)


def getAllDonations():
    return database.selectFoodWithProvider()


def getAvailableFood():
    # Approved, not expired and still in stock, sorted by the closest expiry date.
    rows = database.selectFoodWithProvider()
    available = []
    for row in rows:
        foodID, foodName, quantity, expiryDate, providerName, status = row
        if status == 'Approved' and quantity > 0 and expiryDate >= today():
            available.append((foodID, foodName, quantity, expiryDate, providerName))
    available.sort(key=lambda row: row[3])
    return available


def approveDonation(foodID):
    number = toNumber(foodID)
    if number is None or database.selectFoodByID(number) is None:
        return False, MSG_NO_SUCH_FOOD, 'error'
    database.updateFoodStatus(number, 'Approved')
    return True, MSG_APPROVED, 'info'


def rejectDonation(foodID):
    number = toNumber(foodID)
    if number is None or database.selectFoodByID(number) is None:
        return False, MSG_NO_SUCH_FOOD, 'error'
    database.updateFoodStatus(number, 'Rejected')
    return True, MSG_REJECTED, 'info'


def deleteDonationAsAdmin(foodID):
    number = toNumber(foodID)
    if number is None or database.selectFoodByID(number) is None:
        return False, MSG_NO_SUCH_FOOD, 'error'
    database.deleteFood(number)
    return True, '', 'none'


# ---------------------------- reservations ----------------------------

def reserveFood(userID, foodID, quantityText):
    number = toNumber(foodID)
    quantity = toNumber(quantityText)
    if quantity is None or quantity <= 0:
        return False, MSG_INVALID_RESERVE, 'error'
    if number is None:
        return False, MSG_RESERVE_FAILED, 'error'
    food = database.selectFoodByID(number)
    if food is None:
        return False, MSG_RESERVE_FAILED, 'error'
    if food[5] != 'Approved':
        return False, MSG_RESERVE_FAILED, 'error'
    if food[4] < today():
        return False, MSG_RESERVE_FAILED, 'error'
    if food[3] < quantity:
        return False, MSG_RESERVE_FAILED, 'error'
    database.insertReservation(number, userID, quantity, today())
    database.reduceFoodQuantity(number, quantity)
    return True, MSG_RESERVED, 'info'


def getMyReservations(userID):
    return database.selectReservationsByUser(userID)


def getAllReservations():
    return database.selectAllReservations()


def getReservationsText(userID):
    rows = database.selectReservationsByUser(userID)
    if len(rows) == 0:
        return MSG_NO_RESERVATIONS
    message = ''
    for row in rows:
        message += row[0] + '  |  Quantity: ' + str(row[1]) + '  |  Date: ' + row[2] + '\n'
    return message
