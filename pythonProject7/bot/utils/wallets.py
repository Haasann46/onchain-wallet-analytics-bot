from database.db import cursor

def get_user_wallet(user_id: int):
    cursor.execute(
        "SELECT address FROM wallets WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,)
    )
    row = cursor.fetchone()
    return row[0] if row else None
