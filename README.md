# Description:
Create a simple Todo List application that runs in Command Line Interface (CLI).
The application must be able to add, view, edit, and delete tasks.

## Minimum Requirements:
1. Display list of saved tasks 
2. Add new tasks 
3. Delete tasks by ID or order
4. Mark tasks as completed

## Teknologi:
- Language: Python
- Database: PostgreSQL

## Bonus Features (Optional features for extra points):
1. Permanent data storage to files
2. Filter features (e.g., display only incomplete tasks)
3. User-friendly CLI display (using tabulate, rich, etc.)
4. Clean code structure with functions and OOP modularization
5. Error handling for user input

## Note
1. Logging module -> tracking events that happen when some software runs.
2. SQLAlchemy is perfect for the situations when a developer does not only need an ORM to interact with the database, but would also like the comfort of choosing the database type.
3. psycopg2 will suit well for developers who are in search of simple and efficient instrument that works specifically with PostgreSQL.

# How to Run the Application
## Database Configuration
Rename db_config_exp.py file to db_config.py and adjust it according to your created database:

## Create Virtual Environment
```angular2html
# Create virtual environment
python -m venv venv         #windows
python3 -m venv venv        #mac/linux
# Activate virtual environment
venv\Scripts\activate       #windows
source venv/bin/activate    #mac/linux
```

## Install Dependencies
```angular2html
pip install -r requirements.txt
```

## Run the Program
```angular2html
# Create database tables
python database.py
# Run the todo application
python todo.py
```