# City Hospital

A hospital booking system. Patients pick a real free time, doctors write the prescription, and the front desk sees the whole day.

**Try it: https://city-hospital-gaurav.vercel.app** (one click signs you in as a patient, a doctor or the front desk)

![The home page, with a coloured line on the floor leading to each department's door](docs/home.jpg)

Hospitals paint lines on the floor so people can find their way. Pick a department here and follow its line to the door.

## What you can do

**As a patient**, choose a doctor and book a half hour that is really free. Your next visit, past diagnoses and prescriptions are on one page.

![Choosing a time with a doctor](docs/booking.jpg)
![The patient's page with their next visit](docs/patient.jpg)

**As a doctor**, work down the day's list. Each visit shows the patient's history beside the prescription.

![The doctor's day as a list of visits](docs/doctor.jpg)
![Writing a prescription](docs/visit.jpg)

**As the front desk**, see every doctor's day in one grid, look up patients, and manage doctors and their hours.

![Every doctor's day in one grid](docs/frontdesk.jpg)

<img src="docs/phone.jpg" alt="The home page on a phone" width="280">

## How it is built

Python, Flask, SQLAlchemy and SQLite, with server-rendered pages and a little plain JavaScript.

Worth reading in the code:

- **No double booking.** The database has a unique index on doctor, date and time for every visit that isn't cancelled, so it refuses a second person even if both click at once ([`app/models.py`](app/models.py)).
- **Records are kept.** Closing an account cancels what is coming up and leaves past visits alone.
- **A private demo with no database server.** Every visitor to the live demo gets their own sample data. Their changes travel in a signed cookie, so any server can rebuild exactly what they saw ([`app/sandbox.py`](app/sandbox.py)). It resets after a day.

## Run it yourself

```bash
git clone https://github.com/agnihotrigaurav22/Hospital-Management-App.git
cd Hospital-Management-App
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000. The first run creates a database full of made-up data.

| Setting | What it does |
| --- | --- |
| `SECRET_KEY` | Keeps people signed in after a restart |
| `ADMIN_PASSWORD` | Lets `frontdesk` sign in with a password. Set it before the first run |
| `HOSPITAL_TIMEZONE` | The hospital's clock. `Asia/Kolkata` unless you change it |
| `SANDBOX=1` | Gives every visitor their own data, as on the live demo |

This is a student project with invented people. It isn't for real medical records. The typeface is Atkinson Hyperlegible Next, under the SIL Open Font License.
