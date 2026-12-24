from pathlib import Path
import sqlite3

def connect():
    current_dir = Path.cwd()
    db_file = current_dir.parent / "data" / "chinook_work.sqlite"

    db_file_readonly = f"{db_file.resolve().as_uri()}?mode=ro"

    conn = sqlite3.connect(db_file_readonly, uri=True)
    conn.execute("PRAGMA query_only = ON;")
    return conn

def list_tables():
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute("" \
        "SELECT name FROM sqlite_schema WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name;")
        rows = cur.fetchall()
        row_list = []
        for row in rows:
            row_list.append(row[0])
        return row_list
    finally:
        conn.close()

def get_table_schema(table_name):
    conn = connect()
    try:
        row = conn.execute("SELECT sql FROM sqlite_schema WHERE type = 'table' AND name = ?;"
                        , (table_name,),).fetchone()
        if row is None:
            return f"Table '{table_name}' not found."
        return row[0]
    finally:
        conn.close()

def run_sql(query: str, max_rows: int = 50) -> dict:
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute(query)

        if cur.description is None:
            return {
                "ok": True,
                "columns": [],
                "rows": [],
                "row_count": 0,
                "truncated": False,
            }

        columns = [col[0] for col in cur.description]
        rows = cur.fetchmany(max_rows + 1)

        truncated = len(rows) > max_rows
        if truncated:
            rows = rows[:max_rows]

        return {
            "ok": True,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "truncated": truncated,
        }
    except sqlite3.Error as e:
        return {
            "ok": False,
            "error": str(e),
        }
    finally:
        conn.close()

if __name__ == "__main__":
    print(list_tables())
    print("Valid query:", run_sql("SELECT EmployeeId, FirstName, LastName FROM Employee LIMIT 3;"))
    print("Typo test:", run_sql("SELECT * FROM employees LIMIT 3;"))
    print("Write block test:", run_sql("DELETE FROM Employee;"))

