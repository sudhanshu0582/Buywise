# ⚡ BuyWise — Smart Purchase Decision System
### BCA 3rd Year Major Project

A full-stack web application that helps users make smarter purchase decisions
using a structured 8-question assessment framework.

---

## 🚀 Features

| Feature | Description |
|---|---|
| **User Authentication** | Register, login, logout with password hashing |
| **Smart Assessment** | 8-question decision framework with live score preview |
| **Result Analysis** | BUY / THINK AGAIN / DON'T BUY with insight messages |
| **Dashboard** | Stats cards, donut chart, bar chart, trend line chart |
| **Full History** | Searchable, filterable table of all decisions |
| **Regret Tracker** | Mark decisions you regretted later |
| **CSV Export** | Download all your decisions as a spreadsheet |
| **Item Categories** | Electronics, Fashion, Food, Travel, and more |
| **Budget Tracking** | Track price and see money saved/spent |
| **Responsive UI** | Works on mobile, tablet, and desktop |

---

## 🛠️ Tech Stack

- **Backend**: Python 3, Flask
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3 (custom dark theme), Vanilla JS
- **Charts**: Chart.js 4
- **Fonts**: Syne + DM Sans (Google Fonts)

---

## ⚙️ Setup & Run

```bash
# 1. Install dependencies
pip install flask

# 2. Initialize the database
python init_db.py

# 3. Run the application
python app.py

# 4. Open in browser
# http://127.0.0.1:5000
```

---

## 📁 Project Structure

```
buywise/
├── app.py              ← Main Flask application (routes, logic)
├── init_db.py          ← Database initialization script
├── requirements.txt    ← Python dependencies
├── decisions.db        ← SQLite database (auto-created)
├── templates/
│   ├── base.html       ← Sidebar layout & navigation
│   ├── login.html      ← Login page
│   ├── register.html   ← Registration page
│   ├── index.html      ← New decision form
│   ├── result.html     ← Animated result display
│   ├── dashboard.html  ← Analytics dashboard
│   └── history.html    ← Decision history with filters
└── static/
    ├── css/style.css   ← Complete dark theme stylesheet
    └── js/app.js       ← Frontend interactions
```

---

## 📊 Scoring System

| Score | Result |
|---|---|
| 7 – 10 | ✅ BUY |
| 4 – 6  | 🤔 THINK AGAIN |
| 0 – 3  | ❌ DON'T BUY |

Score = `round((yes_answers / 8) × 10)`

---

## 👨‍💻 Developer

Built with Flask + SQLite as a BCA 3rd Year Major Project.
