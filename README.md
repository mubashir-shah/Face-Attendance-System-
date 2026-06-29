# Face Attendance System 🚀

A professional-grade Face Recognition Attendance System built with Python, Flask, OpenCV, and the `face_recognition` library. This system provides a complete solution for managing staff/student attendance using biometric recognition.

## ✨ Features

- **🛡️ Admin Dashboard:** High-level overview of attendance, users, and system health.
- **📸 Face Recognition:** Real-time face detection and identification via webcam.
- **📝 User Management:** Register users with multiple face samples, departments, and roles.
- **📊 Attendance Logs:** Track daily check-ins and check-outs with confidence scores.
- **📈 Advanced Reporting:** Daily, weekly, monthly, and individual attendance analytics with charts.
- **📄 Data Export:** Export attendance records as professional PDF reports or CSV files.
- **🌓 Modern UI:** Responsive design with a sleek dashboard, dark mode, and smooth transitions.
- **🔒 Privacy First:** Biometric data is stored securely as mathematical encodings; includes a privacy consent section.

## 🛠️ Tech Stack

- **Backend:** Flask, Flask-SQLAlchemy, Flask-Login
- **AI/ML:** OpenCV, `face_recognition` (dlib-based), NumPy
- **Database:** SQLite (local version, compatible with PostgreSQL/MySQL via SQLAlchemy)
- **Frontend:** Bootstrap 5, Chart.js, Vanilla JS, Jinja2 Templates
- **Reporting:** ReportLab (PDF), CSV

## 📥 Installation

### 1. Prerequisites
- Python 3.9 or higher
- CMake (Required for `dlib` installation)
- A working webcam

### 2. Clone the Repository
```bash
git clone <repository-url>
cd "Face Recognization System"
```

### 3. Set Up Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```
> [!NOTE]
> Installing `dlib` can take several minutes as it compiles C++ code. Ensure you have Build Tools (Visual Studio on Windows, build-essential on Linux/macOS) installed.

### 5. Initialize Database
```bash
python database/init_db.py
```
This will create the database tables and seed the default admin account.

## 🚀 Getting Started

1. **Run the Application:**
   ```bash
   python app.py
   ```
2. **Access the Dashboard:**
   Open [http://localhost:5000](http://localhost:5000) in your browser.
3. **Login:**
   - **Username:** `admin`
   - **Password:** `admin123`
4. **Register a User:**
   Go to **Register User**, fill in the details, and capture a face image.
5. **Start Attendance:**
   Go to **Face Attendance**, click **Start**, and look into the camera.

## 📁 Project Structure
```text
face_attendance_system/
├── app.py                # App entry point
├── config.py             # Configuration settings
├── database/             # SQLite DB & Init script
├── models/               # SQLAlchemy Models
├── services/             # Face Recog & Attendance logic
├── routes/               # Flask Blueprints (Auth, Users, etc.)
├── static/               # CSS, JS, Captured Images
├── templates/            # HTML Templates (Bootstrap 5)
└── utils/                # Security & Export helpers
```

## 🔒 Security & Privacy
- Passwords are hashed using PBKDF2 with SHA256.
- Face data is stored as a 128-dimensional vector (embedding), not just raw images.
- Includes a dedicated **Settings & Privacy** page to manage data consent.

---
*Created for portfolio and university projects. Suitable for real-world office/classroom demos.*
