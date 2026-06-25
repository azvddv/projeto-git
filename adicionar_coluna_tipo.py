import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

try:
    cursor.execute("""
    ALTER TABLE checklist
    ADD COLUMN tipo TEXT
    """)

    conn.commit()
    print("✅ Coluna 'tipo' criada com sucesso!")

except Exception as e:
    print("❌ Erro:", e)

conn.close()