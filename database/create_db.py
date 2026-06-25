import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Máquinas
cursor.execute("""
CREATE TABLE IF NOT EXISTS maquinas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT,
    nome TEXT,
    setor TEXT,
    fabricante TEXT,
    serie TEXT,
    status TEXT
)
""")

# Operadores
cursor.execute("""
CREATE TABLE IF NOT EXISTS operadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    matricula TEXT,
    senha TEXT
)
""")

# Checklist
cursor.execute("""
CREATE TABLE IF NOT EXISTS checklist (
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

# Supervisores
cursor.execute("""
CREATE TABLE IF NOT EXISTS supervisores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    telefone TEXT NOT NULL,
    cargo TEXT
)
""")

# Histórico de alertas
cursor.execute("""
CREATE TABLE IF NOT EXISTS alertas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supervisor TEXT,
    telefone TEXT,
    mensagem TEXT,
    data_envio TEXT
)
""")

conn.commit()
conn.close()

print("Banco criado com sucesso!")