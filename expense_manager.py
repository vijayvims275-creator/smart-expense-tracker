from database import connect_db, create_table


# Add a new transaction
def add_transaction(date, kind, category, amount, description):

    if kind not in ["Income", "Expense"]:
        raise ValueError("Invalid transaction type")

    if not category.strip():
        raise ValueError("Category cannot be empty")

    if amount <= 0:
        raise ValueError("Amount must be positive")

    create_table()
    connection = connect_db()

    connection.execute("""
        INSERT INTO transactions
        (date, type, category, amount, description)
        VALUES (?, ?, ?, ?, ?)
    """, (date, kind, category, amount, description))

    connection.commit()
    connection.close()

    print("Transaction added successfully!")


# View all transactions
def view_transactions():

    connection = connect_db()

    cursor = connection.execute(
        "SELECT * FROM transactions"
    )

    records = cursor.fetchall()
    connection.close()

    return records


# Update a transaction
def update_transaction(transaction_id, amount):

    if amount <= 0:
        raise ValueError("Amount must be positive")

    connection = connect_db()

    connection.execute("""
        UPDATE transactions
        SET amount = ?
        WHERE id = ?
    """, (amount, transaction_id))

    connection.commit()
    connection.close()

    print("Transaction updated!")


# Delete a transaction
def delete_transaction(transaction_id):

    connection = connect_db()

    connection.execute("""
        DELETE FROM transactions
        WHERE id = ?
    """, (transaction_id,))

    connection.commit()
    connection.close()
    print("transaction deleted!")