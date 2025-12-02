import json
import os
from dotenv import load_dotenv
from openai import OpenAI

# ==========================
# LOAD API KEY
# ==========================
load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY
)

# ==========================
# FILE HANDLING
# ==========================
ORDER_FILE = "orders.json"
INV_FILE = "inventory.json"

def load_data(file, default):
    if not os.path.exists(file):
        return default
    with open(file, "r") as f:
        return json.load(f)

def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

orders = load_data(ORDER_FILE, [])
inventory = load_data(INV_FILE, {})

# ==========================
# FACTORY MANAGEMENT
# ==========================
def add_order():
    order_id = len(orders) + 1
    name = input("Enter customer name: ")
    product = input("Enter product type: ")
    quantity = int(input("Enter quantity: "))

    orders.append({
        "order_id": order_id,
        "customer": name,
        "product": product,
        "quantity": quantity,
        "status": "Pending"
    })

    save_data(ORDER_FILE, orders)
    print("Order added successfully!")

def view_orders():
    if not orders:
        print("No orders available.")
        return
    for o in orders:
        print(o)

def update_order():
    order_id = int(input("Enter order ID to update: "))
    for o in orders:
        if o["order_id"] == order_id:
            o["status"] = input("Enter new status: ")
            save_data(ORDER_FILE, orders)
            print("Order updated!")
            return
    print("Order not found.")

def add_inventory():
    item = input("Enter material name: ")
    qty = int(input("Enter quantity to add: "))
    inventory[item] = inventory.get(item, 0) + qty
    save_data(INV_FILE, inventory)
    print("Inventory updated!")

def view_inventory():
    if not inventory:
        print("No inventory available.")
        return
    print(json.dumps(inventory, indent=4))

# ==========================
# AI CHATBOT
# ==========================
def chat_with_ai():
    print("AI Chatbot started. Type 'exit' to stop.")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            break

        response = client.chat.completions.create(
            model="google/gemma-2-9b-it",
            messages=[
                {
                    "role": "system",
                    "content": "You are an assistant for a factory management system."
                },
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        )

        print("AI:", response.choices[0].message["content"])

# ==========================
# MAIN MENU
# ==========================
def main():
    while True:
        print("\n=== FACTORY MANAGEMENT SYSTEM ===")
        print("1. Add Order")
        print("2. View Orders")
        print("3. Update Order")
        print("4. Add Inventory")
        print("5. View Inventory")
        print("6. AI Chatbot")
        print("7. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            add_order()
        elif choice == "2":
            view_orders()
        elif choice == "3":
            update_order()
        elif choice == "4":
            add_inventory()
        elif choice == "5":
            view_inventory()
        elif choice == "6":
            chat_with_ai()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice! Try again.")

if __name__ == "__main__":
    main()
