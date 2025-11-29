# Hospital Management System

A comprehensive web-based Hospital Management System built with Flask, featuring role-based access for Admins, Doctors, and Patients.

## Features

### Admin Features
- Manage doctors and patients
- View all appointments
- Add/Edit/Delete doctor profiles
- Manage patient records

### Doctor Features
- View and manage appointments
- Set weekly availability schedule
- Record patient treatments
- View patient medical history
- Update profile and specialization

### Patient Features
- Search for doctors by specialization
- Book appointments with available doctors
- View appointment history
- View medical history and treatments
- Update profile with age and gender information

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF

## Local Setup

1. Clone the repository:
```bash
git clone https://github.com/23f3001592/Hospital-Management-App-V1.git
cd Hospital-Management-App-V1
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Initialize the database:
```bash
python init_db.py
```

4. Run the application:
```bash
python run.py
```

5. Access the application at `http://localhost:5000`

## Default Credentials

### Admin
- Username: `admin`
- Password: `admin123`

### Doctor
- Username: `dr_house`
- Password: `password123`

### Patient
- Username: `patient_zero`
- Password: `password123`

## Deployment Options

Since this app uses SQLite, here are better hosting options:

### 1. **Railway** (Recommended for SQLite)
- Supports persistent storage
- Free tier available
- Easy deployment from GitHub
- Visit: https://railway.app

### 2. **Render**
- Supports persistent disks
- Free tier available
- Auto-deploy from GitHub
- Visit: https://render.com

### 3. **PythonAnywhere**
- Specifically designed for Python apps
- Supports SQLite
- Free tier available
- Visit: https://www.pythonanywhere.com

## Project Structure

```
hospital_management/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── forms.py
│   ├── routes/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── doctor.py
│   │   ├── main.py
│   │   └── patient.py
│   ├── static/
│   │   └── css/
│   │       └── style.css
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── admin/
│       ├── doctor/
│       ├── patient/
│       └── auth/
├── config.py
├── run.py
├── init_db.py
├── requirements.txt
└── vercel.json
```

## Database Schema

- **User**: Stores user credentials and basic info (role, name, email, phone, address, age, gender)
- **Doctor**: Doctor-specific info (specialization, bio, availability)
- **Appointment**: Appointment records (patient, doctor, date, time, status, notes)
- **Treatment**: Medical treatment records (appointment, diagnosis, prescription, notes)

## UI/UX Features

- Modern gradient homepage with animated floating cards
- Soft lavender background theme throughout
- Role-based dashboards with clean card layouts
- Responsive design for all screen sizes
- Interactive hover effects and smooth transitions
- Comprehensive back navigation
- Weekly availability calendar for doctors
- Patient information cards with avatars
- Color-coded status badges
