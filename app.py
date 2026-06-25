import sqlite3
import os
from urllib.parse import quote
from flask import jsonify
from flask_cors import CORS

from flask import Flask, render_template, request, redirect, session, send_file

import pandas as pd

from werkzeug.utils import secure_filename

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)


CORS(app)

app.secret_key = 'AZEON_2026'

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def login():
    return render_template('login.html')


from urllib.parse import quote

@app.route('/notificar_supervisores')
def notificar_supervisores():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT nome, telefone
    FROM supervisores
    """)

    supervisores = cursor.fetchall()

    mensagem = """
🚨 ALERTA AZEON INSPECT

Foram encontradas NÃO CONFORMIDADES durante um checklist.

Verifique imediatamente o sistema.

AZEON Inspect
"""

    links = []

    for supervisor in supervisores:

        nome = supervisor[0]
        telefone = supervisor[1]

        cursor.execute("""
        INSERT INTO alertas
        (supervisor, telefone, mensagem, data_envio)
        VALUES (?, ?, ?, datetime('now'))
        """, (
            nome,
            telefone,
            mensagem
        ))

        links.append(
            f"https://wa.me/55{telefone}?text={quote(mensagem)}"
        )

    conn.commit()
    conn.close()

    return render_template(
        'notificar.html',
        links=links
    )
@app.route('/alertas')
def alertas():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM alertas
    ORDER BY id DESC
    """)

    dados = cursor.fetchall()

    conn.close()

    return render_template(
        'alertas.html',
        alertas=dados
    )

@app.route('/api/maquinas')
def api_maquinas():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, codigo, nome, setor
    FROM maquinas
    """)

    dados = cursor.fetchall()

    maquinas = []

    for maquina in dados:
        maquinas.append({
            "id": maquina[0],
            "codigo": maquina[1],
            "nome": maquina[2],
            "setor": maquina[3]
        })

    conn.close()

    return jsonify(maquinas)

@app.route('/autenticar', methods=['POST'])
def autenticar():

    matricula = request.form['matricula']
    senha = request.form['senha']

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM operadores
        WHERE matricula = ?
        AND senha = ?
    """, (matricula, senha))

    usuario = cursor.fetchone()

    conn.close()

    if usuario:
        session['usuario'] = usuario[1]
        return redirect('/dashboard')

    return """
    <h2>Usuário ou senha inválidos</h2>
    <a href="/">Voltar ao Login</a>
    """
@app.route('/dashboard')
def dashboard():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # TOTAL DE MÁQUINAS
    cursor.execute("SELECT COUNT(*) FROM maquinas")
    total_maquinas = cursor.fetchone()[0]

    # CHECKLISTS DE HOJE
    cursor.execute("""
    SELECT COUNT(*)
    FROM checklist
    WHERE date(data) = date('now')
    """)
    total_checklists = cursor.fetchone()[0]

    # OPERACIONAIS DE HOJE
    cursor.execute("""
    SELECT COUNT(*)
    FROM checklist
    WHERE status='🟢 Operacional'
    AND date(data)=date('now')
    """)
    operacionais = cursor.fetchone()[0]

    # ATENÇÃO DE HOJE
    cursor.execute("""
    SELECT COUNT(*)
    FROM checklist
    WHERE status='🟡 Atenção'
    AND date(data)=date('now')
    """)
    atencao = cursor.fetchone()[0]

    # CRÍTICOS DE HOJE
    cursor.execute("""
    SELECT COUNT(*)
    FROM checklist
    WHERE status='🔴 Crítico'
    AND date(data)=date('now')
    """)
    criticos = cursor.fetchone()[0]

    # ALERTAS REAIS (checklists críticos)
    cursor.execute("""
    SELECT maquina, operador, data
    FROM checklist
    WHERE status='🔴 Crítico'
    ORDER BY id DESC
    LIMIT 5
    """)
    ultimos_alertas = cursor.fetchall()

    # MÁQUINAS INSPECIONADAS HOJE
    cursor.execute("""
    SELECT COUNT(DISTINCT maquina)
    FROM checklist
    WHERE date(data)=date('now')
    """)
    maquinas_inspecionadas = cursor.fetchone()[0]

    # TOTAL DE SUPERVISORES
    cursor.execute("SELECT COUNT(*) FROM supervisores")
    total_supervisores = cursor.fetchone()[0]

    # ÚLTIMOS CHECKLISTS DE HOJE
    cursor.execute("""
    SELECT maquina, status, data
    FROM checklist
    WHERE date(data)=date('now')
    ORDER BY id DESC
    LIMIT 5
    """)
    ultimos_checklists = cursor.fetchall()

    # ÚLTIMOS SUPERVISORES CADASTRADOS
    cursor.execute("""
    SELECT nome, telefone
    FROM supervisores
    ORDER BY id DESC
    LIMIT 5
    """)
    ultimos_supervisores = cursor.fetchall()

    conn.close()

    return render_template(
        'dashboard.html',
        total_maquinas=total_maquinas,
        total_checklists=total_checklists,
        operacionais=operacionais,
        atencao=atencao,
        criticos=criticos,
        maquinas_inspecionadas=maquinas_inspecionadas,
        total_supervisores=total_supervisores,
        ultimos_alertas=ultimos_alertas,
        ultimos_checklists=ultimos_checklists,
        ultimos_supervisores=ultimos_supervisores
    )

@app.route('/maquinas', methods=['GET', 'POST'])
def maquinas():

    if 'usuario' not in session:
        return redirect('/')

    # resto do código...
    if request.method == 'POST':

        codigo = request.form['codigo']
        nome = request.form['nome']
        setor = request.form['setor']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO maquinas
        (codigo, nome, setor)
        VALUES (?, ?, ?)
        """, (codigo, nome, setor))

        conn.commit()
        conn.close()

        return redirect('/maquinas')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM maquinas")

    maquinas = cursor.fetchall()

    conn.close()

    return render_template(
        'maquinas.html',
        maquinas=maquinas
    )
@app.route('/operadores', methods=['GET', 'POST'])
def operadores():

    if 'usuario' not in session:
        return redirect('/')

    # resto do código...
    if request.method == 'POST':

        nome = request.form['nome']
        matricula = request.form['matricula']
        senha = request.form['senha']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO operadores
        (nome, matricula, senha)
        VALUES (?, ?, ?)
        """, (nome, matricula, senha))

        conn.commit()
        conn.close()

        return redirect('/operadores')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM operadores")

    operadores = cursor.fetchall()

    conn.close()

    return render_template(
        'operadores.html',
        operadores=operadores
    )
@app.route('/checklist', methods=['GET', 'POST'])
def checklist():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        maquina = request.form['maquina']
        operador = request.form['operador']
        oleo = request.form['oleo']
        freios = request.form['freios']
        pneus = request.form['pneus']
        observacoes = request.form['observacoes']

        foto = request.files.get('foto')
        nome_foto = ''

        if foto and foto.filename != '':
            nome_foto = secure_filename(foto.filename)

            foto.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    nome_foto
                )
            )

        status = "🟢 Operacional"

        if (
            oleo == "Crítico" or
            freios == "Crítico" or
            pneus == "Crítico"
        ):
            status = "🔴 Crítico"

        elif (
            oleo == "Atenção" or
            freios == "Atenção" or
            pneus == "Atenção"
        ):
            status = "🟡 Atenção"

            

        cursor.execute("""
        INSERT INTO checklist
        (
            maquina,
            operador,
            data,
            oleo,
            freios,
            pneus,
            observacoes,
            status,
            foto
        )
        VALUES (?, ?, datetime('now'), ?, ?, ?, ?, ?, ?)
        """,
        (
            maquina,
            operador,
            oleo,
            freios,
            pneus,
            observacoes,
            status,
            nome_foto
        ))

        conn.commit()
        conn.close()

        return render_template(
            'checklist_sucesso.html',
            maquina=maquina,
            operador=operador,
            status=status
        )

    cursor.execute("SELECT nome FROM maquinas")
    maquinas = cursor.fetchall()

    cursor.execute("SELECT nome FROM operadores")
    operadores = cursor.fetchall()

    conn.close()

    return render_template(
        'checklist.html',
        maquinas=maquinas,
        operadores=operadores
    )
@app.route('/relatorios')
def relatorios():

    if 'usuario' not in session:
        return redirect('/')

    return render_template('relatorios.html')

@app.route('/historico')
def historico():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')

    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM checklist
    ORDER BY id DESC
    """)

    checklists = cursor.fetchall()

    conn.close()

    return render_template(
        'historico.html',
        checklists=checklists
    )
@app.route('/exportar_pdf')
def exportar_pdf():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM checklist
    ORDER BY id DESC
    """)

    dados = cursor.fetchall()

    conn.close()

    pdf = SimpleDocTemplate(
        "exports/pdf/checklists.pdf"
    )

    estilos = getSampleStyleSheet()

    elementos = []

    titulo = Paragraph(
        "AZEON - Relatório de Checklists",
        estilos['Title']
    )

    elementos.append(titulo)

    elementos.append(Spacer(1, 12))

    for item in dados:

        texto = f"""
        ID: {item[0]}<br/>
        Máquina: {item[1]}<br/>
        Operador: {item[2]}<br/>
        Data: {item[3]}<br/>
        Óleo: {item[4]}<br/>
        Freios: {item[5]}<br/>
        Pneus: {item[6]}<br/>
        """
        

        elementos.append(
            Paragraph(
                texto,
                estilos['BodyText']
            )
        )

        elementos.append(
            Spacer(1, 12)
        )

    pdf.build(elementos)

    return send_file(
        "exports/pdf/checklists.pdf",
        as_attachment=True
    )
@app.route('/exportar_excel')
def exportar_excel():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')

    query = """
    SELECT *
    FROM checklist
    """

    df = pd.read_sql_query(query, conn)

    arquivo = 'checklists.xlsx'

    df.to_excel(
        arquivo,
        index=False
    )

    conn.close()

    return send_file(
        arquivo,
        as_attachment=True
    )
@app.route('/supervisores', methods=['GET', 'POST'])
def supervisores():

    if 'usuario' not in session:
        return redirect('/')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        nome = request.form['nome']
        telefone = request.form['telefone']
        cargo = request.form['cargo']

        cursor.execute("""
        INSERT INTO supervisores
        (nome, telefone, cargo)
        VALUES (?, ?, ?)
        """, (nome, telefone, cargo))

        conn.commit()

    cursor.execute("""
    SELECT *
    FROM supervisores
    ORDER BY nome
    """)

    dados = cursor.fetchall()

    conn.close()

    return render_template(
        'supervisores.html',
        supervisores=dados
    )
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
