# Hospital Management System

A comprehensive web-based Hospital Management System built with Flask, featuring role-based access for Admins, Doctors, and Patients.

## Live Demo

**https://city-hospital-gaurav.vercel.app**

| Role | Username | Password |
| --- | --- | --- |
| Admin | `admin` | `admin123` |
| Doctor | `dr_house` | `password123` |
| Patient | `patient_zero` | `password123` |

Every visitor to the live demo gets a private copy of made-up data, which resets after a day, so feel free to change anything.

## Screenshots

![Home page](docs/home.jpg)

![Patient dashboard](docs/patient.jpg)

![Booking an appointment](docs/booking.jpg)

![Doctor dashboard](docs/doctor.jpg)

![Admin dashboard](docs/admin.jpg)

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
git clone https://github.com/agnihotrigaurav22/Hospital-Management-App.git
cd Hospital-Management-App
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python run.py
```

4. Access the application at `http://localhost:5000`

The first run creates `app.db` with sample data. The logins above work here too. To use another admin password, set `ADMIN_PASSWORD` before the first run.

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
└── requirements.txt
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
