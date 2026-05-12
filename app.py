import csv
import pickle
import numpy as np

from flask import Flask, render_template, request, redirect, Response
from flask_sqlalchemy import SQLAlchemy

# LOAD AI MODEL
model = pickle.load(open("model.pkl", "rb"))

app = Flask(__name__)

# DATABASE CONFIG
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================
# USER TABLE
# =========================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

# =========================
# PREDICTION TABLE
# =========================
class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    input1 = db.Column(db.Float)
    input2 = db.Column(db.Float)
    result = db.Column(db.Float)

# CREATE DATABASE
with app.app_context():
    db.create_all()

# =========================
# HOME PAGE
# =========================
@app.route('/')
def home():
    return render_template('login.html')

# =========================
# LOGIN
# =========================
@app.route('/login', methods=['POST'])
def login():

    email = request.form.get('email')
    password = request.form.get('password')

    user = User.query.filter_by(email=email).first()

    if user and user.password == password:
        return redirect('/dashboard')

    return "Invalid Email or Password"

# =========================
# REGISTER PAGE
# =========================
@app.route('/register')
def register():
    return render_template('register.html')

# =========================
# REGISTER USER
# =========================
@app.route('/register_user', methods=['POST'])
def register_user():

    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return "Email already exists"

    new_user = User(
        name=name,
        email=email,
        password=password
    )

    db.session.add(new_user)
    db.session.commit()

    return redirect('/')

# =========================
# DASHBOARD
# =========================
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# =========================
# PREDICTION PAGE
# =========================
@app.route('/prediction', methods=['GET', 'POST'])
def prediction():

    result = None

    if request.method == 'POST':

        input1 = float(request.form.get('input1'))
        input2 = float(request.form.get('input2'))

        # AI MODEL PREDICTION
        prediction_value = model.predict([[input1, input2]])

        result = round(prediction_value[0], 2)

        # SAVE TO DATABASE
        new_prediction = Prediction(
            input1=input1,
            input2=input2,
            result=result
        )

        db.session.add(new_prediction)
        db.session.commit()

    return render_template('prediction.html', result=result)

# =========================
# HISTORY PAGE
# =========================
@app.route('/history')
def history():

    predictions = Prediction.query.all()

    return render_template(
        'history.html',
        predictions=predictions
    )

# =========================
# EXPORT CSV
# =========================
@app.route('/export_csv')
def export_csv():

    predictions = Prediction.query.all()

    def generate():

        # HEADER
        yield 'ID,Input1,Input2,Result\n'

        # DATA
        for p in predictions:
            yield f'{p.id},{p.input1},{p.input2},{p.result}\n'

    return Response(
        generate(),
        mimetype='text/csv',
        headers={
            'Content-Disposition':
            'attachment; filename=prediction_history.csv'
        }
    )

# =========================
# RUN APP
# =========================
if __name__ == '__main__':

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )