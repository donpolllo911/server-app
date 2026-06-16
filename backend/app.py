import os, uuid, psycopg2
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'zip'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/api/files', methods=['GET'])
def get_files():
    conn = get_db_connection()
    cur = conn.cursor()
    # Seleccionamos todas las columnas requeridas
    cur.execute('SELECT id, filename, original_filename, file_size, file_type, upload_date, description FROM files ORDER BY upload_date DESC;')
    files = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(files)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400
    file = request.files['file']
    description = request.form.get('description', '')
    if file and allowed_file(file.filename):
        original_name = secure_filename(file.filename)
        unique_name = f"{uuid.uuid4()}_{original_name}" # Generación de UUID
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
        file.save(file_path)
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO files (filename, original_filename, file_size, file_type, description) VALUES (%s, %s, %s, %s, %s)',
                    (unique_name, original_name, os.path.getsize(file_path), file.content_type, description))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": "Success"}), 201
    return jsonify({"error": "Invalid file type"}), 400

@app.route('/api/download/<int:file_id>', methods=['GET'])
def download_file(file_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT filename, original_filename FROM files WHERE id = %s', (file_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return send_from_directory(app.config['UPLOAD_FOLDER'], row[0], as_attachment=True, download_name=row[1])
    return jsonify({"error": "Not found"}), 404

@app.route('/api/files/<int:file_id>', methods=['DELETE'])
def delete_file(file_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT filename FROM files WHERE id = %s', (file_id,))
    row = cur.fetchone()
    if row:
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], row[0]))
        cur.execute('DELETE FROM files WHERE id = %s', (file_id,))
        conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Deleted"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)