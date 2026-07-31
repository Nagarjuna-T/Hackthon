# MEDIVERSE - Hospital Management System

## 📋 Updated Implementation Plan

### Tech Stack
| Component | Technology |
|-----------|-----------|
| **Frontend** | HTML5, CSS3 (Bootstrap 5), JavaScript |
| **Backend** | Flask 3.1.3 (Python 3.9) |
| **Database** | MySQL (via pymysql) |
| **Auth** | Flask-Login, Flask-Bcrypt, Google OAuth |
| **Maps** | Google Maps API for Location autocomplete |

### Current Environment (Already Installed)
- ✅ Python 3.9.6
- ✅ Flask 3.1.3
- ✅ Flask-Bcrypt 1.0.1
- ✅ Flask-Login 0.6.3
- ✅ pymysql 1.2.0
- ⚠️ MySQL Server (needs to be installed)

---

## 📁 Project Structure

```
Mediverse/
├── app.py                      # Flask application entry point
├── config.py                   # Configuration (DB, OAuth, etc.)
├── requirements.txt
├── models.py                   # SQLAlchemy models
├── forms.py                    # WTForms
├── auth.py                     # Auth routes (login/register)
├── dashboard.py                # Dashboard routes
├── api.py                      # API endpoints
├── utils.py                    # Helper functions
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── images/
│       └── (logo placeholders)
├── templates/
│   ├── base.html
│   ├── landing.html            # Role selection (Patient/Doctor/Admin)
│   ├── auth/
│   │   ├── patient_login.html
│   │   ├── doctor_login.html
│   │   ├── admin_login.html
│   │   ├── patient_register.html
│   │   └── forgot_password.html
│   └── dashboard/
│       ├── base_dashboard.html  # 2 nav bars layout
│       ├── home.html            # 6 health metric boxes
│       ├── records.html         # All visit records
│       ├── record_detail.html   # Single record detail
│       ├── bookings.html        # Appointment booking
│       ├── notifications.html   # Health reminders
│       ├── about.html           # App info
│       ├── prescription.html    # Medicines
│       ├── settings.html        # Settings
│       └── profile.html         # User profile
└── migrations/
```

---

## 🗄️ Database Schema (MySQL)

### users
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK, AI) | |
| phone | VARCHAR(15) (UNIQUE) | Login identifier |
| email | VARCHAR(100) | |
| password_hash | VARCHAR(255) | Bcrypt hashed |
| role | ENUM('patient','doctor','admin') | |
| full_name | VARCHAR(100) | |
| profile_pic | VARCHAR(255) | URL/path |
| google_id | VARCHAR(255) | Google OAuth |
| created_at | DATETIME | |

### patient_profiles
| Column | Type |
|--------|------|
| id | INT (PK) |
| user_id | INT (FK → users) |
| age | INT |
| gender | ENUM('M','F','Other') |
| address | TEXT |
| blood_group | VARCHAR(5) |

### doctor_profiles
| Column | Type |
|--------|------|
| id | INT (PK) |
| user_id | INT (FK → users) |
| specialization | VARCHAR(100) |
| hospital | VARCHAR(100) |
| license_no | VARCHAR(50) |

### health_records
| Column | Type |
|--------|------|
| id | INT (PK) |
| patient_id | INT (FK → users) |
| recorded_at | DATETIME |
| bp_systolic | INT |
| bp_diastolic | INT |
| oxygen_level | FLOAT |
| blood_sugar | FLOAT |
| weight | FLOAT |
| blood_percentage | FLOAT |
| heart_rate | INT |
| hospital | VARCHAR(100) |
| doctor_name | VARCHAR(100) |
| diagnosis | TEXT |
| notes | TEXT |

### bookings
| Column | Type |
|--------|------|
| id | INT (PK) |
| patient_id | INT (FK) |
| doctor_id | INT (FK) |
| location | VARCHAR(100) |
| area | VARCHAR(100) |
| hospital_name | VARCHAR(100) |
| date | DATE |
| time_slot | VARCHAR(20) |
| status | ENUM('pending','confirmed','cancelled') |
| created_at | DATETIME |

### prescriptions
| Column | Type |
|--------|------|
| id | INT (PK) |
| patient_id | INT (FK) |
| doctor_id | INT (FK) |
| prescribed_date | DATE |
| medicine_name | VARCHAR(100) |
| dosage | VARCHAR(50) |
| timing | VARCHAR(100) |
| duration | VARCHAR(50) |
| notes | TEXT |

### notifications
| Column | Type |
|--------|------|
| id | INT (PK) |
| user_id | INT (FK) |
| title | VARCHAR(200) |
| message | TEXT |
| is_read | BOOLEAN |
| created_at | DATETIME |

---

## 🔐 Authentication Flow

### Landing Page → 3 Role Icons
```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   👤 Patient │  │   🩺 Doctor  │  │   🛡️ Admin  │
│   Click →    │  │   Click →   │  │   Click →   │
│  Login Page  │  │  Login Page │  │  Login Page │
└─────────────┘  └─────────────┘  └─────────────┘
```

### Patient Login Page
- 📱 Phone Number (input)
- 🔒 Password (input)
- 🔑 **Login** button
- ❓ **Forgot Password?** link
- ✨ **Create an Account** link
- 🌐 **Continue with Google** button

### Doctor / Admin Login Pages
- 📱 Phone Number
- 🔒 Password
- 🔑 Login button
- ❓ Forgot Password? link

---

## 🖥️ Dashboard Layout

### Bar 1 (Top Bar)
```
┌─────────────────────────────────────────────────────┐
│ 🏥 Hospital Government of India      👤 Profile Name│
│ (Logo)                              (Icon + Name)  │
└─────────────────────────────────────────────────────┘
```

### Bar 2 (Navigation Bar)
```
┌─────────────────────────────────────────────────────┐
│ 🏠 Home  📋 Records  📅 Bookings  🔔 Notifications  │
│ ⚙️ Settings  ℹ️ About Us  💊 Prescription           │
└─────────────────────────────────────────────────────┘
```

---

## 📄 Page Details

### 1. Home Page
- 6 Metric Boxes showing latest health data:
  - 🩸 **BP** (Systolic/Diastolic) - e.g., "120/80 mmHg"
  - 💨 **O2 Level** - e.g., "98%"
  - 🍬 **Sugar** - e.g., "110 mg/dL"
  - ⚖️ **Weight** - e.g., "72 kg"
  - 🩸 **Blood %** - e.g., "14.5 g/dL"
  - ❤️ **Heart Rate** - e.g., "72 bpm"

### 2. Records Page
- List of all hospital visits (date, hospital, doctor)
- Click a record → Detail view with full report
- New health data auto-updates the Home page metrics

### 3. Bookings Page
- **Location**: Type or auto-detect → autocomplete suggestions
- **Area**: Popular areas in selected location
- **Hospital**: Dropdown of hospitals in that area
- **Doctor**: Available doctors in selected hospital
- **Date**: Calendar picker
- **Book/Check**: 
  - ✅ If slots free → Popup: "Booking Accepted! Date: DD/MM/YYYY, Time: HH:MM"
  - ❌ If no slots → Popup: "Booking Denied - No slots available"

### 4. Notifications
- Health checkup reminders
- Medicine reminders
- System notifications

### 5. About Us
- App purpose & features
- Icon guide
- Hospital information

### 6. Prescription
- Current medicines list
- Medicine name, dosage, timing, duration
- Prescribed by doctor

### 7. Settings
- Profile edit
- Password change
- Notification preferences
- App preferences

### 8. Profile (Top-right icon click)
- Full name, phone, email
- Blood group, age, gender
- Profile picture
- Edit option

---

## ✅ Implementation Steps (18 Steps)

### Phase 1: Project Setup
- [ ] **Step 1**: Install MySQL Server & create database
- [ ] **Step 2**: Create Flask project structure & config
- [ ] **Step 3**: Build all database models & create tables

### Phase 2: Authentication
- [ ] **Step 4**: Build Landing page with role selection icons
- [ ] **Step 5**: Build Patient Login page (Phone + Password + Google)
- [ ] **Step 6**: Build Patient Registration page
- [ ] **Step 7**: Build Doctor & Admin Login pages
- [ ] **Step 8**: Implement Forgot Password flow
- [ ] **Step 9**: Implement Google OAuth

### Phase 3: Dashboard
- [ ] **Step 10**: Build Dashboard base layout (2 nav bars)
- [ ] **Step 11**: Build Home page with 6 health metric boxes
- [ ] **Step 12**: Build Records page with drill-down detail
- [ ] **Step 13**: Build Bookings page (Location → Area → Hospital → Doctor → Book)
- [ ] **Step 14**: Build Notifications page
- [ ] **Step 15**: Build About Us page
- [ ] **Step 16**: Build Prescription page
- [ ] **Step 17**: Build Settings & Profile pages

### Phase 4: Polish
- [ ] **Step 18**: Responsive styling, testing & final touches
