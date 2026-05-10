# -*- coding: utf-8 -*-
import sys
import os
import threading
import queue
import webbrowser
import time
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from flask import Flask, Response, jsonify, request
from werkzeug.serving import make_server

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bascic.connet import connect_to_zemax
from web.templates import HTML_TEMPLATE

app = Flask(__name__)

zemax_objects = None
zemax_lock = threading.Lock()
is_running = True

analysis_functions = {
    'mtf': ('analysis.mtf_generator', 'generate_mtf_data_api'),
    'spot': ('analysis.spot_analysis', 'get_spot_data_from_api'),
    'energy': ('analysis.energy_analysis', 'get_encircled_energy_all_fields'),
    'field': ('analysis.FieldCurvatureAndDistortion', 'run_field_curvature_distortion'),
    'diffraction': ('analysis.DiffractionEncircledEnergy', 'run_diffraction_energy_analysis'),
    'huygens_psf': ('analysis.HuygensPsf', 'run_huygens_psf'),
    'huygens_mtf': ('analysis.HuygensMtf', 'run_huygens_mtf'),
    'detector': ('analysis.detector_analysis', 'get_detector_data'),
    'geometric': ('analysis.geometric_image', 'run_geometric_image_analysis'),
    'imaging': ('analysis.imaging_analysis', 'run_geometric_image_analysis'),
}

class StreamQueue:
    def __init__(self):
        self.queue = queue.Queue()
    
    def put(self, data):
        self.queue.put(data)
    
    def generator(self):
        while True:
            try:
                data = self.queue.get(timeout=30)
                if data is None:
                    break
                yield f"data: {data}\n\n"
            except:
                yield f"data: [TIMEOUT]\n\n"
        yield f"data: [DONE]\n\n"
    
    def close(self):
        self.queue.put(None)

@app.route('/')
def index():
    return HTML_TEMPLATE

@app.route('/api/status')
def status():
    global zemax_objects
    with zemax_lock:
        connected = zemax_objects is not None
    return jsonify({
        'connected': connected,
        'message': '' if connected else 'Not connected' if not connected else ''
    })

@app.route('/api/analyze/<analysis_type>')
def analyze(analysis_type):
    if analysis_type not in analysis_functions:
        return Response(f"data: [ERROR] Unknown analysis type: {analysis_type}\n\n", mimetype='text/event-stream')
    
    stream_queue = StreamQueue()
    
    def run_analysis():
        global zemax_objects
        
        try:
            with zemax_lock:
                if zemax_objects is None:
                    stream_queue.put('[ERROR] Zemax not connected. Please restart the server.')
                    stream_queue.close()
                    return
                current_objects = zemax_objects
            
            stream_queue.put(f'[{analysis_type}] Starting analysis...\n')
            
            module_path, func_name = analysis_functions[analysis_type]
            module = __import__(module_path, fromlist=[func_name])
            func = getattr(module, func_name)
            
            import io
            from contextlib import redirect_stdout
            
            f = io.StringIO()
            result = None
            
            try:
                with redirect_stdout(f):
                    if func_name in ['get_detector_data']:
                        result = func(current_objects, detector_number=1)
                    else:
                        result = func(current_objects)
                
                output = f.getvalue()
                
                if output:
                    for line in output.split('\n'):
                        if line.strip():
                            stream_queue.put(line)
                
                if result:
                    if isinstance(result, dict):
                        for k, v in result.items():
                            stream_queue.put(f'[{k}]: {v}')
                    elif isinstance(result, str):
                        stream_queue.put(result)
                
                stream_queue.put('\n[COMPLETE] Analysis finished successfully')
                
            except Exception as e:
                stream_queue.put(f'[ERROR] {str(e)}')
                
        except Exception as e:
            stream_queue.put(f'[ERROR] {str(e)}')
        finally:
            stream_queue.close()
    
    thread = threading.Thread(target=run_analysis)
    thread.daemon = True
    thread.start()
    
    return Response(stream_queue.generator(), mimetype='text/event-stream')

@app.route('/api/connect', methods=['POST'])
def connect():
    global zemax_objects
    with zemax_lock:
        if zemax_objects is None:
            zemax_objects = connect_to_zemax()
    return jsonify({'connected': zemax_objects is not None})

def init_connection():
    global zemax_objects
    print("🔗 Initializing Zemax connection...")
    zemax_objects = connect_to_zemax()
    if zemax_objects:
        print("✅ Zemax connection established")
    else:
        print("⚠️ Could not connect to Zemax. Please ensure Zemax is running.")

def run_server(host='127.0.0.1', port=5000):
    init_connection()
    server = make_server(host, port, app, threaded=True)
    url = f"http://{host}:{port}"
    print(f"\n🌐 Server started at {url}")
    print("📝 Opening browser...")
    time.sleep(0.5)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Shutting down server...")
        global is_running
        is_running = False
        server.shutdown()

if __name__ == '__main__':
    run_server()