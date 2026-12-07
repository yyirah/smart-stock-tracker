
from flask import Flask, render_template, request, redirect, flash, send_file
import sqlite3
import csv
import io
from datetime import date, timedelta

app = Flask(__name__)
app.secret_key = "stock-tracker-secret"


def get_db_connection():
    connection = sqlite3.connect("stock.db")
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cost_price REAL NOT NULL,
            selling_price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            profit REAL NOT NULL,
            sale_date TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


@app.route("/")
def home():
    connection = get_db_connection()

    products = connection.execute(
        "SELECT * FROM products"
    ).fetchall()

    sales = connection.execute(
        "SELECT * FROM sales ORDER BY id DESC"
    ).fetchall()

    inventory_value = sum(
        p["cost_price"] * p["quantity"] for p in products
    )

    potential_profit = sum(
        (p["selling_price"] - p["cost_price"]) * p["quantity"]
        for p in products
    )

    low_stock = [p for p in products if p["quantity"] <= 5]

    today = date.today().isoformat()

    today_sales = connection.execute(
        "SELECT SUM(total) FROM sales WHERE sale_date = ?",
        (today,)
    ).fetchone()[0] or 0

    today_profit = connection.execute(
        "SELECT SUM(profit) FROM sales WHERE sale_date = ?",
        (today,)
    ).fetchone()[0] or 0

    # BUSINESS INSIGHTS

    total_units_sold = connection.execute(
        "SELECT SUM(quantity) FROM sales"
    ).fetchone()[0] or 0

    total_revenue = connection.execute(
        "SELECT SUM(total) FROM sales"
    ).fetchone()[0] or 0

    total_profit = connection.execute(
        "SELECT SUM(profit) FROM sales"
    ).fetchone()[0] or 0

    best_selling_product = connection.execute("""
        SELECT product_name, SUM(quantity) AS units_sold
        FROM sales
        GROUP BY product_name
        ORDER BY units_sold DESC
        LIMIT 1
    """).fetchone()

    if best_selling_product:
        best_product_name = best_selling_product["product_name"]
        best_product_units = best_selling_product["units_sold"]
    else:
        best_product_name = "No sales yet"
        best_product_units = 0

    # CHART DATA: LAST 7 DAYS

    chart_dates = [
        (date.today() - timedelta(days=i)).isoformat()
        for i in range(6, -1, -1)
    ]

    daily_data = connection.execute("""
        SELECT
            sale_date,
            SUM(total) AS daily_sales,
            SUM(profit) AS daily_profit
        FROM sales
        WHERE sale_date >= ?
        GROUP BY sale_date
        ORDER BY sale_date
    """, (chart_dates[0],)).fetchall()

    connection.close()

    daily_sales_data = {
        row["sale_date"]: row["daily_sales"]
        for row in daily_data
    }

    daily_profit_data = {
        row["sale_date"]: row["daily_profit"]
        for row in daily_data
    }

    chart_labels = [
        date.fromisoformat(day).strftime("%d %b")
        for day in chart_dates
    ]

    chart_sales = [
        daily_sales_data.get(day, 0)
        for day in chart_dates
    ]

    chart_profits = [
        daily_profit_data.get(day, 0)
        for day in chart_dates
    ]

    return render_template(
        "index.html",
        products=products,
        sales=sales,
        total_products=len(products),
        inventory_value=inventory_value,
        potential_profit=potential_profit,
        low_stock=low_stock,
        today_sales=today_sales,
        today_profit=today_profit,
        chart_labels=chart_labels,
        chart_sales=chart_sales,
        chart_profits=chart_profits,
        total_units_sold=total_units_sold,
        total_revenue=total_revenue,
        total_profit=total_profit,
        best_product_name=best_product_name,
        best_product_units=best_product_units
    )


@app.route("/add-product", methods=["POST"])
def add_product():
    name = request.form["name"].strip()
    cost_price = float(request.form["cost_price"])
    selling_price = float(request.form["selling_price"])
    quantity = int(request.form["quantity"])

    if not name or cost_price < 0 or selling_price < 0 or quantity < 0:
        flash("Please enter valid product details.")
        return redirect("/")

    connection = get_db_connection()

    connection.execute("""
        INSERT INTO products
        (name, cost_price, selling_price, quantity)
        VALUES (?, ?, ?, ?)
    """, (name, cost_price, selling_price, quantity))

    connection.commit()
    connection.close()

    flash("Product added successfully!")
    return redirect("/")


@app.route("/edit-product/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    connection = get_db_connection()

    product = connection.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        connection.close()
        flash("Product not found.")
        return redirect("/")

    if request.method == "POST":
        name = request.form["name"].strip()
        cost_price = float(request.form["cost_price"])
        selling_price = float(request.form["selling_price"])
        quantity = int(request.form["quantity"])

        if not name or cost_price < 0 or selling_price < 0 or quantity < 0:
            connection.close()
            flash("Please enter valid product details.")
            return redirect("/")

        connection.execute("""
            UPDATE products
            SET name = ?, cost_price = ?, selling_price = ?, quantity = ?
            WHERE id = ?
        """, (name, cost_price, selling_price, quantity, product_id))

        connection.commit()
        connection.close()

        flash("Product updated successfully!")
        return redirect("/")

    connection.close()

    return render_template("edit_product.html", product=product)


@app.route("/delete-product/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    connection = get_db_connection()

    connection.execute(
        "DELETE FROM products WHERE id = ?",
        (product_id,)
    )

    connection.commit()
    connection.close()

    flash("Product deleted.")
    return redirect("/")


@app.route("/record-sale", methods=["POST"])
def record_sale():
    product_id = int(request.form["product_id"])
    quantity_sold = int(request.form["quantity"])

    if quantity_sold <= 0:
        flash("Sale quantity must be greater than zero.")
        return redirect("/")

    connection = get_db_connection()

    product = connection.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        connection.close()
        flash("Product not found.")
        return redirect("/")

    if quantity_sold > product["quantity"]:
        connection.close()
        flash("Not enough stock available!")
        return redirect("/")

    total = product["selling_price"] * quantity_sold

    profit = (
        product["selling_price"] - product["cost_price"]
    ) * quantity_sold

    connection.execute("""
        UPDATE products
        SET quantity = quantity - ?
        WHERE id = ?
    """, (quantity_sold, product_id))

    connection.execute("""
        INSERT INTO sales
        (product_name, quantity, total, profit, sale_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        product["name"],
        quantity_sold,
        total,
        profit,
        date.today().isoformat()
    ))

    connection.commit()
    connection.close()

    flash("Sale recorded successfully!")
    return redirect("/")


# EXPORT INVENTORY TO CSV / EXCEL

@app.route("/export-inventory")
def export_inventory():
    connection = get_db_connection()

    products = connection.execute(
        "SELECT * FROM products ORDER BY name"
    ).fetchall()

    connection.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Product Name",
        "Cost Price (KSh)",
        "Selling Price (KSh)",
        "Quantity in Stock",
        "Stock Status",
        "Total Inventory Cost (KSh)"
    ])

    for product in products:

        if product["quantity"] <= 5:
            status = "Low Stock"
        else:
            status = "In Stock"

        inventory_cost = (
            product["cost_price"] * product["quantity"]
        )

        writer.writerow([
            product["name"],
            product["cost_price"],
            product["selling_price"],
            product["quantity"],
            status,
            inventory_cost
        ])

    csv_data = io.BytesIO(
        output.getvalue().encode("utf-8-sig")
    )

    output.close()

    return send_file(
        csv_data,
        mimetype="text/csv",
        as_attachment=True,
        download_name="smart_stock_inventory.csv"
    )


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
