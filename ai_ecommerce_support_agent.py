# ai_ecommerce_support_agent.py
# Simplified prototype: Agent + Tool Calling + Memory

import re

# ---------- Mock Backend Data (stand-ins for real DB/API calls) ----------
PRODUCTS = {
    "p101": {"name": "Wireless Headphones", "price": 59.99, "stock": 12},
    "p102": {"name": "Laptop Stand", "price": 24.99, "stock": 0},
}
ORDERS = {
    "10234": {"status": "Out for Delivery", "eta": "Today, 6 PM"},
    "10567": {"status": "Processing", "eta": "In 3 days"},
}
RETURN_WINDOW_DAYS = 30


# ---------- Tools ----------
def tool_product_query(product_id):
    p = PRODUCTS.get(product_id)
    if not p:
        return "Product not found."
    if p["stock"] > 0:
        return (f"{p['name']} is in stock (${p['price']}), "
                f"{p['stock']} units available.")
    return f"{p['name']} is currently out of stock."


def tool_order_status(order_id):
    o = ORDERS.get(order_id)
    if not o:
        return "Order not found. Please check the order ID."
    return (f"Order {order_id} status: {o['status']}. "
            f"Estimated arrival: {o['eta']}.")


def tool_initiate_return(order_id, days_since_delivery):
    if order_id not in ORDERS:
        return "Order not found."
    if days_since_delivery <= RETURN_WINDOW_DAYS:
        return (f"Return initiated for order {order_id}. "
                f"Refund will be processed within 5-7 days.")
    return (f"Order {order_id} is outside the "
            f"{RETURN_WINDOW_DAYS}-day return window.")


def tool_recommend(category):
    return (f"Based on your interest in '{category}', you might like: "
            f"Wireless Headphones, Laptop Stand.")


# ---------- Memory ----------
class ConversationMemory:
    def __init__(self):
        self.context = {}          # e.g. last order_id discussed
        self.history = []          # list of (role, message)

    def remember(self, key, value):
        self.context[key] = value

    def recall(self, key, default=None):
        return self.context.get(key, default)

    def log(self, role, message):
        self.history.append((role, message))


# ---------- Agent: Intent Detection + Orchestration ----------
class SupportAgent:
    def __init__(self):
        self.memory = ConversationMemory()

    def detect_intent(self, message):
        msg = message.lower()
        if "order" in msg and re.search(r"\d{4,}", msg):
            return "order_status"
        if "return" in msg or "refund" in msg:
            return "return_request"
        if "recommend" in msg or "suggest" in msg:
            return "recommendation"
        if "stock" in msg or "available" in msg or "price" in msg:
            return "product_query"
        return "unknown"

    def handle_message(self, message):
        self.memory.log("customer", message)
        intent = self.detect_intent(message)

        if intent == "order_status":
            order_id = re.search(r"\d{4,}", message).group()
            self.memory.remember("order_id", order_id)
            response = tool_order_status(order_id)

        elif intent == "return_request":
            order_id = self.memory.recall("order_id", "10234")
            response = tool_initiate_return(order_id, days_since_delivery=5)

        elif intent == "recommendation":
            response = tool_recommend(category="electronics")

        elif intent == "product_query":
            response = tool_product_query("p101")

        else:
            response = ("I can help with order status, returns, product "
                        "availability, or recommendations. Could you "
                        "clarify, or shall I connect you to a human agent?")

        self.memory.log("agent", response)
        return response


# ---------- Demo Conversation ----------
if __name__ == "__main__":
    agent = SupportAgent()
    conversation = [
        "Where is my order 10234?",
        "Can I return it?",
        "Can you recommend something else for me?",
    ]
    for turn in conversation:
        print("Customer:", turn)
        print("Agent   :", agent.handle_message(turn))
        print()
