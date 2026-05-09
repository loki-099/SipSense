from flask import Flask, render_template, request, redirect, url_for, session
from flask_restful import Api, Resource
from werkzeug.security import check_password_hash
from models import db, Users, Feedback

app = Flask(__name__)
app.secret_key = 'change_this_to_a_secure_random_key'

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db.init_app(app)
api = Api(app)

class FeedbackResource(Resource):
  def get(self):
    if not session.get('username'):
      return {'message': 'Unauthorized'}, 401
    feedbacks = Feedback.query.all()
    return [{'id': f.id, 'content': f.content} for f in feedbacks]

  def post(self):
    data = request.get_json()
    content = data.get('content', '').strip() if data else ''
    if content:
      new_feedback = Feedback(content=content)
      db.session.add(new_feedback)
      db.session.commit()
      return {'message': 'Feedback submitted successfully'}, 201
    return {'message': 'Content cannot be empty'}, 400
  
api.add_resource(FeedbackResource, '/api/feedback')

# Route for HTML Page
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

@app.route('/logout')
def logout():
  session.clear()
  return redirect(url_for('login'))

@app.route('/admin')
def admin():
  if not session.get('username'):
    return redirect(url_for('login'))
  return render_template('admin.html')

if __name__ == '__main__':
  with app.app_context():
    db.create_all()
  app.run(debug=True)
