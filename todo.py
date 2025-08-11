import psycopg2
from db_config import hostname, username, password, database, port_id
import datetime

def seed_data():

    conn = None
    cur = None

    try:
        conn = psycopg2.connect(database=database, user=username, password=password, host=hostname, port=port_id)
        cur = conn.cursor()

        while True:
            print("1. list task")
            print("2. add task")
            print("3. remove task")
            print("4. Task marked done")
            print("5. list done")
            print("6. Exit and save to database")

            try:
                choice = int(input("Enter your choice: "))
            except ValueError:
                print("Enter a valid choice")
                continue

            if choice==1:
                print("Tasks: ")
                print("=" * 60)
                cur.execute("SELECT id, name, description FROM task WHERE is_done = FALSE ORDER BY created_at")
                tasks = cur.fetchall()

                if tasks:
                    for index, (tid, name, desc) in enumerate(tasks, start=1):
                        print(f"{index}. {name} - {desc}")
                        print("-" * 60)
                else:
                    print("No tasks found")
                    print("-" * 60)

            elif choice==2:
                task_name = input("Enter task name: ")
                task_description = input("Enter task description: ").strip()

                if not task_description:
                    task_description = f"Description for {task_name}"

                cur.execute("INSERT INTO task (name, description, is_done, created_at) VALUES (%s, %s, %s, %s)",
                            (task_name, task_description, False, datetime.datetime.now()))
                conn.commit()

                print(f"Task {task_name} has been added to database")
                print("=" * 60)

            elif choice==3:
                cur.execute("SELECT id, name, description FROM task WHERE is_done = FALSE ORDER BY created_at")
                tasks = cur.fetchall()

                if not tasks:
                    print("No tasks found")
                    print("-" * 60)
                    continue

                print("Tasks: ")
                print("=" * 60)
                for index, (tid, name, desc) in enumerate(tasks, start=1):
                    print(f"{index}. {name} - {desc}")
                    print("-" * 60)

                try:
                    task_index = int(input("Enter task to remove: ")) - 1
                    if 0 <= task_index < len(tasks):
                        task_remove = tasks[task_index][0]
                        cur.execute("DELETE FROM task WHERE id = %s", (task_remove,))
                        conn.commit()

                        print(f"Task {task_remove} has been removed from database")

                    else:
                        print("Task not found")

                except ValueError:
                    print("Enter a valid choice")
                    continue


            elif choice==4:
                cur.execute("SELECT id, name, description FROM task WHERE is_done = FALSE ORDER BY created_at")
                tasks = cur.fetchall()

                if not tasks:
                    print("No tasks found")
                    print("-" * 60)
                    continue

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

                        cur.execute("UPDATE task SET is_done = TRUE WHERE id = %s", (task_done,))

                        cur.execute("INSERT INTO donetask(task_id, created_at) VALUES (%s, %s)",
                                    (task_done, completed_at))
                        conn.commit()
                        print(f"Task {task_done} has been marked as done")
                    else:
                        print("Task not found")

                except ValueError:
                    print("Task not found")

            elif choice==5:
                print("Task marked done")
                print("=" * 60)
                cur.execute("""
                    SELECT t.id, t.name, t.description
                    FROM donetask d
                    JOIN task t ON t.id = d.task_id
                    ORDER BY d.created_at DESC
                """)
                done = cur.fetchall()

                if not done:
                    print("No tasks found")
                else:
                    for index, (tid, name, desc) in enumerate(done, start=1):
                        print(f"{index}. {name} - {desc}")
                        print("-" * 60)

            elif choice==6:
                print("Exit and save to database")

                cur.execute("SELECT COUNT(*) FROM task WHERE is_done = FALSE")
                pending_count = cur.fetchall()[0]

                cur.execute("SELECT COUNT(*) FROM task WHERE is_done = TRUE")
                done_pending_count = cur.fetchall()[0]

                print("=" * 60)
                print(f"Pending tasks: {pending_count[0]}")
                print(f"Done tasks: {done_pending_count[0]}")
                break

            else:
                print("Invalid choice")

    except Exception as error:
        print(f"Error: {error}")
        if conn:
            conn.rollback()

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()

if __name__ == "__main__":
    seed_data()