from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Users(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  username = db.Column(db.String(20), nullable=False, unique=True)
  password = db.Column(db.String(60), nullable=False)
  
  def __repr__(self):
    return f"Users('{self.username}')"
  
class Feedback(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  content = db.Column(db.Text, nullable=False)
  # New Fields:
  rating = db.Column(db.Float)
  category = db.Column(db.String(100))
  advice = db.Column(db.Text)
  is_analyzed = db.Column(db.Boolean, default=False)
  
  def __repr__(self):
    return f"Feedback('{self.content}')"