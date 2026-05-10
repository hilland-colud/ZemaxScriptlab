# -*- coding: utf-8 -*-
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Zemax Analysis Control</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, sans-serif; 
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
        }
        .container { max-width: 1200px; margin: 0 auto; padding: 30px; }
        h1 { 
            text-align: center; 
            margin-bottom: 30px;
            font-size: 2.5em;
            background: linear-gradient(90deg, #00d4ff, #7b2cbf);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .status-bar {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 15px 25px;
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .status-item { display: flex; align-items: center; gap: 10px; }
        .status-dot { width: 12px; height: 12px; border-radius: 50%; }
        .connected { background: #00ff88; box-shadow: 0 0 10px #00ff88; }
        .disconnected { background: #ff4757; box-shadow: 0 0 10px #ff4757; }
        .btn-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }
        .btn {
            padding: 20px;
            border: none;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: center;
        }
        .btn-analysis { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #fff; }
        .btn:hover { transform: translateY(-3px); box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4); }
        .btn:active { transform: translateY(0); }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        .btn.running { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
        .data-modal {
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.8);
            z-index: 1000;
            justify-content: center;
            align-items: center;
        }
        .data-modal.active { display: flex; }
        .modal-content {
            background: #1a1a2e;
            border-radius: 15px;
            width: 90%;
            max-width: 900px;
            max-height: 80vh;
            overflow: hidden;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
        }
        .modal-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .modal-title { font-size: 1.3em; font-weight: 600; }
        .close-btn { background: rgba(255,255,255,0.2); border: none; color: #fff; width: 35px; height: 35px; border-radius: 50%; cursor: pointer; font-size: 18px; }
        .close-btn:hover { background: rgba(255,255,255,0.3); }
        .modal-body { padding: 20px; max-height: 60vh; overflow-y: auto; }
        .data-stream { font-family: 'Consolas', monospace; font-size: 13px; line-height: 1.6; white-space: pre-wrap; color: #00ff88; }
        .loading { text-align: center; padding: 40px; }
        .spinner { width: 50px; height: 50px; border: 4px solid rgba(255,255,255,0.1); border-top-color: #00d4ff; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 20px; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .stream-status { padding: 10px 20px; font-size: 12px; color: #888; border-top: 1px solid rgba(255,255,255,0.1); }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔬 Zemax Analysis Control</h1>
        
        <div class="status-bar">
            <div class="status-item">
                <div class="status-dot" id="connStatus"></div>
                <span id="connText">检查连接...</span>
            </div>
            <div class="status-item">
                <span id="serverStatus">服务状态: 启动中</span>
            </div>
        </div>
        
        <div class="btn-grid">
            <button class="btn btn-analysis" onclick="runAnalysis('mtf')">📊 MTF Analysis</button>
            <button class="btn btn-analysis" onclick="runAnalysis('spot')">⭕ Spot Diagram</button>
            <button class="btn btn-analysis" onclick="runAnalysis('energy')">🔵 Encircled Energy</button>
            <button class="btn btn-analysis" onclick="runAnalysis('field')">📐 Field Curvature</button>
            <button class="btn btn-analysis" onclick="runAnalysis('diffraction')">💎 Diffraction Energy</button>
            <button class="btn btn-analysis" onclick="runAnalysis('huygens_psf')">🌊 Huygens PSF</button>
            <button class="btn btn-analysis" onclick="runAnalysis('huygens_mtf')">📈 Huygens MTF</button>
            <button class="btn btn-analysis" onclick="runAnalysis('detector')">📷 Detector Analysis</button>
            <button class="btn btn-analysis" onclick="runAnalysis('geometric')">🖼️ Geometric Image</button>
            <button class="btn btn-analysis" onclick="runAnalysis('imaging')">🔍 Imaging Analysis</button>
        </div>
    </div>
    
    <div class="data-modal" id="dataModal">
        <div class="modal-content">
            <div class="modal-header">
                <span class="modal-title" id="modalTitle">Analysis Result</span>
                <button class="close-btn" onclick="closeModal()">×</button>
            </div>
            <div class="modal-body" id="modalBody">
                <div class="loading"><div class="spinner"></div><p>Running analysis...</p></div>
            </div>
            <div class="stream-status" id="streamStatus">Waiting for data...</div>
        </div>
    </div>
    
    <script>
        let currentEventSource = null;
        const analysisNames = {
            'mtf': 'MTF Analysis',
            'spot': 'Spot Diagram',
            'energy': 'Encircled Energy',
            'field': 'Field Curvature & Distortion',
            'diffraction': 'Diffraction Encircled Energy',
            'huygens_psf': 'Huygens PSF',
            'huygens_mtf': 'Huygens MTF',
            'detector': 'Detector Analysis',
            'geometric': 'Geometric Image',
            'imaging': 'Imaging Analysis'
        };
        
        function checkConnection() {
            fetch('/api/status')
                .then(r => r.json())
                .then(data => {
                    const dot = document.getElementById('connStatus');
                    const text = document.getElementById('connText');
                    if (data.connected) {
                        dot.className = 'status-dot connected';
                        text.textContent = 'Zemax 已连接';
                    } else {
                        dot.className = 'status-dot disconnected';
                        text.textContent = 'Zemax 未连接: ' + (data.message || '');
                    }
                })
                .catch(() => {
                    document.getElementById('connStatus').className = 'status-dot disconnected';
                    document.getElementById('connText').textContent = '服务离线';
                });
        }
        
        function runAnalysis(type) {
            if (currentEventSource) {
                currentEventSource.close();
            }
            
            const modal = document.getElementById('dataModal');
            const modalTitle = document.getElementById('modalTitle');
            const modalBody = document.getElementById('modalBody');
            const streamStatus = document.getElementById('streamStatus');
            
            modal.classList.add('active');
            modalTitle.textContent = analysisNames[type] || type;
            modalBody.innerHTML = '<div class="loading"><div class="spinner"></div><p>Running analysis...</p></div>';
            streamStatus.textContent = 'Connecting...';
            
            currentEventSource = new EventSource('/api/analyze/' + type);
            let buffer = '';
            
            currentEventSource.onmessage = function(e) {
                const data = e.data;
                if (data === '[DONE]') {
                    if (buffer) {
                        modalBody.innerHTML = '<pre class="data-stream">' + escapeHtml(buffer) + '</pre>';
                    }
                    streamStatus.textContent = 'Analysis completed';
                } else if (data.startsWith('[ERROR]')) {
                    modalBody.innerHTML = '<div style="color: #ff4757; padding: 20px;">' + escapeHtml(data.substring(7)) + '</div>';
                    streamStatus.textContent = 'Error occurred';
                } else {
                    buffer += data + '\\n';
                    modalBody.innerHTML = '<pre class="data-stream">' + escapeHtml(buffer) + '</pre>';
                    modalBody.scrollTop = modalBody.scrollHeight;
                    streamStatus.textContent = 'Receiving data...';
                }
            };
            
            currentEventSource.onerror = function() {
                streamStatus.textContent = 'Connection closed';
                currentEventSource.close();
                currentEventSource = null;
            };
        }
        
        function closeModal() {
            if (currentEventSource) {
                currentEventSource.close();
                currentEventSource = null;
            }
            document.getElementById('dataModal').classList.remove('active');
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        document.getElementById('serverStatus').textContent = '服务状态: 运行中';
        checkConnection();
        setInterval(checkConnection, 5000);
    </script>
</body>
</html>
"""