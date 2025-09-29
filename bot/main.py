import nltk
from flask import Flask, request, jsonify
from bot.faq import simple_nlp_response, extract_intent_and_entities, semantic_faq_response
from api.live_data import fetch_order_status, fetch_product_info, fetch_account_details, reset_user_password
import uuid
from textblob import TextBlob

app = Flask(__name__)

# In-memory session store: {session_id: [history]}
session_store = {}
# In-memory feedback store
feedbacks = []

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    session_id = data.get('session_id')
    feedback = data.get('feedback')
    if feedback:
        feedbacks.append({'session_id': session_id, 'feedback': feedback})
    if not session_id:
        session_id = str(uuid.uuid4())
    history = session_store.get(session_id, [])
    history.append({'user': user_input})

    # Sentiment analysis
    sentiment = TextBlob(user_input).sentiment.polarity
    sentiment_label = 'neutral'
    if sentiment > 0.3:
        sentiment_label = 'positive'
    elif sentiment < -0.3:
        sentiment_label = 'negative'

    # Intent and entity extraction
    intent, entities = extract_intent_and_entities(user_input)
    response = None

    if intent == "track_order":
        order_id = data.get('order_id') or entities.get('ORDER_ID') or entities.get('CARDINAL') or entities.get('ORDINAL') or entities.get('PRODUCT')
        if order_id:
            order_status = fetch_order_status(order_id)
            response = f"Order {order_id} status: {order_status['status']}, ETA: {order_status['eta']}"
        else:
            response = "Please provide your order ID."
    elif intent == "reset_password":
        user_id = data.get('user_id') or entities.get('PERSON')
        if user_id:
            result = reset_user_password(user_id)
            response = result['status']
        else:
            response = "Click on 'Forgot Password' at login and follow the instructions."
    elif intent == "business_hours":
        response = "Our support is available 24/7."
    elif intent == "product_info":
        product_name = data.get('product_name') or entities.get('PRODUCT')
        if product_name:
            info = fetch_product_info(product_name)
            response = f"{info['product']}: {info['price']}, {info['availability']}"
        else:
            response = "Please specify the product name."
    else:
        response = semantic_faq_response(user_input)
        if not response:
            response = "I'm not sure. Can you please rephrase or provide more details?"

    # Sentiment-adaptive response
    if sentiment_label == 'negative':
        response = "I'm sorry to hear that. " + response
    elif sentiment_label == 'positive':
        response = "Glad to help! " + response

    history.append({'bot': response, 'sentiment': sentiment_label})
    session_store[session_id] = history
    return jsonify({'response': response, 'session_id': session_id, 'history': history, 'intent': intent, 'entities': entities, 'sentiment': sentiment_label})

@app.route('/notify', methods=['POST'])
def notify():
    data = request.json
    session_id = data.get('session_id')
    message = data.get('message')
    if session_id and message:
        # Store notification in session_store
        notifications = session_store.get(session_id, [])
        notifications.append({'bot': f'[Proactive] {message}'})
        session_store[session_id] = notifications
        return jsonify({'status': 'ok', 'message': 'Notification sent.'})
    return jsonify({'status': 'error', 'message': 'Missing session_id or message.'}), 400

@app.route('/feedbacks', methods=['GET'])
def get_feedbacks():
    return jsonify({'feedbacks': feedbacks})

@app.route('/analytics', methods=['GET'])
def analytics():
    num_sessions = len(session_store)
    num_messages = sum(len(h) for h in session_store.values())
    num_feedbacks = len(feedbacks)
    return jsonify({
        'num_sessions': num_sessions,
        'num_messages': num_messages,
        'num_feedbacks': num_feedbacks
    })

if __name__ == '__main__':
    app.run(debug=True)
