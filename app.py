from flask import Flask, request, jsonify, render_template
import sqlite3
import os

app = Flask(__name__)

# Configurar rutas para buscar archivos en la misma carpeta
app.template_folder = os.path.dirname(os.path.abspath(__file__))
app.static_folder = os.path.dirname(os.path.abspath(__file__))

# Inicializar base de datos
def crear_bd():
    with sqlite3.connect('contactos.db') as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS mensajes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                email TEXT NOT NULL,
                telefono TEXT,
                servicio TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

crear_bd()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/contacto', methods=['POST'])
def guardar_contacto():
    try:
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        telefono = request.form.get('telefono')
        servicio = request.form.get('servicio')
        mensaje = request.form.get('mensaje')
        
        if not all([nombre, email, servicio, mensaje]):
            return jsonify({'error': 'Faltan campos requeridos'}), 400
        
        with sqlite3.connect('contactos.db') as conn:
            conn.execute(
                'INSERT INTO mensajes (nombre, email, telefono, servicio, mensaje) VALUES (?, ?, ?, ?, ?)',
                (nombre, email, telefono, servicio, mensaje)
            )
        
        return jsonify({'message': 'Mensaje enviado correctamente'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin')
def admin():
    with sqlite3.connect('contactos.db') as conn:
        cursor = conn.execute('SELECT * FROM mensajes ORDER BY fecha DESC')
        datos = cursor.fetchall()
    
    # Generar HTML manualmente sin render_template_string
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Admin - Mensajes</title>
        <style>
            body { font-family: Arial; padding: 20px; background: #f0f0f0; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; }
            table { width: 100%; border-collapse: collapse; }
            th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
            th { background: #2563eb; color: white; }
            .volver { display: inline-block; margin-top: 20px; padding: 10px 20px; background: #2563eb; color: white; text-decoration: none; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Panel de Administración</h1>
            <h2>Mensajes Recibidos</h2>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nombre</th>
                        <th>Email</th>
                        <th>Teléfono</th>
                        <th>Servicio</th>
                        <th>Mensaje</th>
                        <th>Fecha</th>
                    </tr>
                </thead>
                <tbody>
    '''
    
    for m in datos:
        html += f'''
                    <tr>
                        <td>{m[0]}</td>
                        <td>{m[1]}</td>
                        <td>{m[2]}</td>
                        <td>{m[3]}</td>
                        <td>{m[4]}</td>
                        <td>{m[5]}</td>
                        <td>{m[6]}</td>
                    </tr>
        '''
    
    html += '''
                </tbody>
            </table>
            <a href="/" class="volver">← Volver al sitio</a>
        </div>
    </body>
    </html>
    '''
    
    return html

if __name__ == '__main__':
    print('\n' + '='*50)
    print('✅ SERVIDOR CORRIENDO CORRECTAMENTE')
    print('🌐 http://127.0.0.1:5000')
    print('🔧 Admin: http://127.0.0.1:5000/admin')
    print('='*50 + '\n')
    app.run(debug=True, port=5000)