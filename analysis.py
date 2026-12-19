

from database import get_expenses


# Calculate total expenses
def calculate_total():
    expenses = get_expenses()

    total = 0

    for expense in expenses:
        total += expense[1]

    return total


# Calculate expenses for a particular month
def calculate_monthly_total(month):
    expenses = get_expenses()

    total = 0

    for expense in expenses:
        if expense[3].startswith(month):
            total += expense[1]

    return total


# Calculate expenses by category
def category_summary():
    expenses = get_expenses()

    summary = {}

    for expense in expenses:
        category = expense[2]
        amount = expense[1]

        if category in summary:
            summary[category] += amount
        else:
            summary[category] = amount

    return summary


# Test the analysis functions
if __name__ == "__main__":

    print("Analysis file is running!")

    print("Total Expenses:", calculate_total())

    print("December Expenses:",
          calculate_monthly_total("2026-12"))

    print("Category Summary:", category_summary())
