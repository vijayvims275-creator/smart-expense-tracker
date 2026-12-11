import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from database import create_table
from expense_manager import (
    add_transaction,
    view_transactions,
    update_transaction,
    delete_transaction
)

# Page settings
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database
create_table()

# Bulk sample dataset
from datetime import date, timedelta

if st.button("📥 Insert 60 Sample Transactions"):

    existing_records = view_transactions()

    already_loaded = any(
        str(record[5]).startswith("Sample data:")
        for record in existing_records
    )

    if already_loaded:
        st.warning("Sample dataset has already been inserted.")
    else:
        categories = [
            "Food", "Travel", "Shopping", "Bills",
            "Education", "Health", "Entertainment", "Groceries"
        ]

        descriptions = [
            "Monthly groceries",
            "Restaurant expenses",
            "Bus and fuel expenses",
            "Online shopping",
            "Electricity bill",
            "College expenses",
            "Medical expenses",
            "Movie and entertainment"
        ]

        count = 0

        for month in range(6):
            for item in range(10):

                transaction_date = (
                    date(2026, 1, 1)
                    + timedelta(days=month * 30 + item * 2)
                )

                if item < 2:
                    kind = "Income"
                    category = "Salary" if item == 0 else "Freelance"
                    amount = 25000 + month * 1000 + item * 5000
                    description = "Sample data: Monthly income"
                else:
                    kind = "Expense"
                    index = (item - 2) % len(categories)
                    category = categories[index]
                    amount = 200 + (month * 100) + (item * 75)
                    description = (
                        "Sample data: " + descriptions[index]
                    )

                add_transaction(
                    transaction_date.isoformat(),
                    kind,
                    category,
                    amount,
                    description
                )

                count += 1

        st.success(f"Successfully inserted {count} transactions!")
        st.rerun()

# Load all transactions
records = view_transactions()
# Export sample transactions to CSV

import os

if st.button("📥 Export Transactions to CSV"):

    os.makedirs("data", exist_ok=True)

    export_df = pd.DataFrame(
        records,
        columns=[
            "ID", "Date", "Type",
            "Category", "Amount", "Description"
        ]
    )

    export_df.to_csv(
        "data/sample_transactions.csv",
        index=False
    )

    st.success("CSV file exported successfully!")

# Convert records into DataFrame
if records:
    df = pd.DataFrame(
        records,
        columns=[
            "ID", "Date", "Type",
            "Category", "Amount", "Description"
        ]
    )

    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    df["Amount"] = pd.to_numeric(df["Amount"])

    # Date and category filters
    st.subheader("🔍 Filter Transactions")

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start Date",
            value=df["Date"].min(),
            key="start_date"
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            value=df["Date"].max(),
            key="end_date"
        )

    categories = sorted(
        df["Category"].astype(str).unique().tolist()
    )

    selected_categories = st.multiselect(
        "Select Categories",
        categories,
        default=categories
    )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        filtered_df = df.iloc[0:0].copy()
    else:
        filtered_df = df[
            (df["Date"] >= start_date) &
            (df["Date"] <= end_date) &
            (df["Category"].isin(selected_categories))
        ].copy()

else:
    df = pd.DataFrame(
        columns=[
            "ID", "Date", "Type",
            "Category", "Amount", "Description"
        ]
    )
    filtered_df = df.copy()

st.divider()

# Financial summary
st.subheader("💰 Financial Summary")

income = filtered_df.loc[
    filtered_df["Type"] == "Income", "Amount"
].sum()

expenses = filtered_df.loc[
    filtered_df["Type"] == "Expense", "Amount"
].sum()

savings = income - expenses

col1, col2, col3 = st.columns(3)

col1.metric("Total Income", f"₹{income:,.2f}")
col2.metric("Total Expenses", f"₹{expenses:,.2f}")
col3.metric("Remaining Balance", f"₹{savings:,.2f}")

st.divider()

# Add transaction
st.subheader("➕ Add Transaction")

with st.form("transaction_form"):
    date = st.date_input("Transaction Date")

    kind = st.selectbox(
        "Transaction Type",
        ["Income", "Expense"]
    )

    category = st.text_input("Category")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.01,
        step=10.0
    )

    description = st.text_input("Description")

    submitted = st.form_submit_button("Save Transaction")

    if submitted:
        if not category.strip():
            st.error("Please enter a category.")
        else:
            try:
                add_transaction(
                    date.isoformat(),
                    kind,
                    category.strip(),
                    amount,
                    description.strip()
                )
                st.success("Transaction saved!")
                st.rerun()
            except Exception as e:
                st.error(str(e))

st.divider()

# Filtered transaction history
st.subheader("📋 Transaction History")

if not filtered_df.empty:
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No transactions found for the selected filters.")

# Edit and delete transactions
if records:
    st.subheader("✏️ Edit or Delete Transaction")

    ids = [record[0] for record in records]

    selected_id = st.selectbox(
        "Select Transaction ID",
        ids
    )

    selected_record = next(
        record for record in records
        if record[0] == selected_id
    )

    new_amount = st.number_input(
        "Updated Amount",
        min_value=0.01,
        value=float(selected_record[4]),
        key="edit_amount"
    )

    if st.button("Update Amount"):
        update_transaction(selected_id, new_amount)
        st.success("Transaction updated!")
        st.rerun()

    if st.button("Delete Transaction"):
        delete_transaction(selected_id)
        st.success("Transaction deleted!")
        st.rerun()

st.divider()

# Financial analysis
st.subheader("📊 Financial Analysis")

expense_data = filtered_df[
    filtered_df["Type"] == "Expense"
]

# Category-wise chart
if not expense_data.empty:

    category_data = expense_data.groupby(
        "Category"
    )["Amount"].sum()

    st.subheader("Category-wise Expenses")

    fig, ax = plt.subplots()

    category_data.plot(
        kind="pie",
        autopct="%1.1f%%",
        ax=ax
    )

    ax.set_ylabel("")
    ax.set_title("Category-wise Expenses")

    st.pyplot(fig)
    plt.close(fig)

    # Monthly expense trends
    monthly_data = expense_data.copy()

    monthly_data["Month"] = pd.to_datetime(
        monthly_data["Date"]
    ).dt.to_period("M").astype(str)

    monthly_trend = monthly_data.groupby(
        "Month"
    )["Amount"].sum()

    st.subheader("Monthly Expense Trends")

    st.line_chart(monthly_trend)

else:
    st.info("No expense data available for analysis.")

st.success("Smart Expense Tracker is ready!")
# MONTHLY BUDGET MANAGEMENT

st.divider()
st.subheader("💰 Monthly Budget Management")

# Budget month
budget_month = st.selectbox(
    "Select Budget Month",
    pd.period_range("2026-01", "2026-06", freq="M").astype(str).tolist()
)

# Budget category
budget_categories = [
    "Food", "Travel", "Shopping", "Bills",
    "Education", "Health", "Entertainment", "Groceries"
]

budget_category = st.selectbox(
    "Select Budget Category",
    budget_categories
)

# Set budget
monthly_budget = st.number_input(
    "Set Monthly Budget (₹)",
    min_value=100.0,
    value=2000.0,
    step=500.0
)

# Calculate actual expenses
if not df.empty:

    budget_df = df[
        (df["Type"] == "Expense") &
        (df["Category"] == budget_category)
    ].copy()

    budget_df["Month"] = pd.to_datetime(
        budget_df["Date"]
    ).dt.to_period("M").astype(str)

    actual_expense = budget_df.loc[
        budget_df["Month"] == budget_month,
        "Amount"
    ].sum()

else:
    actual_expense = 0

remaining_budget = monthly_budget - actual_expense

percentage = (actual_expense / monthly_budget) * 100

st.metric(
    "Actual Spending",
    f"₹{actual_expense:,.2f}"
)

st.metric(
    "Remaining Budget",
    f"₹{remaining_budget:,.2f}"
)

st.progress(min(percentage / 100, 1.0))

st.write(f"Budget Used: {percentage:.1f}%")

if percentage >= 100:
    st.error("🚨 Budget exceeded! Reduce your spending.")

elif percentage >= 80:
    st.warning("⚠️ Warning! You have used 80% of your budget.")

else:
    st.success("✅ Your spending is within the budget.")