from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from recommendation import CarRecommender
import json
import os

app = Flask(__name__)
app.secret_key = 'autosense_secret_key' # For sessions

# Simple user storage
USER_DB = 'users.json'

def load_users():
    if not os.path.exists(USER_DB): return {}
    with open(USER_DB, 'r') as f: return json.load(f)

def save_users(users):
    with open(USER_DB, 'w') as f: json.dump(users, f, indent=4)

# Initialize recommendation engine
recommender = CarRecommender()

@app.route('/')
def home():
    user = None
    if 'username' in session:
        users = load_users()
        user = users.get(session['username'])
    return render_template('index.html', user=user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        users = load_users()
        if username in users and users[username]['password'] == password:
            session['username'] = username
            return redirect(url_for('home'))
        return render_template('login.html', error="Invalid username or password")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        
        users = load_users()
        if username in users:
            return render_template('register.html', error="Username already exists")
            
        users[username] = {
            'password': password,
            'email': email,
            'preferences': {
                'budget_max': 5000000,
                'fuel_type': 'All',
                'transmission': 'All',
                'body_type': 'All',
                'brand': 'All'
            }
        }
        save_users(users)
        session['username'] = username
        return redirect(url_for('profile'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('home'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'username' not in session: return redirect(url_for('login'))
    
    users = load_users()
    username = session['username']
    
    if request.method == 'POST':
        users[username]['preferences'] = {
            'budget_max': int(request.form.get('budget_max', 5000000)),
            'fuel_type': request.form.get('fuel_type', 'All'),
            'transmission': request.form.get('transmission', 'All'),
            'body_type': request.form.get('body_type', 'All'),
            'brand': request.form.get('brand', 'All')
        }
        save_users(users)
        return redirect(url_for('home'))
        
    return render_template('profile.html', user=users[username])

@app.route('/api/options', methods=['GET'])
def get_options():
    return jsonify({
        'brands': recommender.get_all_brands(),
        'body_types': recommender.get_all_body_types(),
        'models': recommender.get_all_models()
    })

@app.route('/api/recommend', methods=['POST'])
def recommend():
    filters = request.json
    results = recommender.get_recommendations(filters, top_n=20)
    return jsonify({'data': results})

@app.route('/api/cars/<int:car_id>', methods=['GET'])
def get_car(car_id):
    car = recommender.get_car_by_id(car_id)
    if not car:
        return jsonify({'error': 'Car not found'}), 404
        
    similar = recommender.get_similar_cars(car_id, top_n=5)
    return jsonify({
        'car': car,
        'similar_cars': similar
    })

if __name__ == '__main__':
    app.run(debug=True, port=8000)
