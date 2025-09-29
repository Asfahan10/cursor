import requests
import random

ORDERS = {
    "12345": {"status": "In transit", "eta": "2 days"},
    "98765": {"status": "Delivered", "eta": "Delivered yesterday"},
    "55555": {"status": "Processing", "eta": "5 days"}
}

PRODUCTS = {
    "WidgetX": {"price": "$19.99", "availability": "In stock"},
    "GadgetY": {"price": "$29.99", "availability": "Out of stock"}
}

USERS = {
    "john@example.com": {"name": "John Doe", "account_status": "Active"},
    "jane@example.com": {"name": "Jane Smith", "account_status": "Suspended"}
}

def fetch_order_status(order_id):
    # Simulate API call with mock data
    order = ORDERS.get(str(order_id))
    if order:
        return {"order_id": order_id, **order}
    return {"order_id": order_id, "status": "Not found", "eta": "N/A"}

def fetch_product_info(product_name):
    # Simulate API call with mock data
    product = PRODUCTS.get(product_name)
    if product:
        return {"product": product_name, **product}
    return {"product": product_name, "price": "N/A", "availability": "Unknown"}

def fetch_account_details(user_id):
    # Simulate API call with mock data
    user = USERS.get(user_id)
    if user:
        return {"user_id": user_id, **user}
    return {"user_id": user_id, "name": "Unknown", "account_status": "Unknown"}

def reset_user_password(user_id):
    # Simulate API call
    return {"user_id": user_id, "status": "Password reset link sent"}
