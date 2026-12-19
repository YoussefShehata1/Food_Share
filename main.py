import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# The project has three layers in three folders:
#   database/  the SQLite layer      (database/database.py)
#   backend/   the rules and messages (backend/backend.py)
#   forms/     the screens           (forms/loginform.py and the other forms)
# Adding the three folders to the path lets every file use a simple import.
sys.path.insert(0, os.path.join(BASE_DIR, 'forms'))
sys.path.insert(0, os.path.join(BASE_DIR, 'backend'))
sys.path.insert(0, os.path.join(BASE_DIR, 'database'))

import backend

backend.prepareDatabase()

import loginform
