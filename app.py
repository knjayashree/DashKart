"""DashKart: smart cart checkout (RFID scans can be simulated in the browser)."""
import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
DB = "dashkart.db"
PRODUCTS = [("A1B2", "Milk 1 L", 60), ("C3D4", "Bread", 45),
            ("E5F6", "Rice 1 kg", 80), ("G7H8", "Biscuits", 30)]

def db():
    con = sqlite3.connect(DB)
    con.executescript("""
      CREATE TABLE IF NOT EXISTS products(tag TEXT PRIMARY KEY, name TEXT, price INT);
      CREATE TABLE IF NOT EXISTS cart(tag TEXT PRIMARY KEY, qty INT);""")
    con.executemany("INSERT OR IGNORE INTO products VALUES(?,?,?)", PRODUCTS)
    con.commit()
    return con

def cart_items(con):
    return con.execute("""SELECT p.tag, p.name, p.price, c.qty, p.price*c.qty
                          FROM cart c JOIN products p USING(tag)""").fetchall()

PAGE = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<title>DashKart</title><style>
body{font-family:system-ui,sans-serif;max-width:520px;margin:auto;padding:20px;background:#f3f7f5;color:#12312a}
h1{color:#08684f}button{background:#08684f;color:#fff;border:0;border-radius:6px;padding:10px 14px;margin:3px}
table{width:100%;border-collapse:collapse;background:#fff}td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}
.total{font-size:24px;font-weight:700}</style>
<h1>DashKart</h1>
{% if receipt is not none %}
<h2>Payment complete (demo)</h2><p class=total>Paid: ₹{{receipt}}</p><a href="/">Start new cart</a>
{% else %}
<p>Scan an item</p>
{% for tag,name,price in products %}<form method=post action=/scan style=display:inline>
<button name=tag value={{tag}}>{{name}}</button></form>{% endfor %}
<h2>Your cart</h2><table><tr><th>Item<th>Qty<th>Amount<th></tr>
{% for tag,name,price,qty,amt in items %}<tr><td>{{name}}<td>{{qty}}<td>₹{{amt}}<td>
<form method=post action=/remove><button name=tag value={{tag}}>Remove one</button></form>
{% else %}<tr><td colspan=4>Cart is empty. Scan an item to begin.{% endfor %}</table>
<p class=total>Total: ₹{{total}}</p>
<form method=post action=/checkout><button {% if not items %}disabled{% endif %}>Pay (demo)</button></form>
{% endif %}"""

def page(receipt=None):
    con = db()
    items = cart_items(con)
    return render_template_string(PAGE, items=items, total=sum(i[4] for i in items),
        products=con.execute("SELECT * FROM products").fetchall(), receipt=receipt)

@app.get("/")
def home():
    return page()

@app.post("/scan")
def scan():
    data = request.get_json(silent=True) or request.form
    tag = data.get("tag", "")
    with db() as con:
        if not con.execute("SELECT 1 FROM products WHERE tag=?", (tag,)).fetchone():
            return "Unknown tag", 404
        con.execute("INSERT INTO cart VALUES(?,1) ON CONFLICT(tag) DO UPDATE SET qty=qty+1", (tag,))
    return redirect("/")

@app.post("/remove")
def remove():
    with db() as con:
        con.execute("UPDATE cart SET qty=qty-1 WHERE tag=?", (request.form["tag"],))
        con.execute("DELETE FROM cart WHERE qty<=0")
    return redirect("/")

@app.post("/checkout")
def checkout():
    with db() as con:
        total = sum(i[4] for i in cart_items(con))
        con.execute("DELETE FROM cart")
    return page(receipt=total)

if __name__ == "__main__":
    app.run(debug=False)
