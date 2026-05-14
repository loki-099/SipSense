import joblib
import json
import random
import re
# import nltk
from flask import Flask, render_template, request, redirect, url_for, session
from flask_restful import Api, Resource
from werkzeug.security import check_password_hash
from models import db, Users, Feedback
# from nltk.corpus import stopwords
# from nltk.tokenize import word_tokenize

app = Flask(__name__)
app.secret_key = 'change_this_to_a_secure_random_key'

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db.init_app(app)
api = Api(app)

# --- ML & KBD SETUP ---

# Load your model and knowledge base
model = None
knowledge_base = {}
try:
    model = joblib.load('./model/model.pkl')
    with open('./advice/advice.json', 'r') as f:
        knowledge_base = json.load(f)
except Exception as e:
    print(f"Warning: Model or Advice files not found! {e}")
    print("Using fallback ratings and knowledge base for testing.")

CATEGORIES = {
    "Product": ["coffee", "latte", "taste", "bitter", "cold", "milk", "matcha", "beans", "delicious", "flavor", "iced", "hot", "espresso", "cappuccino", "americano"],
    "Service": ["rude", "staff", "barista", "wait", "slow", "friendly", "service", "order", "line", "greet", "attitude", "helpful", "unfriendly", "customer", "treated", "ignored"],
    "Ambiance": ["wifi", "seats", "noisy", "atmosphere", "music", "bathroom", "clean", "swings", "place", "vibe", "ambiance", "environment", "crowded", "quiet", "comfortable", "mood"],
    "Value": ["price", "expensive", "cheap", "overpriced", "worth", "value", "pay", "cost", "portion", "money", "deal", "pricey", "affordable", "costly", "reasonable", "overcharge", "undervalued", "pesos", "dollars", "$"]
}

GENERIC_CATEGORY_KEYWORDS = {
    "Product": {"coffee", "latte", "milk", "matcha", "beans", "iced", "hot", "espresso", "cappuccino", "americano"},
    "Service": {"staff", "barista", "service", "order", "customer"},
    "Ambiance": {"place", "ambiance", "environment"},
    "Value": {"pay", "money", "pesos", "dollars", "$"}
}

def count_keyword_matches(text_lower, keyword):
    if keyword == "$":
        return text_lower.count(keyword)

    pattern = r"\b" + re.escape(keyword) + r"\b"
    return len(re.findall(pattern, text_lower))

def score_categories(text):
    text_lower = text.lower()
    scores = {}

    for category, keywords in CATEGORIES.items():
        score = 0
        for keyword in keywords:
            matches = count_keyword_matches(text_lower, keyword)
            if not matches:
                continue

            # Menu/category nouns are useful context, but should not beat clearer
            # complaint or praise words such as "rude", "slow", or "expensive".
            weight = 0.5 if keyword in GENERIC_CATEGORY_KEYWORDS.get(category, set()) else 1
            score += matches * weight

        if score:
            scores[category] = score

    return scores

def get_advice(advice_key, default_advice):
    advice_options = knowledge_base.get(advice_key)

    if isinstance(advice_options, list):
        return random.choice(advice_options) if advice_options else default_advice

    if isinstance(advice_options, str):
        return advice_options

    return default_advice

def analyze_text(text):
    """
    Revised Reasoning Engine: 
    NLTK cleaning is handled internally by the .pkl pipeline.
    """
    # 1. ML Prediction (Pass the RAW text string)
    if model:
        rating = model.predict([text])[0]
    else:
        # Fallback: Simple heuristic based on text length and sentiment keywords
        positive_words = ['great', 'excellent', 'wonderful', 'amazing', 'love', 'perfect', 'best']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'hate', 'worst']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        # Simple scoring: base 3, +1 for each positive, -1 for each negative
        rating = 3 + positive_count - negative_count
        rating = max(1, min(5, rating))  # Clamp between 1 and 5
    
    # 2. KBD Categorization 
    # We still use .lower() here just for keyword matching, 
    # as this part is separate from the ML model's internal cleaning.
    category_scores = score_categories(text)
    found_cats = sorted(category_scores, key=lambda cat: (-category_scores[cat], cat))
    
    if not found_cats:
        # Round the rating for the advice key (e.g., 2.0 -> 2)
        advice_key = f"{int(rating)}_Manual Review"
        advice = get_advice(advice_key, "Please review this feedback manually.")
        return rating, "Manual Review", advice
    
    category_str = ", ".join(found_cats)
    primary_cat = found_cats[0]
    
    # 3. Get Advice from JSON
    advice_key = f"{int(rating)}_{primary_cat}"
    advice = get_advice(advice_key, "Continue monitoring performance in this area.")
    
    return rating, category_str, advice

# --- API RESOURCES ---
class FeedbackResource(Resource):
    def get(self):
        if not session.get('username'):
            return {'message': 'Unauthorized'}, 401
        feedbacks = Feedback.query.all()
        # Updated to return analyzed fields too
        return [{
            'id': f.id, 
            'content': f.content, 
            'rating': f.rating, 
            'category': f.category, 
            'advice': f.advice
        } for f in feedbacks]

    def post(self):
        data = request.get_json()
        content = data.get('content', '').strip() if data else ''
        if content:
            # We save with is_analyzed=False so the admin route can pick it up
            new_feedback = Feedback(content=content, is_analyzed=False)
            db.session.add(new_feedback)
            db.session.commit()
            return {'message': 'Feedback submitted successfully'}, 201
          
        return {'message': 'Content cannot be empty'}, 400
  
api.add_resource(FeedbackResource, '/api/feedback')

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')
  
@app.route('/done')
def done():
  return render_template('done.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('username'):
        return redirect(url_for('admin'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = Users.query.filter_by(username=username).first()
        if user and (check_password_hash(user.password, password) or user.password == password):
            session['username'] = user.username
            return redirect(url_for('admin'))
        error = 'Invalid username or password.'
    return render_template('login.html', error=error)

@app.route('/admin')
def admin():
    if not session.get('username'):
        return redirect(url_for('login'))

    # THE ENGINE: Re-analyze ALL feedback with the corrected logic
    all_feedback = Feedback.query.all()
    for item in all_feedback:
        rating, category, advice = analyze_text(item.content)
        item.rating = rating
        item.category = category
        item.advice = advice
        item.is_analyzed = True
    
    if all_feedback:
        db.session.commit()

    # Fetch all for display (Most recent first)
    all_feedback = Feedback.query.order_by(Feedback.id.desc()).all()
    
    # Convert to dictionaries for JSON serialization
    feedbacks_data = [{
        'id': f.id,
        'content': f.content,
        'rating': f.rating or 0,
        'category': f.category or 'Uncategorized',
        'advice': f.advice or 'Please review this feedback manually.'
    } for f in all_feedback]
    
    return render_template('admin.html', feedbacks=feedbacks_data)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
