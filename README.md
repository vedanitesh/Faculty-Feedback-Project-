# Faculty Feedback System

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-2.3.2-green)
![SQLite](https://img.shields.io/badge/SQLite-database-orange)

---

## **Project Overview**

The **Faculty Feedback System** is a web-based application built using **Flask** and **SQLite** that allows students to provide anonymous feedback for faculty members. Faculty and admin users can view, analyze, and manage feedback efficiently.

This project is designed for academic institutions to **collect, visualize, and improve teaching quality**.

---

## **Features**

### **Admin**
- Login securely  
- Add, view, update, and delete faculty data  
- Manage student accounts  
- View feedback submitted by students  
- Calculate average feedback for faculty  
- Update contact details and password dynamically  

### **Faculty**
- Login  
- Update profile and password  
- View feedback submitted by students  
- Check average feedback scores  

### **Student**
- Register and login  
- View and update profile  
- Update password  
- Choose faculty and submit feedback  

---

## **Technology Stack**
- **Backend:** Python 3.10+, Flask  
- **Database:** SQLite  
- **Frontend:** HTML, CSS, Bootstrap, Jinja2 templates  
- **Security:** Password hashing with Werkzeug  

---

## **Project Structure**
faculty_feedback_project/
│
├─ templates/ # HTML templates for pages (login, register, dashboard)
├─ static/ # CSS, images, JS files
├─ app.py # Main Flask application
├─ feedback.db # SQLite database
├─ requirements.txt # Python dependencies
└─ README.md # Project documentation


---

## **Installation & Setup**

1. Clone the repository:
# Clone the repository from GitHub
git clone https://github.com/vedanitesh/Faculty-Feedback-Project-.git

# Move into the project folder
cd Faculty-Feedback-Project-
2.Create a virtual environment and activate it:
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Linux/Mac
source venv/bin/activate

3.Install dependencies:
pip install -r requirements.txt

4.Run the application:
python app.py
5.Open in browser:
http://127.0.0.1:5000/






