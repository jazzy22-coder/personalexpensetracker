# 💰 Personal Expense Tracker

A modern personal finance management application built with Python and Streamlit. It provides secure user authentication, expense tracking, monthly budgeting, interactive analytics, and downloadable expense reports.
A beginner-friendly Python project to record, manage, and analyze daily expenses using Streamlit and SQLite.

## 🚀 Features

- Add new expenses with amount, category, date, and description.
- View all recorded expenses.
- Delete expenses.
- View total expenses.
- View current month's spending.
- Visualize category-wise spending with a pie chart.
- Store expense records in an SQLite database.

## 🛠️ Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Plotly

## 📁 Project Structure

```text
Personal-Expense-Tracker/
│
├── app.py
├── database.py
├── analysis.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── data/
    └── expenses.db
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd Personal-Expense-Tracker
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment (Windows PowerShell)

```powershell
.\venv\Scripts\Activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your web browser.

## 🗄️ Database

This project uses SQLite to store expense records locally. The database is created automatically when the application runs.

## 🎯 Purpose

This project was created to practice Python programming, database management, data analysis, and building interactive web applications using Streamlit.

## 👩‍💻 Author

JASNOOR TEJA
