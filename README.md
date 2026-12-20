# 💰 Personal Expense Tracker
## 🌐 Live Demo

[Click here to use Personal Expense Tracker](https://personalexpensetracker-vkpsfeupdr37nrw5nebri8.streamlit.app/)

A Python-based Personal Expense Tracker built using Streamlit and Supabase PostgreSQL. This application helps users manage their daily expenses, monitor spending habits, set monthly budgets, and generate expense reports.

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
- PostgreSQL
- Supabase
- Pandas
- Plotly
- Psycopg2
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
## 📸 Project Screenshots

### Screenshot 1 – Dashboard
![Dashboard](ss1.png)

### Screenshot 2 – Expense Management
![Expense Management](ss2.png)

### Screenshot 3 – Expense Records
![Monthly Budget](ss3.png)

### Screenshot 4 – Monthly Budget
![Expense Reports](ss4.png)

### Screenshot 5 – Analytics and Reports
![Analytics and Reports](ss5.png)

## 🗄️ Database

This project uses Supabase PostgreSQL to store expense records locally. The database is created automatically when the application runs.

## 🎯 Purpose

This project was created to practice Python programming, database management, data analysis, and building interactive web applications using Streamlit.

## 👩‍💻 Author

JASNOOR TEJA
