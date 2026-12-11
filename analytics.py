import pandas as pd
from database import connect_db


# Read transaction data
def load_data():

    connection = connect_db()

    df = pd.read_sql_query(
        "SELECT * FROM transactions",
        connection
    )

    connection.close()

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["amount"] = pd.to_numeric(df["amount"])

    return df


# Calculate financial summary
def financial_summary():

    df = load_data()

    if df.empty:
        return {
            "total_income": 0,
            "total_expenses": 0,
            "savings": 0
        }

    income = df.loc[
        df["type"] == "Income", "amount"
    ].sum()

    expenses = df.loc[
        df["type"] == "Expense", "amount"
    ].sum()

    return {
        "total_income": income,
        "total_expenses": expenses,
        "savings": income - expenses
    }


# Category-wise expense analysis
def category_analysis():

    df = load_data()

    expenses = df[df["type"] == "Expense"]

    return expenses.groupby("category")["amount"].sum()


# Monthly expense analysis
def monthly_analysis():

    df = load_data()

    expenses = df[df["type"] == "Expense"].copy()

    expenses["month"] = expenses["date"].dt.to_period("M")

    return expenses.groupby("month")["amount"].sum()


# Highest spending category
def highest_spending():

    category_totals = category_analysis()

    if category_totals.empty:
        return "No expenses recorded"

    return category_totals.idxmax()