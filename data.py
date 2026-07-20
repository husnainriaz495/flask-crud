from datetime import datetime
from db import get_connection, row_to_dict

def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    users = [row_to_dict(cursor, row) for row in rows]
    conn.close()
    return users


def find_user(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None
    return row_to_dict(cursor, row)


def create_user(username, hashed_password):
    conn = get_connection()
    cursor = conn.cursor()

    created_at = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
        (username, hashed_password, created_at)
    )
    conn.commit()

    new_id = cursor.execute("SELECT @@IDENTITY AS id").fetchone()[0]
    conn.close()

    return {
        "id": int(new_id),
        "username": username,
        "password_hash": hashed_password,
        "created_at": created_at,
    }


def get_all_items():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    rows = cursor.fetchall()
    items = [row_to_dict(cursor, row) for row in rows]
    conn.close()
    return items



def get_items_owned_by(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    items = [row_to_dict(cursor, row) for row in rows]
    conn.close()
    return items



def find_item(item_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM items WHERE id = ? AND user_id = ?",
        (item_id, user_id)
    )
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None
    return row_to_dict(cursor, row)



def create_item(user_id, name, age):
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO items (user_id, name, age, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, name, age, now, now)
    )
    conn.commit()

    new_id = cursor.execute("SELECT @@IDENTITY AS id").fetchone()[0]
    conn.close()

    return {
        "id": int(new_id),
        "user_id": user_id,
        "name": name,
        "age": age,
        "created_at": now,
        "updated_at": now,
    }



def update_item(item_id, user_id, name, age):
    conn = get_connection()
    cursor = conn.cursor()

    updated_at = datetime.utcnow().isoformat()
    cursor.execute(
        "UPDATE items SET name = ?, age = ?, updated_at = ? WHERE id = ? AND user_id = ?",
        (name, age, updated_at, item_id, user_id)
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return None

    updated_item = find_item(item_id, user_id)
    conn.close()
    return updated_item



def patch_item(item_id, user_id, fields):
    conn = get_connection()
    cursor = conn.cursor()

    updates = []
    values = []

    if "name" in fields:
        updates.append("name = ?")
        values.append(fields["name"])

    if "age" in fields:
        updates.append("age = ?")
        values.append(fields["age"])

    updates.append("updated_at = ?")
    values.append(datetime.utcnow().isoformat())

    values.append(item_id)
    values.append(user_id)

    sql = f"UPDATE items SET {', '.join(updates)} WHERE id = ? AND user_id = ?"
    cursor.execute(sql, tuple(values))
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return None

    updated_item = find_item(item_id, user_id)
    conn.close()
    return updated_item



def delete_item(item_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id = ? AND user_id = ?", (item_id, user_id))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def get_items_older_than(cutoff_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE created_at < ?", (cutoff_date,))
    rows = cursor.fetchall()
    items = [row_to_dict(cursor, row) for row in rows]
    conn.close()
    return items


def delete_items_older_than(cutoff_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE created_at < ?", (cutoff_date,))
    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()
    return deleted_count

def get_revoked_tokens():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM revoked_tokens")
    rows = cursor.fetchall()
    tokens = [row_to_dict(cursor, row) for row in rows]
    conn.close()
    return tokens


def revoke_token(token_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO revoked_tokens (jti, revoked_at) VALUES (?, ?)",
        (token_id, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def token_is_revoked(token_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT jti FROM revoked_tokens WHERE jti = ?", (token_id,))
    row = cursor.fetchone()
    conn.close()
    return row is not None