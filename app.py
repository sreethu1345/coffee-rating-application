
import sqlite3
from flask import Flask, jsonify, render_template

app = Flask(__name__)

DATABASE = "coffee.db"


# Connect to database
def get_db():
    connection = sqlite3.connect(DATABASE, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


# Create table and insert coffees
def initialize_database():
    with get_db() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                votes INTEGER DEFAULT 0
            )
        """)

        coffees = [
            (1, "Espresso", 0),
            (2, "Cappuccino", 0),
            (3, "Latte", 0),
            (4, "Americano", 0),
            (5, "Mocha", 0),
            (6, "Cold Brew", 0)
        ]

        db.executemany("""
            INSERT OR IGNORE INTO items
            (id, name, votes)
            VALUES (?, ?, ?)
        """, coffees)


# Home page
@app.route("/")
def home():
    return render_template("index.html")

# GET API - Display all coffees
@app.route("/items", methods=["GET"])
def get_items():

    with get_db() as db:

        items = db.execute("""
            SELECT id, name, votes
            FROM items
            ORDER BY votes DESC, name ASC
        """).fetchall()

    return jsonify([dict(item) for item in items])

# POST API - Vote for a coffee
@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):

    with get_db() as db:

        cursor = db.execute("""
            UPDATE items
            SET votes = votes + 1
            WHERE id = ?
        """, (item_id,))

        # Check whether coffee exists
        if cursor.rowcount == 0:
            return jsonify({
                "error": "Coffee not found"
            }), 404

        # Get updated vote count
        item = db.execute("""
            SELECT id, name, votes
            FROM items
            WHERE id = ?
        """, (item_id,)).fetchone()

    return jsonify(dict(item))

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True, port=5002)
