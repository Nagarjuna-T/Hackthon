from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, User, HealthRecord, Booking, Prescription, Notification, DoctorProfile
from datetime import datetime, date, timedelta
import random

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

# ============================================================
# DASHBOARD HOME - Health Metrics
# ============================================================
@dashboard_bp.route('/')
@dashboard_bp.route('/home')
@login_required
def home():
    # Get the latest health record for the patient
    latest_record = HealthRecord.query.filter_by(
        patient_id=current_user.id
    ).order_by(HealthRecord.recorded_at.desc()).first()
    
    # Get all records for charts/history
    all_records = HealthRecord.query.filter_by(
        patient_id=current_user.id
    ).order_by(HealthRecord.recorded_at.desc()).limit(10).all()
    
    # Get unread notifications count
    unread_notifications = Notification.query.filter_by(
        user_id=current_user.id, is_read=False
    ).count()
    
    sample_records = None
    if not all_records:
        sample_records = [
            {
                'id': None,
                'recorded_at': datetime.now() - timedelta(days=3),
                'hospital': 'City Hospital',
                'doctor_name': 'Dr. Mehta',
                'bp_systolic': 118,
                'bp_diastolic': 78,
                'oxygen_level': 97.5,
                'blood_sugar': 99.0,
                'weight': 71.5,
                'blood_percentage': 14.2,
                'heart_rate': 74,
                'diagnosis': 'Routine wellness check-up with stable vitals.',
                'notes': 'Continue current diet and exercise plan.'
            },
            {
                'id': None,
                'recorded_at': datetime.now() - timedelta(days=10),
                'hospital': 'Apollo Hospital',
                'doctor_name': 'Dr. Singh',
                'bp_systolic': 121,
                'bp_diastolic': 80,
                'oxygen_level': 98.3,
                'blood_sugar': 103.6,
                'weight': 72.8,
                'blood_percentage': 13.8,
                'heart_rate': 76,
                'diagnosis': 'Annual health screening; all values within normal range.',
                'notes': 'Recommended vitamin D supplements.'
            },
            {
                'id': None,
                'recorded_at': datetime.now() - timedelta(days=17),
                'hospital': 'Fortis',
                'doctor_name': 'Dr. Patel',
                'bp_systolic': 115,
                'bp_diastolic': 76,
                'oxygen_level': 96.8,
                'blood_sugar': 95.4,
                'weight': 72.0,
                'blood_percentage': 14.0,
                'heart_rate': 73,
                'diagnosis': 'Follow-up check after minor cold. Recovery good.',
                'notes': 'Stay hydrated and rest well.'
            }
        ]
    
    return render_template('dashboard/home.html',
                         latest_record=latest_record,
                         all_records=all_records or sample_records,
                         unread_notifications=unread_notifications,
                         show_sample_records=not all_records)

# ============================================================
# RECORDS - All Medical Records
# ============================================================
@dashboard_bp.route('/records')
@login_required
def records():
    all_records = HealthRecord.query.filter_by(
        patient_id=current_user.id
    ).order_by(HealthRecord.recorded_at.desc()).all()
    
    return render_template('dashboard/records.html', records=all_records)

# ============================================================
# RECORD DETAIL - Single Record View
# ============================================================
@dashboard_bp.route('/records/<int:record_id>')
@login_required
def record_detail(record_id):
    record = HealthRecord.query.get_or_404(record_id)
    
    if record.patient_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard.records'))
    
    return render_template('dashboard/record_detail.html', record=record)

# ============================================================
# BOOKINGS - Appointment Booking
# ============================================================
@dashboard_bp.route('/bookings', methods=['GET', 'POST'])
@login_required
def bookings():
    if request.method == 'POST':
        location = request.form.get('location')
        area = request.form.get('area')
        hospital_name = request.form.get('hospital_name')
        doctor_id = request.form.get('doctor_id')
        booking_date = request.form.get('date')
        time_slot = request.form.get('time_slot')
        
        # Check if slot is already booked (max 5 bookings per slot)
        existing_bookings = Booking.query.filter_by(
            hospital_name=hospital_name,
            doctor_id=doctor_id,
            date=datetime.strptime(booking_date, '%Y-%m-%d').date(),
            time_slot=time_slot,
            status='confirmed'
        ).count()
        
        if existing_bookings >= 5:
            return jsonify({
                'status': 'denied',
                'message': 'Booking Denied - No slots available on this date and time.'
            })
        
        # Create booking
        booking = Booking(
            patient_id=current_user.id,
            doctor_id=int(doctor_id),
            location=location,
            area=area,
            hospital_name=hospital_name,
            date=datetime.strptime(booking_date, '%Y-%m-%d').date(),
            time_slot=time_slot,
            status='confirmed'
        )
        db.session.add(booking)
        
        # Create notification
        notification = Notification(
            user_id=current_user.id,
            title='Booking Confirmed',
            message=f'Your appointment at {hospital_name} on {booking_date} at {time_slot} has been confirmed.',
            notification_type='booking'
        )
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'status': 'accepted',
            'message': f'Booking Accepted!\nDate: {booking_date}\nTime: {time_slot}\nHospital: {hospital_name}'
        })
    
    # Get all bookings
    user_bookings = Booking.query.filter_by(
        patient_id=current_user.id
    ).order_by(Booking.date.desc()).all()
    
    return render_template('dashboard/bookings.html', bookings=user_bookings)

# ============================================================
# API: Get Areas for Location
# ============================================================
@dashboard_bp.route('/api/areas/<location>')
@login_required
def get_areas(location):
    # Simulated areas data - in production, use Google Maps API
    areas = {
        'mumbai': ['Andheri', 'Bandra', 'Colaba', 'Dadar', 'Juhu', 'Malad', 'Powai', 'Worli'],
        'delhi': ['Connaught Place', 'Dwarka', 'Hauz Khas', 'Karol Bagh', 'Lajpat Nagar', 'Rohini', 'Saket'],
        'bangalore': ['BTM Layout', 'Electronic City', 'Indiranagar', 'Jayanagar', 'Koramangala', 'Whitefield'],
        'hyderabad': ['Banjara Hills', 'Gachibowli', 'Hitech City', 'Jubilee Hills', 'Kukatpally', 'Madhapur'],
        'chennai': ['Adyar', 'Anna Nagar', 'Guindy', 'Nungambakkam', 'T Nagar', 'Velachery'],
        'kolkata': ['Ballygunge', 'Dum Dum', 'Howrah', 'New Town', 'Park Street', 'Salt Lake'],
        'pune': ['Baner', 'Hinjewadi', 'Kalyani Nagar', 'Koregaon Park', 'Shivaji Nagar', 'Viman Nagar'],
        'ahmedabad': ['Bodakdev', 'CG Road', 'Maninagar', 'Navrangpura', 'Satellite', 'Vastrapur']
    }
    
    location_lower = location.lower().strip()
    if location_lower in areas:
        return jsonify({'areas': areas[location_lower]})
    else:
        return jsonify({'areas': ['Popular Area 1', 'Popular Area 2', 'Popular Area 3', 'Central Area']})

# ============================================================
# API: Get Hospitals for Area
# ============================================================
@dashboard_bp.route('/api/hospitals/<area>')
@login_required
def get_hospitals(area):
    # Simulated hospitals data - in production, use Google Maps API
    hospitals = [
        {'id': 1, 'name': 'City General Hospital', 'address': 'Main Road, ' + area},
        {'id': 2, 'name': 'Apollo Hospital', 'address': 'Sector 5, ' + area},
        {'id': 3, 'name': 'Fortis Healthcare', 'address': 'Phase 2, ' + area},
        {'id': 4, 'name': 'AIIMS Hospital', 'address': 'Medical College Road, ' + area},
        {'id': 5, 'name': 'Max Hospital', 'address': 'Ring Road, ' + area},
        {'id': 6, 'name': 'Medanta Hospital', 'address': 'Civil Lines, ' + area},
    ]
    return jsonify({'hospitals': hospitals})

# ============================================================
# API: Get Doctors for Hospital
# ============================================================
@dashboard_bp.route('/api/doctors/<int:hospital_id>')
@login_required
def get_doctors(hospital_id):
    # Simulated doctors data
    doctors = [
        {'id': 1, 'name': 'Dr. Rajesh Kumar', 'specialization': 'Cardiologist'},
        {'id': 2, 'name': 'Dr. Priya Sharma', 'specialization': 'Physician'},
        {'id': 3, 'name': 'Dr. Amit Patel', 'specialization': 'Orthopedic'},
        {'id': 4, 'name': 'Dr. Sneha Reddy', 'specialization': 'Pediatrician'},
        {'id': 5, 'name': 'Dr. Vikram Singh', 'specialization': 'Neurologist'},
        {'id': 6, 'name': 'Dr. Anjali Gupta', 'specialization': 'Gynecologist'},
    ]
    return jsonify({'doctors': doctors})

# ============================================================
# API: Get Available Time Slots
# ============================================================
@dashboard_bp.route('/api/slots/<int:doctor_id>/<date>')
@login_required
def get_time_slots(doctor_id, date):
    # Generate time slots
    slots = [
        '09:00 AM', '09:30 AM', '10:00 AM', '10:30 AM', '11:00 AM', '11:30 AM',
        '02:00 PM', '02:30 PM', '03:00 PM', '03:30 PM', '04:00 PM', '04:30 PM'
    ]
    
    # Check booked slots
    try:
        booking_date = datetime.strptime(date, '%Y-%m-%d').date()
        booked_slots = Booking.query.filter_by(
            doctor_id=doctor_id,
            date=booking_date,
            status='confirmed'
        ).with_entities(Booking.time_slot).all()
        booked_slots = [slot[0] for slot in booked_slots]
        
        available_slots = [slot for slot in slots if slot not in booked_slots or booked_slots.count(slot) < 5]
    except:
        available_slots = slots
    
    return jsonify({'slots': available_slots})

# ============================================================
# NOTIFICATIONS
# ============================================================
@dashboard_bp.route('/notifications')
@login_required
def notifications():
    user_notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).all()
    
    # Mark all as read
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    
    return render_template('dashboard/notifications.html', notifications=user_notifications)

# ============================================================
# PRESCRIPTION
# ============================================================
@dashboard_bp.route('/prescription')
@login_required
def prescription():
    prescriptions = Prescription.query.filter_by(
        patient_id=current_user.id
    ).order_by(Prescription.prescribed_date.desc()).all()
    
    return render_template('dashboard/prescription.html', prescriptions=prescriptions)

# ============================================================
# ABOUT US
# ============================================================
@dashboard_bp.route('/about')
@login_required
def about():
    return render_template('dashboard/about.html')

# ============================================================
# SETTINGS
# ============================================================
@dashboard_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            current_user.full_name = request.form.get('full_name', current_user.full_name)
            current_user.email = request.form.get('email', current_user.email)
            
            if current_user.role == 'patient' and current_user.patient_profile:
                profile = current_user.patient_profile
                profile.age = request.form.get('age', profile.age)
                profile.gender = request.form.get('gender', profile.gender)
                profile.address = request.form.get('address', profile.address)
                profile.blood_group = request.form.get('blood_group', profile.blood_group)
                profile.emergency_contact = request.form.get('emergency_contact', profile.emergency_contact)
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        
        elif action == 'change_password':
            from app import bcrypt
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if not bcrypt.check_password_hash(current_user.password_hash, current_password):
                flash('Current password is incorrect', 'danger')
            elif new_password != confirm_password:
                flash('New passwords do not match', 'danger')
            elif len(new_password) < 6:
                flash('Password must be at least 6 characters', 'danger')
            else:
                current_user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
                db.session.commit()
                flash('Password changed successfully!', 'success')
    
    return render_template('dashboard/settings.html')

# ============================================================
# PROFILE
# ============================================================
@dashboard_bp.route('/profile')
@login_required
def profile():
    return render_template('dashboard/profile.html')

# ============================================================
# SEARCH LOCATIONS (for autocomplete)
# ============================================================
@dashboard_bp.route('/api/search-locations')
@login_required
def search_locations():
    query = request.args.get('q', '').lower()
    
    locations = [
        'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata',
        'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow', 'Surat', 'Chandigarh',
        'Bhopal', 'Indore', 'Nagpur', 'Patna', 'Vadodara', 'Guwahati',
        'Thane', 'Agra', 'Varanasi', 'Nashik', 'Meerut', 'Faridabad'
    ]
    
    if query:
        filtered = [loc for loc in locations if query in loc.lower()][:8]
    else:
        filtered = locations[:8]
    
    return jsonify({'locations': filtered})
