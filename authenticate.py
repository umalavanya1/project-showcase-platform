from datetime import datetime, timezone
from flask import Blueprint, current_app, flash, make_response, redirect, render_template, request, url_for
from flask_mail import Message
from models import User, Faculty, Student
from flask_login import login_user, login_required, logout_user, current_user
from app import bcrypt, mail, db

app = Blueprint("authenticate",__name__)


@app.route("/")
def home():
    if current_user.is_authenticated:
        if current_user.role == "Faculty":
            response = make_response(redirect(url_for('faculty.faculty_dashboard')))
        elif current_user.role == "Student":
            response = make_response(redirect(url_for('projects.all_projects')))
        else:
            response = make_response(redirect(url_for('admin.admin_dashboard')))
        return no_cache(response)
    return render_template("homepage.html")


#Helper function to prevent catching
def no_cache(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, private, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# Route for Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        department = request.form['department']
        role = request.form['role']
        
        # Password Match Validation
        if password != confirm_password:
            return render_template('registration.html', message={
                'icon': 'error',
                'title': 'Password Mismatch',
                'text': 'Passwords do not match. Please try again.',
                'button_text': 'OK'
            })

        # Check Faculty Role and Email
        if role.lower() == 'faculty':
            faculty = Faculty.query.filter_by(email=email).first()
            if not faculty:
                return render_template('registration.html', message={
                'icon': 'error',
                'title': 'Invalid Faculty Email',
                'text': 'The email provided is not registered as a faculty. Contact administration.',
                'button_text': 'OK'
            })
            else:
                user_id = faculty.faculty_id
        else:
            student = Student.query.filter_by(email=email).first()
            if not student:
                return render_template('registration.html', message={
                'icon': 'error',
                'title': 'Invalid Student Email',
                'text': 'The email provided is not registered as a Student. Contact administration.',
                'button_text': 'OK'
            })
            else:
                user_id=student.student_id
        
        # Check if User already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            if existing_user.is_active:
                return render_template('homepage.html', message={
                    'icon': 'error',
                    'title': 'Already Exist',
                    'text':'User already Registered, Please Login',
                    'button_text': 'OK'
                })
            else:
                # Option to resend confirmation email
                return render_template('registration.html', message={
                    'icon': 'info',
                    'title': 'Activate Account',
                    'text': "User already registered but not activated. Please check your email for the activation link.",
                    'button_text': 'OK'
                    })


        # Create New User
        new_user = User(user_id=user_id,name=name, email=email, password=password, role=role, department=department, is_active=False)
        db.session.add(new_user)
        db.session.commit()

        # Send Confirmation Email
        send_confirmation_email(new_user)
        
        # Success message and redirect
        return render_template('login.html', message = {
            'icon': 'success',
            'title': 'Activate Account',
            'text': 'Registration successful! Please check your email to confirm your account.',
            'button_text': 'OK'
        })
    
    response = make_response(render_template('registration.html'))
    return no_cache(response)


# Function to send confirmation email
def send_confirmation_email(user):
    serializer = current_app.serializer
    token = serializer.dumps(user.email, salt=current_app.config['SECURITY_PASSWORD_SALT'])
    confirm_url = url_for('authenticate.confirm_email', token=token, _external=True)

    msg = Message('Activate Your Account', sender=current_app.config['MAIL_USERNAME'], recipients=[user.email])
    msg.body = f'Click the link to activate your account: {confirm_url}'
    mail.send(msg)


# Route for Confirming Email
@app.route('/confirm_email/<token>')
def confirm_email(token):
    try:
        serializer = current_app.serializer
        # Try to load the token, if expired it will raise an error
        email = serializer.loads(token, salt=current_app.config['SECURITY_PASSWORD_SALT'], max_age=3600)
        user = User.query.filter_by(email=email).first()
        if user:
            user.is_active = True
            db.session.commit()
            return render_template('login.html', message={
                'icon': 'success',
                'title': 'Account Activated',
                'text': 'Your account has been activated. You can now log in.',
                'button_text': 'OK'
            })
        else:
            return render_template('login.html', message={
                'icon': 'error',
                'title': 'Invalid User',
                'text': 'User not found. Please register to activate your account.',
                'button_text': 'OK'
            })
    except Exception as e:
        flash('The confirmation link is invalid or has expired.', 'danger')
        return render_template('login.html', message={
            'icon': 'error',
            'title': 'Invalid Token',
            'text': 'The confirmation link is invalid or has expired. Please try again.',
            'button_text': 'OK'
        })


# Route to Resend Confirmation Email
@app.route('/resend_confirmation', methods=['GET', 'POST'])
def resend_confirmation():
    if request.method == 'POST':
        email = request.form.get('email')
        
        if not email:
            return render_template('resend_confirmation_email.html', message = {
                'icon': 'error',
                'title': 'Invalid Email',
                'text': 'Please provide a valid email to resend the confirmation email.',
                'button_text': 'OK'
            })
        user = User.query.filter_by(email=email).first()
        if not user:
            return render_template('registration.html', message = {
                'icon': 'error',
                'title': 'Invalid Email',
                'text': 'The email provided is not registered. Please register to activate your account.',
                'button_text': 'OK'
            })
        elif not user.is_active:
            send_confirmation_email(user)
            return render_template('login.html', message = {
                'icon': 'success',
                'title': 'Email Sent',
                'text': 'Confirmation email sent. Please check your email to confirm your account.',
                'button_text': 'OK'
                })
        else:
            return render_template('login.html', message = {
                'icon': 'success',
                'title': 'Account Activated',
                'text': 'Your account is already activated. Please login.',
                'button_text': 'OK'
            })  
    response = make_response(render_template('resend_confirmation_email.html'))
    return no_cache(response)

# Route for Login (Basic for this example)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Fetch the user
        user = User.query.filter_by(email=email).first()
        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            return render_template('login.html', message={
                'icon': 'error',
                'title': 'Invalid Credentials',
                'text': 'Invalid email or Password. Please check your details and try login again',
                'button_text': 'OK'
            })
        elif not user.is_active:
            return render_template('login.html', message={
                'icon': 'error',
                'title': 'Account Not Activated',
                'text': 'Your account is not activated. Please check your email for the activation link.',
                'button_text': 'OK'
            })
        # Update last login timestamp
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()

        # Log the user in
        login_user(user)
        flash("Login successful!", "success")

        # Redirect based on user role
        if user.role.lower() == "faculty":
            return redirect(url_for('faculty.faculty_dashboard'))
        elif user.role.lower() == "student":
            return redirect(url_for('projects.all_projects'))
        else:
            return redirect(url_for('authenticate.login'))

    response = make_response(render_template('login.html'))
    return no_cache(response)


# Route to Resend Confirmation Email
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        
        if not email:
            return render_template('forgot_password.html', message = {
                'icon': 'error',
                'title': 'Invalid Email',
                'text': 'Please provide a valid email.',
                'button_text': 'OK'
            })
        user = User.query.filter_by(email=email).first()
        if not user:
            return render_template('registration.html', message = {
                'icon': 'error',
                'title': 'Invalid Email',
                'text': 'The email provided is not registered. Please register.',
                'button_text': 'OK'
            })
        else:
            send_password_reset_email(user)
            return render_template('login.html', message = {
                'icon': 'success',
                'title': 'Email Sent',
                'text': 'Reset Password email sent. Please check your email to reset your password.',
                'button_text': 'OK'
                })

    response = make_response(render_template('forgot_password.html'))
    return no_cache(response)

# Function to send confirmation email
def send_password_reset_email(user):
    serializer = current_app.serializer
    token = serializer.dumps(user.email, salt="password-reset")
    reset_url = url_for('authenticate.reset_password', token=token, _external=True)

    msg = Message('Password Reset', sender=current_app.config['MAIL_USERNAME'], recipients=[user.email])
    msg.body = f'Click the link to reset your password: {reset_url}'
    # mail.send(msg)

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        serializer = current_app.serializer
        email = serializer.loads(token, salt='password-reset', max_age=3600)
    except Exception:
        return render_template('login.html', message={
            'icon': 'error',
            'title': 'Invalid Token',
            'text': 'The password reset link is invalid or has expired. Please try again.',
            'button_text': 'OK'
        })

    if request.method == 'POST':
        new_password = request.form.get('newPassword')
        user = User.query.filter_by(email=email).first()
        if user:
            user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
            db.session.commit()
            return render_template('login.html', message={
                'icon': 'success',
                'title': 'Password Reset',
                'text': 'Password reset successful. Please login with your new password.',
                'button_text': 'OK'
            })
        else:
            return render_template('login.html', message={
                'icon': 'error',
                'title': 'Invalid User',
                'text': 'Please try again',
                'button_text': 'OK'
            })

    response = make_response(render_template('reset_password.html', token=token))
    return no_cache(response)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully!", "success")
    response = make_response(redirect(url_for('authenticate.home')))
    return no_cache(response)

if __name__ == "__main__":
    app.run(debug=True)
