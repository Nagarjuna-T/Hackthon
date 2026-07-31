from flask import Flask, current_app, redirect, url_for
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import Config
from models import db, User, HealthRecord, Prescription, Notification
from datetime import datetime, date, timedelta
import random

# Initialize extensions
login_manager = LoginManager()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    login_manager.login_view = 'auth.landing'
    login_manager.login_message_category = 'info'
    
    # Template context processors
    @app.context_processor
    def inject_now():
        return {'now': datetime.now}
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    from auth import auth_bp
    from dashboard import dashboard_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)

    @app.route('/')
    def index():
        return redirect(url_for('auth.landing'))
    
    # Create database tables and seed data
    with app.app_context():
        db.create_all()
        
        # Create default admin if not exists
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                phone='9999999999',
                full_name='Hospital Admin',
                role='admin',
                password_hash=bcrypt.generate_password_hash('admin123').decode('utf-8')
            )
            db.session.add(admin)
            db.session.commit()
        
# Create demo doctor if not exists
        demo_doctor = User.query.filter_by(phone='8888888888').first()
        if not demo_doctor:
            hashed_pw = bcrypt.generate_password_hash('doctor123').decode('utf-8')
            demo_doctor = User(
                phone='8888888888',
                email='doctor@demo.com',
                full_name='Dr. Amit Verma',
                role='doctor',
                password_hash=hashed_pw
            )
            db.session.add(demo_doctor)
            db.session.flush()
            
            from models import DoctorProfile
            doc_profile = DoctorProfile(
                user_id=demo_doctor.id,
                specialization='General Physician',
                hospital='City Hospital',
                license_no='MCI-12345',
                experience_years=12,
                consultation_fee=500.0
            )
            db.session.add(doc_profile)
        
        # Create demo patient if not exists
        demo_patient = User.query.filter_by(phone='9876543210').first()
        if not demo_patient:
            # Ensure demo_doctor exists
            if not demo_doctor:
                demo_doctor = User.query.filter_by(phone='8888888888').first()
            
            hashed_pw = bcrypt.generate_password_hash('patient123').decode('utf-8')
            demo_patient = User(
                phone='9876543210',
                email='patient@demo.com',
                full_name='Rahul Sharma',
                role='patient',
                password_hash=hashed_pw
            )
            db.session.add(demo_patient)
            db.session.flush()
            
            # Create patient profile
            from models import PatientProfile
            profile = PatientProfile(
                user_id=demo_patient.id,
                age=32,
                gender='M',
                blood_group='A+',
                address='42, MG Road, Mumbai - 400001',
                emergency_contact='9876543211'
            )
            db.session.add(profile)
            
            # Create demo health records
            for i in range(5):
                days_ago = (5 - i) * 7
                record = HealthRecord(
                    patient_id=demo_patient.id,
                    recorded_at=datetime.now() - timedelta(days=days_ago),
                    bp_systolic=random.randint(110, 135),
                    bp_diastolic=random.randint(70, 90),
                    oxygen_level=round(random.uniform(94, 100), 1),
                    blood_sugar=round(random.uniform(85, 140), 1),
                    weight=round(random.uniform(68, 75), 1),
                    blood_percentage=round(random.uniform(12, 16), 1),
                    heart_rate=random.randint(65, 95),
                    hospital=['City Hospital', 'AIIMS', 'Apollo Hospital', 'Fortis', 'Medanta'][i],
                    doctor_name=['Dr. Verma', 'Dr. Gupta', 'Dr. Singh', 'Dr. Patel', 'Dr. Reddy'][i],
                    diagnosis=['Annual checkup - All vitals normal', 
                              'Seasonal fever - Recovered', 
                              'Routine blood test', 
                              'General health assessment',
                              'Follow-up consultation'][i],
                    notes=['Patient is in good health. Recommended regular exercise.',
                          'Prescribed antipyretics. Patient recovered fully.',
                          'All blood parameters within normal range.',
                          'No significant issues found.',
                          'Continue current medication regimen.'][i]
                )
                db.session.add(record)
            
            # Create demo prescriptions
            medicines = [
                ('Paracetamol 650mg', '1 tablet', 'After meals - Morning & Evening', '5 days'),
                ('Vitamin D3 60K', '1 capsule', 'Once a week after breakfast', '4 weeks'),
                ('Iron Supplement', '1 tablet', 'Before breakfast', '30 days'),
                ('Multivitamin', '1 tablet', 'After breakfast', '60 days'),
            ]
            for med_name, dosage, timing, duration in medicines:
                presc = Prescription(
                    patient_id=demo_patient.id,
                    doctor_id=demo_doctor.id,
                    prescribed_date=datetime.now() - timedelta(days=random.randint(1, 15)),
                    medicine_name=med_name,
                    dosage=dosage,
                    timing=timing,
                    duration=duration,
                    notes='Take as prescribed. Avoid missing doses.'
                )
                db.session.add(presc)
            
            # Create demo notifications
            notifications_data = [
                ('Health Checkup Reminder', 'Your annual health checkup is due. Please book an appointment.'),
                ('Blood Test Results Available', 'Your recent blood test results are now available in Records.'),
                ('Appointment Reminder', 'You have an appointment with Dr. Singh tomorrow at 10:00 AM.'),
                ('Medicine Reminder', 'Time to take your Vitamin D3 supplement.'),
                ('Health Tip', 'Stay hydrated! Drink at least 8 glasses of water daily.'),
            ]
            for title, message in notifications_data:
                notif = Notification(
                    user_id=demo_patient.id,
                    title=title,
                    message=message,
                    notification_type='general' if 'Reminder' in title else 'reminder',
                    is_read=random.choice([True, False]),
                    created_at=datetime.now() - timedelta(hours=random.randint(1, 72))
                )
                db.session.add(notif)
            
            db.session.commit()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)

