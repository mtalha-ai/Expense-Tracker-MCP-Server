from fastmcp import FastMCP
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")
CATEGORIS_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp = FastMCP("Expense-Tracker")

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
                     CREATE TABLE IF NOT EXISTS expenses (
                         id INTEGER PRIMARY KEY AUTOINCREMENT,
                         date TEXT NOT NULL,
                         amount REAL NOT NULL,
                         category TEXT NOT NULL,
                         subcategory TEXT DEFAULT '',
                         note TEXT DEFAULT ''
                     )
                 """)
init_db()

@mcp.tool
def add_expense(date, amount, category, subcategory = "", note = ""):
    '''Add a new expense entry to the database.'''
    with sqlite3.connect(DB_PATH) as conn:
       cur =  conn.execute("""
                     INSERT INTO expenses (date, amount, category, subcategory, note)
                     VALUES (?, ?, ?, ?, ?)
                 """, (date, amount, category, subcategory, note))
    return {"status":"OK", "id": cur.lastrowid}

@mcp.tool
def update_expense(id, date, amount, category, subcategory="", note=""):
    """Update an existing expense entry in the database."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""
            UPDATE expenses
            SET date = ?,
                amount = ?,
                category = ?,
                subcategory = ?,
                note = ?
            WHERE id = ?
        """, (date, amount, category, subcategory, note, id))
        conn.commit()

    return {"status": "OK", "rows_updated": cur.rowcount}

@mcp.tool
def delete_expense(id: int):
    """Delete an expense entry from the database by its ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""
            DELETE FROM expenses
            WHERE id = ?
        """, (id,))
        conn.commit()

    if cur.rowcount > 0:
        return {"status": "OK", "message": f"Expense with id={id} deleted."}
    else:
        return {"status": "NOT_FOUND", "message": f"No expense found with id={id}."}

@mcp.tool
def list_expenses(start_date, end_date):
    '''List all expense entries from the database.'''
    with sqlite3.connect(DB_PATH) as conn:
       cur =  conn.execute("SELECT id, date, amount, category, subcategory, note FROM expenses WHERE date BETWEEN ? AND ?", (start_date, end_date))
       col = [d[0] for d in cur.description]
    # rows = cur.fetchall()
    return [dict(zip(col, r)) for r in cur.fetchall()]

@mcp.tool
def summarize_expenses(start_date, end_date, category=None):
    '''Summarize total expenses by category.'''
    with sqlite3.connect(DB_PATH) as conn:
        query = (
            """
                        SELECT category, SUM(amount) AS total_amount 
                        FROM expenses 
                        WHERE date BETWEEN ? AND ?
        """
        )
        params = [start_date, end_date]
        if category:
            query += " AND category = ?"
            params.append(category)
        query += " GROUP BY category ORDER BY category ASC"
        
        cur = conn.execute(query, params)
        col = [d[0] for d in cur.description]    
    return [dict(zip(col, r)) for r in cur.fetchall()]

@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    # Read Fresh each time so you can edit file without restarting server
    with open(CATEGORIS_PATH, "r",encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    mcp.run()

            