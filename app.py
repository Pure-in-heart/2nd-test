from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField, FileField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import json

# Create Flask app FIRST
app = Flask(__name__)

# Set configuration DIRECTLY (bypass config.py issues)
app.config['SECRET_KEY'] = 'elidz-skills-portal-secret-key-2024-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///elidz_skills_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
app.config['SESSION_PERMANENT'] = True
app.config['WTF_CSRF_ENABLED'] = True
app.config['WTF_CSRF_SECRET_KEY'] = 'elidz-csrf-secret-key-2024'

print("✓ Configuration set successfully")
print(f"✓ Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")

# Initialize extensions AFTER setting configuration
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200))
    gender = db.Column(db.String(20))
    age = db.Column(db.Integer)
    qualifications = db.Column(db.Text)
    skills = db.Column(db.Text)
    employment_status = db.Column(db.String(50))
    documents = db.Column(db.Text)  # JSON string of document filenames
    role = db.Column(db.String(20), default='user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def update_last_login(self):
        self.last_login = datetime.utcnow()
        db.session.commit()

# Forms
class RegistrationForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(1, 100)])
    surname = StringField('Surname', validators=[DataRequired(), Length(1, 100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(6, 100)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class ProfileForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(1, 100)])
    surname = StringField('Surname', validators=[DataRequired(), Length(1, 100)])
    location = StringField('Location', validators=[Length(0, 200)])
    gender = SelectField('Gender', choices=[('', 'Select Gender'), ('male', 'Male'), ('female', 'Female'), ('other', 'Other')])
    age = StringField('Age')
    qualifications = TextAreaField('Qualifications')
    skills = TextAreaField('Skills')
    employment_status = SelectField('Employment Status', choices=[
        ('', 'Select Status'), 
        ('employed', 'Employed'), 
        ('unemployed', 'Unemployed'), 
        ('student', 'Student'),
        ('self-employed', 'Self-Employed')
    ])
    documents = FileField('Upload Documents')
    submit = SubmitField('Update Profile')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
        
        user = User(
            email=form.email.data,
            name=form.name.data,
            surname=form.surname.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('auth/register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data) and user.is_active:
            login_user(user)
            user.update_last_login()
            flash('Login successful!', 'success')
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check your email and password.', 'danger')
    
    return render_template('auth/login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('user/dashboard.html')

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = ProfileForm()
    
    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.surname = form.surname.data
        current_user.location = form.location.data
        current_user.gender = form.gender.data
        current_user.age = form.age.data if form.age.data else None
        current_user.qualifications = form.qualifications.data
        current_user.skills = form.skills.data
        current_user.employment_status = form.employment_status.data
        
        # Handle file upload
        if form.documents.data:
            filename = secure_filename(form.documents.data.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            form.documents.data.save(filepath)
            
            # Store document info
            docs = json.loads(current_user.documents or '[]')
            docs.append({
                'filename': filename,
                'uploaded_at': datetime.utcnow().isoformat()
            })
            current_user.documents = json.dumps(docs)
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    # Populate form with current data
    if request.method == 'GET':
        form.name.data = current_user.name
        form.surname.data = current_user.surname
        form.location.data = current_user.location
        form.gender.data = current_user.gender
        form.age.data = str(current_user.age) if current_user.age else ''
        form.qualifications.data = current_user.qualifications
        form.skills.data = current_user.skills
        form.employment_status.data = current_user.employment_status
    
    return render_template('user/profile.html', form=form)

# Admin routes
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
    
    total_users = User.query.count()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                         total_users=total_users, 
                         recent_users=recent_users)

@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/reports')
@login_required
def admin_reports():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Report data
    employment_stats = db.session.query(
        User.employment_status,
        db.func.count(User.id)
    ).group_by(User.employment_status).all()
    
    location_stats = db.session.query(
        User.location,
        db.func.count(User.id)
    ).group_by(User.location).all()
    
    return render_template('admin/reports.html',
                         employment_stats=employment_stats,
                         location_stats=location_stats)

# Create basic templates if they don't exist
@app.route('/create-admin')
def create_admin():
    """Route to create admin user directly"""
    with app.app_context():
        admin = User.query.filter_by(email='admin@elidz.co.za').first()
        if not admin:
            admin = User(
                email='admin@elidz.co.za',
                name='Admin',
                surname='User',
                role='admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            return "Admin user created: admin@elidz.co.za / admin123"
        return "Admin user already exists"

# Initialize database tables
with app.app_context():
    try:
        db.create_all()
        print("✓ Database tables created successfully")
        
        # Create admin user if it doesn't exist
        admin = User.query.filter_by(email='admin@elidz.co.za').first()
        if not admin:
            admin = User(
                email='admin@elidz.co.za',
                name='Admin',
                surname='User',
                role='admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✓ Admin user created: admin@elidz.co.za / admin123")
        else:
            print("✓ Admin user already exists")
            
    except Exception as e:
        print(f"✗ Database initialization error: {e}")

if __name__ == '__main__':
    print("✓ Starting ELIDZ Skills Portal...")
    print("✓ Access the application at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)