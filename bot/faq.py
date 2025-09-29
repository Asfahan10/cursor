import spacy
import re
try:
    from sentence_transformers import SentenceTransformer, util
    model = SentenceTransformer('all-MiniLM-L6-v2')
except ImportError:
    model = None

FAQS = {
    "What are your hours?": "Our support is available 24/7.",
    "How can I reset my password?": "Click on 'Forgot Password' at login and follow the instructions.",
    "Where is my order?": "Please provide your order ID to fetch live status.",
    "How do I contact support?": "You can email support@example.com or call 1-800-555-1234."
}

# Load spaCy English model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = None

def extract_intent_and_entities(user_input):
    if not nlp:
        return ("unknown", {})
    doc = nlp(user_input)
    # Simple intent recognition based on keywords
    text = user_input.lower()
    if "order" in text:
        intent = "track_order"
    elif "reset password" in text:
        intent = "reset_password"
    elif "hours" in text:
        intent = "business_hours"
    elif "product" in text or "price" in text or "availability" in text:
        intent = "product_info"
    else:
        intent = "unknown"
    # Extract entities (order numbers, product names, etc.)
    entities = {}
    for ent in doc.ents:
        entities[ent.label_] = ent.text
    # Fallback: extract numbers as order IDs
    match = re.search(r'order\s*(\d+)', text)
    if match:
        entities['ORDER_ID'] = match.group(1)
    return (intent, entities)

def simple_nlp_response(user_input):
    for question, answer in FAQS.items():
        if question.lower() in user_input.lower():
            return answer
    return None

def semantic_faq_response(user_input):
    if model:
        questions = list(FAQS.keys())
        user_emb = model.encode(user_input, convert_to_tensor=True)
        faq_embs = model.encode(questions, convert_to_tensor=True)
        scores = util.pytorch_cos_sim(user_emb, faq_embs)[0]
        best_idx = int(scores.argmax())
        if float(scores[best_idx]) > 0.6:
            return FAQS[questions[best_idx]]
    # fallback to simple match
    return simple_nlp_response(user_input)
