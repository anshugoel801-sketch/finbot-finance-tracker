FinBot 🤖 — Personal Finance Tracker

FinBot is a command-line personal finance assistant built with *Python* and *MySQL*. It helps track expenses, income, and monthly budgets through a simple conversational interface, with secure authentication and an EMI calculator built in.

## Features

- 🔐 *Secure Authentication* — passwords are hashed (SHA-256) before being stored, never saved in plain text
- 💸 *Expense Tracking* — add, view, edit, delete, and search expenses by category
- 📊 *Reports* — total expense, category-wise totals, and monthly expense summaries
- 💰 *Income Tracking* — add and view income, with automatic balance calculation
- 📅 *Monthly Budgeting* — set a budget per month and track spending against it, with history across months
- ⚙️ *Robust Error Handling* — validates user input and handles database errors gracefully
- 🔒 *Secure Configuration* — database credentials are stored in a .env file, never hardcoded

## Tech Stack

- *Python* — core application logic
- *MySQL* — persistent data storage (users, expenses, income, budget, loans)
- *hashlib* — password hashing
- *python-dotenv* — environment variable management

## Setup

1. Clone the repository
   
   git clone https://github.com/anshugoel801-sketch/finbot-finance-tracker.git
   

2. Install dependencies
   
   pip install mysql-connector-python python-dotenv
   

3. Create a .env file in the project root with your MySQL credentials:
   
   DB_HOST=127.0.0.1
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=python
   

4. Run the bot
   
   python finbot.py
   

## Available Commands

add expense · view expense · edit expense · delete expense · search expense · total expense · category total · monthly expense · add income · view income · balance · set budget · budget status · help

## Future Improvements

- Multi-user support with per-user data isolation
- Data export (CSV)
- Visual reports (charts for spending trends)