from pathlib import Path
import psycopg2
import todo

def create_tables():
    conn = None
    config = todo.load_config(Path.cwd() / "env.conf")
    try:
        conn = psycopg2.connect(
            database=config["database"],
            user=config["username"],
            password=config["password"],
            host=config["hostname"],
            port=config["port"]
        )

        with conn, conn.cursor() as cursor:
            cursor.execute("""
                    CREATE TABLE IF NOT EXISTS task (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        description TEXT,
                        is_done BOOLEAN NOT NULL DEFAULT FALSE,
                        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP);
                           """)
            cursor.execute("""
                    CREATE TABLE IF NOT EXISTS donetask (
                        id SERIAL PRIMARY KEY,
                        task_id INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        CONSTRAINT fk_donetask_task FOREIGN KEY (task_id) REFERENCES task (id) ON DELETE CASCADE);
                            """)
    except Exception as error:
        print(f"Error: {error}")
        if conn:
            conn.rollback()
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

if __name__ == "__main__":
    create_tables()