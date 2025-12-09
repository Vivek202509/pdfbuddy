from flask import Flask, render_template, request, send_file, jsonify, session
import os
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime, timedelta
from pdf_tools import PDFProcessor
from database import Database
import secrets

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['PROCESSED_FOLDER'] = os.path.join(os.path.dirname(__file__), 'processed')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'jpg', 'jpeg', 'png', 'docx', 'xlsx', 'pptx'}
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))

# Create necessary folders
for folder in [app.config['UPLOAD_FOLDER'], app.config['PROCESSED_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

processor = PDFProcessor()
db = Database()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def cleanup_old_files():
    """Remove files older than 1 hour"""
    cutoff = datetime.now() - timedelta(hours=1)
    for folder in [app.config['UPLOAD_FOLDER'], app.config['PROCESSED_FOLDER']]:
        for filename in os.listdir(folder):
            filepath = os.path.join(folder, filename)
            if os.path.isfile(filepath):
                if datetime.fromtimestamp(os.path.getmtime(filepath)) < cutoff:
                    os.remove(filepath)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tool/<tool_name>')
def tool_page(tool_name):
    return render_template('tool.html', tool_name=tool_name)

@app.route('/upload', methods=['POST'])
def upload_files():
    cleanup_old_files()
    
    if 'files[]' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files[]')
    uploaded_files = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            uploaded_files.append({
                'original_name': filename,
                'saved_name': unique_filename,
                'size': os.path.getsize(filepath)
            })
    
    return jsonify({'files': uploaded_files})

@app.route('/process/<tool>', methods=['POST'])
def process_file(tool):
    data = request.json
    files = data.get('files', [])
    options = data.get('options', {})
    
    if not files:
        return jsonify({'error': 'No files to process'}), 400
    
    try:
        input_paths = [os.path.join(app.config['UPLOAD_FOLDER'], f['saved_name']) for f in files]
        output_filename = f"{uuid.uuid4()}_processed.pdf"
        output_path = os.path.join(app.config['PROCESSED_FOLDER'], output_filename)
        
        if tool == 'merge':
            processor.merge_pdfs(input_paths, output_path)
        elif tool == 'split':
            ranges = options.get('ranges', '1-')
            output_paths = processor.split_pdf(input_paths[0], app.config['PROCESSED_FOLDER'], ranges)
            return jsonify({'files': [os.path.basename(p) for p in output_paths]})
        elif tool == 'compress':
            quality = options.get('quality', 'medium')
            processor.compress_pdf(input_paths[0], output_path, quality)
        elif tool == 'rotate':
            angle = options.get('angle', 90)
            pages = options.get('pages', 'all')
            processor.rotate_pdf(input_paths[0], output_path, angle, pages)
        elif tool == 'watermark':
            text = options.get('text', 'CONFIDENTIAL')
            processor.watermark_pdf(input_paths[0], output_path, text)
        elif tool == 'protect':
            password = options.get('password', '')
            processor.protect_pdf(input_paths[0], output_path, password)
        elif tool == 'unlock':
            password = options.get('password', '')
            processor.unlock_pdf(input_paths[0], output_path, password)
        elif tool == 'jpg_to_pdf':
            processor.images_to_pdf(input_paths, output_path)
        elif tool == 'pdf_to_jpg':
            output_paths = processor.pdf_to_images(input_paths[0], app.config['PROCESSED_FOLDER'])
            return jsonify({'files': [os.path.basename(p) for p in output_paths]})
        elif tool == 'pdf_to_word':
            output_filename = f"{uuid.uuid4()}_converted.docx"
            output_path = os.path.join(app.config['PROCESSED_FOLDER'], output_filename)
            processor.pdf_to_word(input_paths[0], output_path)
        elif tool == 'word_to_pdf':
            processor.word_to_pdf(input_paths[0], output_path)
        elif tool == 'excel_to_pdf':
            processor.excel_to_pdf(input_paths[0], output_path)
        else:
            return jsonify({'error': 'Unknown tool'}), 400
        
        # Log conversion to database
        try:
            user_id = session.get('user_id')
            original_name = files[0]['original_name']
            file_size = files[0]['size']
            db.add_conversion(user_id, tool, original_name, output_filename, file_size)
        except:
            pass  # Don't fail if logging fails
        
        return jsonify({'file': output_filename})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    filepath = os.path.join(app.config['PROCESSED_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True, download_name=filename)
    return jsonify({'error': 'File not found'}), 404

@app.route('/stats')
def stats():
    """Get conversion statistics"""
    stats_data = db.get_stats()
    return jsonify(stats_data)

@app.route('/history')
def history():
    """Get user's conversion history"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not logged in'}), 401
    
    history_data = db.get_user_history(user_id)
    return jsonify({'history': history_data})

@app.route('/register', methods=['POST'])
def register():
    """Register new user"""
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    # Simple password hashing (use bcrypt in production)
    import hashlib
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    user_id = db.create_user(email, hashed_password)
    
    if user_id:
        session['user_id'] = user_id
        session['email'] = email
        return jsonify({'success': True, 'user_id': user_id})
    else:
        return jsonify({'error': 'Email already exists'}), 400

@app.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    import hashlib
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    user = db.get_user_by_email(email)
    
    if user and user['password'] == hashed_password:
        session['user_id'] = user['id']
        session['email'] = user['email']
        return jsonify({'success': True, 'user_id': user['id']})
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/logout', methods=['POST'])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({'success': True})

@app.route('/pricing')
def pricing():
    """Pricing page"""
    return render_template('pricing.html')

if __name__ == '__main__':
    # For production on Hostinger, set debug=False
    app.run(debug=os.environ.get('FLASK_ENV') != 'production', host='0.0.0.0', port=5000)
