from flask import Blueprint, render_template, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
import os
import time
from threading import Thread

bp = Blueprint('main', __name__)

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def process_pcap_async(filepath, session_id):
    """Process PCAP file asynchronously."""
    from app.parsers.pcap_parser import PCAPParser
    from app.visualizers.callflow_generator import CallflowGenerator

    try:
        # Parse PCAP file
        parser = PCAPParser(filepath)
        sessions = parser.parse()

        # Generate callflow visualization data
        generator = CallflowGenerator(sessions)
        callflow_data = generator.generate()

        # Store results (in production, use Redis/DB)
        result_file = os.path.join(current_app.config['UPLOAD_FOLDER'], f'{session_id}_result.json')
        import json
        with open(result_file, 'w') as f:
            json.dump(callflow_data, f)

    except Exception as e:
        error_file = os.path.join(current_app.config['UPLOAD_FOLDER'], f'{session_id}_error.json')
        import json
        with open(error_file, 'w') as f:
            json.dump({'error': str(e)}, f)

@bp.route('/')
def index():
    """Render main page."""
    return render_template('index.html')

@bp.route('/upload', methods=['POST'])
def upload_file():
    """Handle PCAP file upload."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        session_id = str(int(time.time() * 1000))
        new_filename = f'{session_id}_{filename}'
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], new_filename)

        # Save file
        file.save(filepath)

        # Start async processing
        thread = Thread(target=process_pcap_async, args=(filepath, session_id))
        thread.start()

        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': 'File uploaded successfully. Processing started.'
        })
    else:
        return jsonify({'error': 'Invalid file type. Allowed types: pcap, pcapng, cap'}), 400

@bp.route('/status/<session_id>')
def check_status(session_id):
    """Check processing status of a session."""
    result_file = os.path.join(current_app.config['UPLOAD_FOLDER'], f'{session_id}_result.json')
    error_file = os.path.join(current_app.config['UPLOAD_FOLDER'], f'{session_id}_error.json')

    if os.path.exists(result_file):
        return jsonify({'status': 'completed', 'session_id': session_id})
    elif os.path.exists(error_file):
        import json
        with open(error_file, 'r') as f:
            error_data = json.load(f)
        return jsonify({'status': 'error', 'error': error_data.get('error')}), 500
    else:
        return jsonify({'status': 'processing'})

@bp.route('/result/<session_id>')
def get_result(session_id):
    """Get processed callflow data."""
    result_file = os.path.join(current_app.config['UPLOAD_FOLDER'], f'{session_id}_result.json')

    if os.path.exists(result_file):
        import json
        with open(result_file, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    else:
        return jsonify({'error': 'Results not found'}), 404

@bp.route('/callflow/<session_id>')
def view_callflow(session_id):
    """Render callflow visualization page."""
    return render_template('callflow.html', session_id=session_id)

@bp.route('/api/packet/<session_id>/<int:packet_num>')
def get_packet_details(session_id, packet_num):
    """Get detailed information about a specific packet."""
    # This will be implemented with packet detail extraction
    return jsonify({'packet_num': packet_num, 'details': 'Not implemented yet'})
