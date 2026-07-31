# MediVerse

A Flask-based healthcare dashboard application for patients, doctors, and admins.

## Requirements

- Python 3.9+
- MySQL server (if using MySQL)
- Recommended Python packages from `requirements.txt`

## Setup

1. Create a virtual environment and activate it:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

## SQLite (default)

The app currently defaults to SQLite using `mediverse.db`.

Run:

```powershell
python app.py
```

Then open:

- `http://127.0.0.1:5000/`

## MySQL (optional)

If you'd like to use MySQL instead, configure the connection string with an environment variable.

Example:

```powershell
$env:SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://username:password@localhost/mediverse'
python app.py
```

On Linux/macOS:

```bash
export SQLALCHEMY_DATABASE_URI='mysql+pymysql://username:password@localhost/mediverse'
python app.py
```

## Recommended MySQL database setup

1. Create the database:

```sql
CREATE DATABASE mediverse;
```

2. Ensure the MySQL user has access:

```sql
GRANT ALL PRIVILEGES ON mediverse.* TO 'username'@'localhost' IDENTIFIED BY 'password';
FLUSH PRIVILEGES;
```

## App URLs

- `http://127.0.0.1:5000/`
- `http://127.0.0.1:5000/auth/`
- `http://127.0.0.1:5000/auth/patient/login`
- `http://127.0.0.1:5000/auth/doctor/login`
- `http://127.0.0.1:5000/auth/admin/login`
- `http://127.0.0.1:5000/auth/patient/register`
- `http://127.0.0.1:5000/auth/doctor/register`
- `http://127.0.0.1:5000/auth/admin/register`
- `http://127.0.0.1:5000/dashboard/home`

## Notes

- `config.py` reads `SQLALCHEMY_DATABASE_URI` from the environment.
- If not set, the app continues using SQLite.
- Make sure `PyMySQL` or `mysqlclient` is installed if MySQL is used.
