import matplotlib.pyplot as plt
from analytics import (
    financial_summary,
    category_analysis,
    monthly_analysis
)


# Chart 1: Category-wise expenses
def category_chart():

    data = category_analysis()

    if data.empty:
        print("No expense data available")
        return

    data.plot(kind="pie", autopct="%1.1f%%")

    plt.title("Category-wise Expenses")
    plt.ylabel("")
    plt.show()


# Chart 2: Monthly spending
def monthly_chart():

    data = monthly_analysis()

    if data.empty:
        print("No expense data available")
        return

    data.plot(kind="line", marker="o")

    plt.title("Monthly Expense Trends")
    plt.xlabel("Month")
    plt.ylabel("Amount (Rs.)")
    plt.grid(True)
    plt.show()


# Chart 3: Income vs Expenses
def income_expense_chart():

    summary = financial_summary()

    values = [
        summary["total_income"],
        summary["total_expenses"]
    ]

    labels = ["Income", "Expenses"]

    plt.bar(labels, values)

    plt.title("Income vs Expenses")
    plt.ylabel("Amount (Rs.)")
    plt.show()


if __name__ == "__main__":
    category_chart()
    monthly_chart()
    income_expense_chart()