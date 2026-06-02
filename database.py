import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    items TEXT,
    total REAL,
    date TEXT
)
""")

# Adiciona colunas que podem estar faltando no banco antigo
for col, tipo in [("items", "TEXT"), ("date", "TEXT")]:
    try:
        cursor.execute(f"ALTER TABLE orders ADD COLUMN {col} {tipo}")
        print(f"Coluna '{col}' adicionada.")
    except sqlite3.OperationalError:
        pass  # coluna já existe, tudo certo

conn.commit()
conn.close()
print("Banco atualizado com sucesso!")
