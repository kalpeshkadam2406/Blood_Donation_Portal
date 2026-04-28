# 🩸 Blood Donation Portal

A web-based application that connects blood donors with recipients. This system allows users to register, search for donors, and manage blood donation requests efficiently.

---

## 📌 Features

* 👤 User Registration & Login (Authentication)
* 🔐 Secure password storage (hashed passwords)
* 🩸 Blood donor registration
* 🔍 Search donors by blood group
* 📞 Contact details for donors
* 📊 Simple and clean interface
* 🗄️ SQLite database integration

---

## 🛠️ Tech Stack

* **Backend:** Python (Flask)
* **Database:** SQLite (SQLAlchemy ORM)
* **Frontend:** HTML, CSS (Flask Templates)
* **Authentication:** Werkzeug Security (Password Hashing)

---

## 📁 Project Structure

```
donation_app/
│── app.py              # Main Flask application
│── database.py         # Database setup (if used)
│── templates/          # HTML templates
│── static/             # CSS, JS, images
│── donation.db         # SQLite database
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/Blood_Donation_Portal.git
cd Blood_Donation_Portal
```

---

### 2️⃣ Create virtual environment (optional but recommended)

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

---

### 3️⃣ Install dependencies

```bash
pip install flask flask_sqlalchemy werkzeug
```

---

### 4️⃣ Run the application

```bash
python app.py
```

---

### 5️⃣ Open in browser

```
http://127.0.0.1:5000/
```

---

## 🗄️ Database

* Uses **SQLite** database (`donation.db`)
* Automatically created when the app runs
* Managed using SQLAlchemy ORM

---

## 🔐 Default Roles

* **User** – Can register and search donors
* **Donor** – Can provide blood details

---

## 🚀 Future Enhancements

* Email/SMS notification system
* Admin dashboard
* Blood request system
* Location-based donor search
* API integration

---

## 👨‍💻 Author

**Kalpesh Kadam**

---

## 📄 License

This project is for educational purposes.

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
