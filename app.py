import os
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQL_FILE = os.path.join(BASE_DIR, "lab6.sql")
DB_FILE = os.path.join(BASE_DIR, "shop_api.db")


def load_sql_script(sql_path: str) -> str:
    """lab6.sql файлын оқып, SQLite CLI командаларын және FOREIGN KEY қатесін беретін жолдарды сүзеді."""
    with open(sql_path, "r", encoding="utf-8") as f:
        lines = []
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("."):
                continue
            if stripped.upper() == "DELETE FROM PRODUCTS WHERE ID = 1;":
                continue
            lines.append(line)
        return "".join(lines)


def init_db(db_path: str = DB_FILE, reset: bool = False) -> None:
    """lab6.sql негізінде SQLite дерекқорын құрады және толтырады."""
    if reset and os.path.exists(db_path):
        os.remove(db_path)

    if not os.path.exists(db_path) and os.path.exists(SQL_FILE):
        script = load_sql_script(SQL_FILE)
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(script)
        conn.commit()
        conn.close()


def get_db_connection(db_path: str | None = None) -> sqlite3.Connection:
    target_db = db_path or app.config.get("DB_PATH", DB_FILE)
    init_db(target_db, reset=False)
    conn = sqlite3.connect(target_db)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@app.route("/api/products", methods=["GET"])
def get_products():
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT p.id, p.name, p.description, p.price, p.stock, p.category_id,
               c.name AS category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.id ASC
        """
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows]), 200


@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id: int):
    conn = get_db_connection()
    row = conn.execute(
        """
        SELECT p.id, p.name, p.description, p.price, p.stock, p.category_id,
               c.name AS category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = ?
        """,
        (product_id,),
    ).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "Тауар табылмады"}), 404
    return jsonify(dict(row)), 200


@app.route("/api/products", methods=["POST"])
def add_product():
    data = request.get_json(silent=True)
    if not data or not data.get("name") or data.get("price") is None:
        return jsonify({"error": "Атауы (name) мен бағасы (price) міндетті"}), 400

    try:
        price = float(data["price"])
        stock = int(data.get("stock", 1))
        category_id = int(data.get("category_id", 1))
    except (ValueError, TypeError):
        return jsonify({"error": "Сандық өрістер (price, stock, category_id) дұрыс емес"}), 400

    if price <= 0 or stock < 0:
        return jsonify({"error": "Баға 0-ден үлкен, ал қалдық 0 немесе одан көп болуы керек"}), 400

    description = data.get("description", "Жаңа тауар")
    name = str(data["name"]).strip()
    if not name:
        return jsonify({"error": "Тауар атауы бос болмауы керек"}), 400

    conn = get_db_connection()
    cat = conn.execute("SELECT id FROM categories WHERE id = ?", (category_id,)).fetchone()
    if cat is None:
        conn.close()
        return jsonify({"error": "Көрсетілген category_id табылмады"}), 400

    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO products (name, description, price, stock, category_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (name, description, price, stock, category_id),
    )
    conn.commit()
    new_id = cursor.lastrowid
    created = conn.execute("SELECT * FROM products WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return jsonify(dict(created)), 201


@app.route("/api/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id: int):
    conn = get_db_connection()
    existing = conn.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone()
    if existing is None:
        conn.close()
        return jsonify({"error": "Өшірілетін тауар табылмады"}), 404

    conn.execute("DELETE FROM order_items WHERE product_id = ?", (product_id,))
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": f"ID={product_id} тауар сәтті өшірілді"}), 200


if __name__ == "__main__":
    init_db(DB_FILE, reset=False)
    app.run(debug=True)