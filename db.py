import os
import sqlite3

# Initialize a connection to a local SQLite database
# Make the path configurable for Docker deployments
DB_PATH = os.environ.get("DB_PATH", "database.sqlite")
conn = sqlite3.connect(DB_PATH, check_same_thread=False)

# Optional: Set pragmas for better SQLite performance/behavior
conn.execute("PRAGMA foreign_keys = ON")

def execute_query(query: str):
    """
    Executes an SQL query. Supports multiple statements if separated by semicolons.
    Returns the result of the LAST statement executed (if it's a SELECT).
    """
    cursor = conn.cursor()
    try:
        # If there are multiple statements, we can use executescript
        # but executescript does not return rows.
        # So we split by complete SQL statements, to avoid splitting
        # on semicolons inside string literals.
        statements = []
        stmt = ""
        for char in query:
            stmt += char
            if sqlite3.complete_statement(stmt):
                statements.append(stmt.strip())
                stmt = ""
        if stmt.strip():
            statements.append(stmt.strip())
        
        results = None
        for stmt in statements:
            cursor.execute(stmt)
            if cursor.description:  # It's a SELECT-like statement
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            else:
                results = {"status": "success", "rows_affected": cursor.rowcount}
        
        conn.commit()
        return results if results is not None else []
    except Exception as e:
        conn.rollback()
        raise e
