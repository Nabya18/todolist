import argparse
import configparser
from pathlib import Path
import psycopg2
import datetime

TEMPLATE_CONFIG = """
[db]
hostname = localhost
port = 5432
database = task_manager_db
username = your_username
password = your_password
"""

def load_config(path):
    cfg = configparser.ConfigParser()
    cfg.read(path)
    db = cfg['db']
    return {
        'hostname': db.get('hostname'),
        'port': db.get('port'),
        'database': db.get('database'),
        'username': db.get('username'),
        'password': db.get('password')
    }

class Todo:
    DEFAULT_PATHS = [Path.cwd() / "env.conf"]

    def __init__(self):
        self.config_path = self.DEFAULT_PATHS[0]
        self.config = load_config(self.DEFAULT_PATHS[0])
        self.conn = None
        self.cur = None

    def connect(self):
        try:
            self.conn = psycopg2.connect(
                database=self.config["database"],
                user=self.config["username"],
                password=self.config["password"],
                host=self.config["hostname"],
                port=self.config["port"]
            )
            self.cur = self.conn.cursor()
        except Exception as error:
            print(f"Error connecting to database: {error}")
            raise

    def list_tasks(self):
        print("Tasks: ")
        print("=" * 60)
        self.cur.execute("SELECT id, name, description FROM task WHERE is_done = FALSE ORDER BY created_at")
        tasks = self.cur.fetchall()

        if tasks:
            for index, (tid, name, desc) in enumerate(tasks, start=1):
                print(f"{index}. {name} - {desc}")
                print("-" * 60)
        else:
            print("No tasks found")
            print("-" * 60)

    def add_task(self):
        task_name = input("Enter task name: ")
        task_description = input("Enter task description: ").strip()

        if not task_description:
            task_description = f"Description for {task_name}"

        self.cur.execute("INSERT INTO task (name, description, is_done, created_at) VALUES (%s, %s, %s, %s)",
                    (task_name, task_description, False, datetime.datetime.now()))
        self.conn.commit()

        print(f"Task {task_name} has been added to database")
        print("=" * 60)

    def remove_task(self):
        self.cur.execute("SELECT id, name, description FROM task WHERE is_done = FALSE ORDER BY created_at")
        tasks = self.cur.fetchall()

        if not tasks:
            print("No tasks found")
            print("-" * 60)
            return

        print("Tasks: ")
        print("=" * 60)
        for index, (tid, name, desc) in enumerate(tasks, start=1):
            print(f"{index}. {name} - {desc}")
            print("-" * 60)

        try:
            task_index = int(input("Enter task to remove: ")) - 1
            if 0 <= task_index < len(tasks):
                task_remove = tasks[task_index][0]
                self.cur.execute("DELETE FROM task WHERE id = %s", (task_remove,))
                self.conn.commit()
                print(f"Task {task_remove} has been removed from database")
            else:
                print("Task not found")
        except ValueError:
            print("Enter a valid choice")

    def mark_task_done(self):
        self.cur.execute("SELECT id, name, description FROM task WHERE is_done = FALSE ORDER BY created_at")
        tasks = self.cur.fetchall()

        if not tasks:
            print("No tasks found")
            print("-" * 60)
            return

        print("Tasks: ")
        print("=" * 60)
        for index, (tid, name, desc) in enumerate(tasks, start=1):
            print(f"{index}. {name} - {desc}")
            print("-" * 60)

        try:
            task_index = int(input("Enter task task: ")) - 1

            if 0 <= task_index < len(tasks):
                task_done = tasks[task_index][0]
                completed_at = datetime.datetime.now()

                self.cur.execute("UPDATE task SET is_done = TRUE WHERE id = %s", (task_done,))
                self.cur.execute("INSERT INTO donetask(task_id, created_at) VALUES (%s, %s)",
                            (task_done, completed_at))
                self.conn.commit()
                print(f"Task {task_done} has been marked as done")
            else:
                print("Task not found")
        except ValueError:
            print("Task not found")

    def list_done_tasks(self):
        print("Task marked done")
        print("=" * 60)
        self.cur.execute("""
            SELECT t.id, t.name, t.description
            FROM donetask d
            JOIN task t ON t.id = d.task_id
            ORDER BY d.created_at DESC
        """)
        done = self.cur.fetchall()

        if not done:
            print("No tasks found")
        else:
            for index, (tid, name, desc) in enumerate(done, start=1):
                print(f"{index}. {name} - {desc}")
                print("-" * 60)

    def show_summary(self):
        print("Exit and save to database")

        self.cur.execute("SELECT COUNT(*) FROM task WHERE is_done = FALSE")
        pending_count = self.cur.fetchall()[0]

        self.cur.execute("SELECT COUNT(*) FROM task WHERE is_done = TRUE")
        done_pending_count = self.cur.fetchall()[0]

        print("=" * 60)
        print(f"Pending tasks: {pending_count[0]}")
        print(f"Done tasks: {done_pending_count[0]}")

    def show_menu(self):
        print("1. list task")
        print("2. add task")
        print("3. remove task")
        print("4. Task marked done")
        print("5. list done")
        print("6. Exit and save to database")

    def get_user_choice(self):
        try:
            choice = int(input("Enter your choice: "))
            return choice
        except ValueError:
            print("Enter a valid choice")
            return None

    def run(self):
        try:
            self.connect()

            while True:
                self.show_menu()
                choice = self.get_user_choice()

                if choice is None:
                    continue

                if choice == 1:
                    self.list_tasks()
                elif choice == 2:
                    self.add_task()
                elif choice == 3:
                    self.remove_task()
                elif choice == 4:
                    self.mark_task_done()
                elif choice == 5:
                    self.list_done_tasks()
                elif choice == 6:
                    self.show_summary()
                    break
                else:
                    print("Invalid choice")

        except Exception as error:
            print(f"Error: {error}")
            if self.conn:
                self.conn.rollback()

        finally:
            if self.cur is not None:
                self.cur.close()
            if self.conn is not None:
                self.conn.close()

def main():
    todo = Todo()
    todo.run()

if __name__ == "__main__":
    main()