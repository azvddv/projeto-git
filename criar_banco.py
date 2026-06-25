import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Tabela máquinas
cursor.execute("""
CREATE TABLE maquinas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT,
    nome TEXT,
    setor TEXT
)
""")

# Tabela operadores
cursor.execute("""
CREATE TABLE operadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    matricula TEXT,
    senha TEXT
)
""")

# Tabela checklist
cursor.execute("""
CREATE TABLE checklist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    maquina TEXT,
    operador TEXT,
    data TEXT,
    oleo TEXT,
    freios TEXT,
    pneus TEXT,
    observacoes TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()

print("Banco criado com sucesso!")