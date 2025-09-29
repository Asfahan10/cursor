import requests
import uuid

def main():
    print("Welcome to the Customer Support Chatbot!")
    session_id = str(uuid.uuid4())
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        payload = {"message": user_input, "session_id": session_id}
        # If asking about order, prompt for order ID
        if "order" in user_input.lower():
            order_id = input("Please enter your order ID: ")
            payload["order_id"] = order_id
        if "reset password" in user_input.lower():
            user_id = input("Please enter your user ID or email: ")
            payload["user_id"] = user_id
        if "product" in user_input.lower() or "price" in user_input.lower() or "availability" in user_input.lower():
            product_name = input("Please enter the product name: ")
            payload["product_name"] = product_name
        try:
            response = requests.post("http://127.0.0.1:5000/chat", json=payload)
            data = response.json()
            print("Bot:", data.get("response"))
            print("Intent:", data.get("intent"))
            print("Entities:", data.get("entities"))
            print("--- Conversation History ---")
            for turn in data.get("history", []):
                if 'user' in turn:
                    print("You:", turn['user'])
                if 'bot' in turn:
                    print("Bot:", turn['bot'])
            print("---------------------------")
            # Prompt for feedback
            feedback = input("Please rate this response or leave feedback (or press Enter to skip): ")
            if feedback.strip():
                feedback_payload = {"session_id": session_id, "feedback": feedback}
                requests.post("http://127.0.0.1:5000/chat", json=feedback_payload)
        except Exception as e:
            print("Error communicating with chatbot:", e)

if __name__ == "__main__":
    main()
