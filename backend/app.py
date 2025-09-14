import sqlite3
from flask import Flask, request, jsonify, g
from datetime import datetime
import os
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'reportes.db')

app = Flask(__name__)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    db = sqlite3.connect(DB_PATH)
    c = db.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS reportes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            rol TEXT NOT NULL,
            contenido TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    ''')
    db.commit()
    db.close()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/init_db', methods=['POST'])
def route_init_db():
    init_db()
    return jsonify({"status": "ok", "msg": "DB inicializada"}), 200

@app.route('/reports', methods=['POST'])
def create_report():
    data = request.get_json() or {}
    usuario = data.get('usuario')
    rol = data.get('rol')
    contenido = data.get('contenido')
    if not (usuario and rol and contenido):
        return jsonify({"error": "falta 'usuario', 'rol' o 'contenido'"}), 400
    fecha = datetime.now().isoformat()
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO reportes (usuario, rol, contenido, fecha) VALUES (?, ?, ?, ?)',
                (usuario, rol, contenido, fecha))
    db.commit()
    return jsonify({"status": "ok", "id": cur.lastrowid}), 201

@app.route('/reports', methods=['GET'])
def list_reports():
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM reportes ORDER BY id DESC')
    rows = cur.fetchall()
    result = [dict(r) for r in rows]
    return jsonify(result), 200

@app.route('/reports/<int:report_id>', methods=['GET'])
def get_report(report_id):
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM reportes WHERE id = ?', (report_id,))
    row = cur.fetchone()
    if not row:
        return jsonify({"error": "no encontrado"}), 404
    return jsonify(dict(row)), 200

if __name__ == '__main__':
    import sys
    if '--init-db' in sys.argv:
        init_db()
        print('Base de datos inicializada en', DB_PATH)
        sys.exit(0)
    app.run(host='0.0.0.0', port=5000, debug=True)
