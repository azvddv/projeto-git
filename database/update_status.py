import sqlite3

conn = sqlite3.connect('database.db')

cursor = conn.cursor()

try:

    cursor.execute("""
    ALTER TABLE checklist
    ADD COLUMN status TEXT
    """)

    print("Coluna criada!")

except:

    print("Coluna já existe!")

conn.commit()
conn.close()