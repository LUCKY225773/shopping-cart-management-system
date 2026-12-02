
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

products = [
    (1, "Italy Pizza", "Extra cheese and topping", 681, ""),
    (2, "Combo Plate", "Delicious food combo", 450, ""),
    (3, "Spanish Rice", "Extra garlic and vegetables", 350, "")
]

cart = [
    {"id": 1, "quantity": 1},
    {"id": 2, "quantity": 1},
    {"id": 3, "quantity": 1}
]


def find_product(product_id):
    for product in products:
        if product[0] == product_id:
            return product
    return None


def add_product(name, description, price, quantity, image):
    new_id = max([p[0] for p in products], default=0) + 1

    products.append((
        new_id, name, description, price, image
    ))

    cart.append({
        "id": new_id,
        "quantity": quantity
    })


# Prepare cart and dashboard information
def get_shop_data():
    cart_items = []
    prices = []
    cart_count = 0
    subtotal = 0

    for item in cart:
        product = find_product(item["id"])

        if product:
            quantity = item["quantity"]
            price = product[3]

            cart_items.append({
                "id": product[0],
                "name": product[1],
                "description": product[2],
                "price": price,
                "image": product[4],
                "quantity": quantity
            })

            prices.append(price)
            cart_count += quantity
            subtotal += price * quantity

    price_tuple = tuple(prices)

    min_price = min(price_tuple) if price_tuple else 0
    max_price = max(price_tuple) if price_tuple else 0
    target_price = price_tuple[0] if price_tuple else 0

    first_index = (
        price_tuple.index(target_price)
        if price_tuple else -1
    )

    price_count = (
        price_tuple.count(target_price)
        if price_tuple else 0
    )

    shipping = 4 if subtotal > 0 else 0

    return {
        "cart_items": cart_items,
        "cart_count": cart_count,
        "product_count": len(products),
        "min_price": min_price,
        "max_price": max_price,
        "total_price": subtotal,
        "subtotal": subtotal,
        "shipping": shipping,
        "grand_total": subtotal + shipping,
        "price_tuple": price_tuple,
        "target_price": target_price,
        "first_index": first_index,
        "price_count": price_count
    }


# HOME PAGE - Cart and Dashboard together
@app.route("/")
def home():
    return render_template("index.html", **get_shop_data())


# ADD PRODUCT FORM
@app.route("/add_product", methods=["POST"])
def add_product_page():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    image = request.form.get("image", "").strip()

    try:
        price = float(request.form.get("price", 0))
        quantity = int(request.form.get("quantity", 1))

        if not name or price <= 0 or quantity <= 0:
            return "Please enter valid product details", 400

        add_product(name, description, price, quantity, image)

    except (ValueError, TypeError):
        return "Invalid price or quantity", 400

    return redirect(url_for("home"))


# INCREASE QUANTITY
@app.route("/increase/<int:product_id>")
def increase_page(product_id):
    for item in cart:
        if item["id"] == product_id:
            item["quantity"] += 1
            break

    return redirect(url_for("home"))


# DECREASE QUANTITY
@app.route("/decrease/<int:product_id>")
def decrease_page(product_id):
    for item in cart:
        if item["id"] == product_id:
            if item["quantity"] > 1:
                item["quantity"] -= 1
            break

    return redirect(url_for("home"))


# REMOVE PRODUCT
@app.route("/remove/<int:product_id>")
def remove_page(product_id):
    for item in cart:
        if item["id"] == product_id:
            cart.remove(item)
            break

    return redirect(url_for("home"))


# CHECKOUT FORM
@app.route("/checkout", methods=["POST"])
def checkout_page():
    customer_name = request.form.get("name", "").strip()

    if not customer_name:
        return "Please enter customer name", 400

    if not cart:
        return "Your cart is empty", 400

    return f"Thank you, {customer_name}! Your demo checkout is successful."


# ---------------- API ROUTES ----------------

@app.route("/api/cart", methods=["GET"])
def get_cart():
    return jsonify(get_shop_data())


@app.route("/api/add_product", methods=["POST"])
def api_add():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    description = str(data.get("description", "")).strip()
    image = str(data.get("image", "")).strip()

    try:
        price = float(data.get("price", 0))
        quantity = int(data.get("quantity", 1))

        if not name or price <= 0 or quantity <= 0:
            return jsonify({"error": "Enter valid product details"}), 400

        add_product(name, description, price, quantity, image)

        return jsonify({
            "message": "Product added successfully"
        }), 201

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid price or quantity"}), 400


@app.route("/api/increase/<int:product_id>", methods=["POST"])
def api_increase(product_id):
    for item in cart:
        if item["id"] == product_id:
            item["quantity"] += 1
            return jsonify({"message": "Quantity increased"})

    return jsonify({"error": "Product not found"}), 404


@app.route("/api/decrease/<int:product_id>", methods=["POST"])
def api_decrease(product_id):
    for item in cart:
        if item["id"] == product_id:
            if item["quantity"] > 1:
                item["quantity"] -= 1
            return jsonify({"message": "Quantity updated"})

    return jsonify({"error": "Product not found"}), 404


@app.route("/api/remove/<int:product_id>", methods=["DELETE"])
def api_remove(product_id):
    for item in cart:
        if item["id"] == product_id:
            cart.remove(item)
            return jsonify({"message": "Product removed"})

    return jsonify({"error": "Product not found"}), 404


@app.route("/api/checkout", methods=["POST"])
def api_checkout():
    data = request.get_json(silent=True) or {}
    customer_name = str(data.get("name", "")).strip()

    if not customer_name:
        return jsonify({"error": "Customer name is required"}), 400

    if not cart:
        return jsonify({"error": "Your cart is empty"}), 400

    return jsonify({
        "message": f"Thank you, {customer_name}! Your demo checkout is successful."
    })


if __name__ == "__main__":
    app.run(debug=True)
