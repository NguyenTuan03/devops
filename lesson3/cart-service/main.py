from flask import Flask, jsonify, request

app = Flask(__name__)

# shortcut: in-memory cart, lost on restart; move to a DB/Redis when needed
cart = []


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/cart")
def get_cart():
    return jsonify(cart)


@app.post("/cart")
def add_item():
    item = request.get_json(silent=True)
    if not item or "name" not in item:
        return jsonify(error="name is required"), 400
    cart.append({"name": item["name"], "quantity": int(item.get("quantity", 1))})
    return jsonify(cart), 201


if __name__ == "__main__":
    # 0.0.0.0 so the app is reachable from outside the container
    app.run(host="0.0.0.0", port=5000)
