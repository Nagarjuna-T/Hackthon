from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, PatientProfile, DoctorProfile
from app import bcrypt, login_manager
import random
import string

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def normalize_phone(phone):
    if not phone:
        return ''
    return ''.join(ch for ch in str(phone).strip() if ch.isdigit())


# ============================================================
# LANDING PAGE - Role Selection (Patient / Doctor / Admin)
# ============================================================
@auth_bp.route('/')
def landing():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    return render_template('landing.html')

# ============================================================
# PATIENT LOGIN
# ============================================================
@auth_bp.route('/patient/login', methods=['GET', 'POST'])
def patient_login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    
    if request.method == 'POST':
        phone = request.form.get('phone', '')
        password = request.form.get('password', '')
        normalized_phone = normalize_phone(phone)

        # Debug logging
        current_app.logger.info(f"[LOGIN patient] raw_phone={phone!r} normalized={normalized_phone!r}")

        user = User.query.filter_by(phone=normalized_phone, role='patient').first()
        if not user and phone:
            user = User.query.filter_by(phone=phone.strip(), role='patient').first()

        current_app.logger.info(f"[LOGIN patient] user_found={bool(user)}")
        pw_ok = bool(user) and bcrypt.check_password_hash(user.password_hash, password.strip())
        current_app.logger.info(f"[LOGIN patient] password_ok={pw_ok}")

        if pw_ok:
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.home'))
        else:
            flash('Invalid phone number or password', 'danger')
    
    return render_template('auth/patient_login.html')

# ============================================================
# DOCTOR LOGIN
# ============================================================
@auth_bp.route('/doctor/login', methods=['GET', 'POST'])
def doctor_login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    
    if request.method == 'POST':
        phone = request.form.get('phone', '')
        password = request.form.get('password', '')
        normalized_phone = normalize_phone(phone)

        current_app.logger.info(f"[LOGIN doctor] raw_phone={phone!r} normalized={normalized_phone!r}")

        user = User.query.filter_by(phone=normalized_phone, role='doctor').first()
        if not user and phone:
            user = User.query.filter_by(phone=phone.strip(), role='doctor').first()

        current_app.logger.info(f"[LOGIN doctor] user_found={bool(user)}")
        pw_ok = bool(user) and bcrypt.check_password_hash(user.password_hash, password.strip())
        current_app.logger.info(f"[LOGIN doctor] password_ok={pw_ok}")

        if pw_ok:
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.home'))
        else:
            flash('Invalid phone number or password', 'danger')
    
    return render_template('auth/doctor_login.html')

# ============================================================
# ADMIN LOGIN
# ============================================================
@auth_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    
    if request.method == 'POST':
        phone = request.form.get('phone', '')
        password = request.form.get('password', '')
        normalized_phone = normalize_phone(phone)

        current_app.logger.info(f"[LOGIN admin] raw_phone={phone!r} normalized={normalized_phone!r}")

        user = User.query.filter_by(phone=normalized_phone, role='admin').first()
        if not user and phone:
            user = User.query.filter_by(phone=phone.strip(), role='admin').first()

        current_app.logger.info(f"[LOGIN admin] user_found={bool(user)}")
        pw_ok = bool(user) and bcrypt.check_password_hash(user.password_hash, password.strip())
        current_app.logger.info(f"[LOGIN admin] password_ok={pw_ok}")

        if pw_ok:
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.home'))
        else:
            flash('Invalid phone number or password', 'danger')
    
    return render_template('auth/admin_login.html')

# ============================================================
# PATIENT REGISTRATION
# ============================================================
@auth_bp.route('/patient/register', methods=['GET', 'POST'])
def patient_register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/patient_register.html')
        
        # Normalize and check phone
        normalized_phone = normalize_phone(phone)
        if User.query.filter_by(phone=normalized_phone).first():
            flash('Phone number already registered', 'danger')
            return render_template('auth/patient_register.html')
        
        # Create user
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(
            phone=normalized_phone,
            email=email,
            full_name=full_name,
            role='patient',
            password_hash=hashed_password
        )
        db.session.add(user)
        db.session.flush()
        
        # Create patient profile
        profile = PatientProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('auth.patient_login'))
    
    return render_template('auth/patient_register.html')


# ============================================================
# DOCTOR REGISTRATION
# ============================================================
@auth_bp.route('/doctor/register', methods=['GET', 'POST'])
def doctor_register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))

    if request.method == 'POST':
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/patient_register.html', register_role='doctor')

        normalized_phone = normalize_phone(phone)
        if User.query.filter_by(phone=normalized_phone).first():
            flash('Phone number already registered', 'danger')
            return render_template('auth/patient_register.html', register_role='doctor')

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(
            phone=normalized_phone,
            email=email,
            full_name=full_name,
            role='doctor',
            password_hash=hashed_password
        )
        db.session.add(user)
        db.session.commit()

        flash('Doctor account created successfully! Please login.', 'success')
        return redirect(url_for('auth.doctor_login'))
    # GET -> show registration form
    return render_template('auth/patient_register.html', register_role='doctor')


# ============================================================
# ADMIN REGISTRATION
# ============================================================
@auth_bp.route('/admin/register', methods=['GET', 'POST'])
def admin_register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))

    if request.method == 'POST':
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/patient_register.html', register_role='admin')

        normalized_phone = normalize_phone(phone)
        if User.query.filter_by(phone=normalized_phone).first():
            flash('Phone number already registered', 'danger')
            return render_template('auth/patient_register.html', register_role='admin')

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(
            phone=normalized_phone,
            email=email,
            full_name=full_name,
            role='admin',
            password_hash=hashed_password
        )
        db.session.add(user)
        db.session.commit()

        flash('Admin account created successfully! Please login.', 'success')
        return redirect(url_for('auth.admin_login'))
    # GET -> show registration form
    return render_template('auth/patient_register.html', register_role='admin')

# ============================================================
# FORGOT PASSWORD
# ============================================================
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        phone = request.form.get('phone')
        role = request.form.get('role', 'patient')
        
        user = User.query.filter_by(phone=phone, role=role).first()
        if user:
            # Generate reset code
            reset_code = ''.join(random.choices(string.digits, k=6))
            session['reset_code'] = reset_code
            session['reset_phone'] = phone
            session['reset_role'] = role
            
            # In production, send SMS with reset code
            print(f"[RESET] Reset code for {phone}: {reset_code}")
            flash(f'Password reset code sent to {phone}', 'info')
            return redirect(url_for('auth.reset_password'))
        else:
            flash('No account found with this phone number', 'danger')
    
    return render_template('auth/forgot_password.html')

# ============================================================
# RESET PASSWORD
# ============================================================
@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_code' not in session:
        return redirect(url_for('auth.forgot_password'))
    
    if request.method == 'POST':
        code = request.form.get('code')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if code != session.get('reset_code'):
            flash('Invalid reset code', 'danger')
            return render_template('auth/reset_password.html')
        
        if new_password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/reset_password.html')
        
        phone = session.get('reset_phone')
        role = session.get('reset_role')
        user = User.query.filter_by(phone=phone, role=role).first()
        
        if user:
            user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
            db.session.commit()
            
            # Clear session
            session.pop('reset_code', None)
            session.pop('reset_phone', None)
            session.pop('reset_role', None)
            
            flash('Password reset successful! Please login.', 'success')
            
            if role == 'patient':
                return redirect(url_for('auth.patient_login'))
            elif role == 'doctor':
                return redirect(url_for('auth.doctor_login'))
            else:
                return redirect(url_for('auth.admin_login'))
    
    return render_template('auth/reset_password.html')

# ============================================================
# GOOGLE OAUTH
# ============================================================
@auth_bp.route('/google-login')
def google_login():
    """Redirect to Google OAuth"""
    # Placeholder - in production, implement actual Google OAuth flow
    # For now, show a simulated Google login page
    return render_template('auth/google_login.html')

@auth_bp.route('/google/callback')
def google_callback():
    """Google OAuth callback"""
    # Placeholder for actual Google OAuth callback
    flash('Google login will be implemented with Google Cloud Console credentials', 'info')
    return redirect(url_for('auth.patient_login'))

# ============================================================
# LOGOUT
# ============================================================
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.landing'))
