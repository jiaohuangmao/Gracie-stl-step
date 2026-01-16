#!/usr/bin/env python3
"""
STL to STEP Converter - Web Interface
=====================================
基于 Flask 的 Web 界面，用于 STL 到 STEP 的转换
"""

import os
import uuid
import tempfile
from pathlib import Path
from flask import Flask, render_template_string, request, send_file, jsonify
from werkzeug.utils import secure_filename

# Import converter functions
from stl_to_step import convert_stl_to_step

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()

ALLOWED_EXTENSIONS = {'stl'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>STL to STEP Converter</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }
        
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 10px;
            font-size: 2rem;
        }
        
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 0.95rem;
        }
        
        .upload-area {
            border: 3px dashed #ddd;
            border-radius: 15px;
            padding: 40px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-bottom: 20px;
        }
        
        .upload-area:hover {
            border-color: #667eea;
            background: #f8f9ff;
        }
        
        .upload-area.dragover {
            border-color: #667eea;
            background: #f0f2ff;
        }
        
        .upload-icon {
            font-size: 4rem;
            margin-bottom: 15px;
        }
        
        .upload-text {
            color: #666;
            font-size: 1.1rem;
        }
        
        .upload-text span {
            color: #667eea;
            font-weight: 600;
        }
        
        .file-input {
            display: none;
        }
        
        .file-info {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
            display: none;
        }
        
        .file-info.show {
            display: block;
        }
        
        .file-name {
            font-weight: 600;
            color: #333;
            word-break: break-all;
        }
        
        .file-size {
            color: #666;
            font-size: 0.9rem;
        }
        
        .options {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .options h3 {
            color: #333;
            margin-bottom: 15px;
            font-size: 1rem;
        }
        
        .option-group {
            margin-bottom: 15px;
        }
        
        .option-group:last-child {
            margin-bottom: 0;
        }
        
        .option-group label {
            display: block;
            color: #555;
            margin-bottom: 8px;
            font-size: 0.9rem;
        }
        
        .option-group select,
        .option-group input[type="number"] {
            width: 100%;
            padding: 10px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            transition: border-color 0.3s;
        }
        
        .option-group select:focus,
        .option-group input[type="number"]:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .checkbox-group {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .checkbox-group input[type="checkbox"] {
            width: 18px;
            height: 18px;
            cursor: pointer;
        }
        
        .checkbox-group label {
            margin: 0;
            cursor: pointer;
        }
        
        .convert-btn {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        .convert-btn:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }
        
        .convert-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        
        .status {
            margin-top: 20px;
            padding: 15px;
            border-radius: 10px;
            display: none;
        }
        
        .status.show {
            display: block;
        }
        
        .status.processing {
            background: #e3f2fd;
            color: #1976d2;
        }
        
        .status.success {
            background: #e8f5e9;
            color: #2e7d32;
        }
        
        .status.error {
            background: #ffebee;
            color: #c62828;
        }
        
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid #1976d2;
            border-top-color: transparent;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            vertical-align: middle;
            margin-right: 10px;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .download-link {
            display: inline-block;
            margin-top: 10px;
            padding: 10px 20px;
            background: #2e7d32;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
            transition: background 0.3s;
        }
        
        .download-link:hover {
            background: #1b5e20;
        }
        
        .footer {
            text-align: center;
            margin-top: 30px;
            color: #999;
            font-size: 0.85rem;
        }
        
        .tech-info {
            background: #f0f4f8;
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            font-size: 0.85rem;
            color: #666;
        }
        
        .tech-info h4 {
            color: #333;
            margin-bottom: 10px;
        }
        
        .tech-info ul {
            list-style: none;
            padding-left: 0;
        }
        
        .tech-info li {
            padding: 3px 0;
        }
        
        .tech-info li::before {
            content: "•";
            color: #667eea;
            margin-right: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔄 STL to STEP</h1>
        <p class="subtitle">将网格文件转换为实体格式</p>
        
        <form id="convertForm" enctype="multipart/form-data">
            <div class="upload-area" id="uploadArea">
                <div class="upload-icon">📁</div>
                <p class="upload-text">拖放 STL 文件到这里，或 <span>点击上传</span></p>
                <input type="file" name="file" id="fileInput" class="file-input" accept=".stl">
            </div>
            
            <div class="file-info" id="fileInfo">
                <div class="file-name" id="fileName"></div>
                <div class="file-size" id="fileSize"></div>
            </div>
            
            <div class="options">
                <h3>⚙️ 转换选项</h3>
                
                <div class="option-group">
                    <label for="protocol">STEP 协议版本</label>
                    <select name="protocol" id="protocol">
                        <option value="AP214" selected>AP214 (推荐 - 汽车设计)</option>
                        <option value="AP203">AP203 (配置控制设计)</option>
                        <option value="AP242">AP242 (模型管理)</option>
                    </select>
                </div>
                
                <div class="option-group">
                    <label for="tolerance">缝合容差 (mm)</label>
                    <input type="number" name="tolerance" id="tolerance" 
                           value="0.000001" step="0.000001" min="0.0000001" max="1">
                </div>
                
                <div class="option-group">
                    <div class="checkbox-group">
                        <input type="checkbox" name="make_solid" id="makeSolid" checked>
                        <label for="makeSolid">尝试创建实体 (封闭网格)</label>
                    </div>
                </div>
            </div>
            
            <button type="submit" class="convert-btn" id="convertBtn" disabled>
                开始转换
            </button>
        </form>
        
        <div class="status" id="status"></div>
        
        <div class="tech-info">
            <h4>📋 技术说明</h4>
            <ul>
                <li>STL (Stereolithography) 是三角网格格式</li>
                <li>STEP (Standard for Exchange of Product Data) 是实体格式</li>
                <li>转换过程会将三角形缝合成边界表示 (B-Rep)</li>
                <li>支持 ASCII 和 Binary STL 格式</li>
                <li>使用 Open CASCADE Technology 进行转换</li>
            </ul>
        </div>
        
        <p class="footer">Powered by Open CASCADE Technology & Python</p>
    </div>
    
    <script>
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const fileInfo = document.getElementById('fileInfo');
        const fileName = document.getElementById('fileName');
        const fileSize = document.getElementById('fileSize');
        const convertBtn = document.getElementById('convertBtn');
        const convertForm = document.getElementById('convertForm');
        const status = document.getElementById('status');
        
        // Click to upload
        uploadArea.addEventListener('click', () => fileInput.click());
        
        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                handleFileSelect(files[0]);
            }
        });
        
        // File input change
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileSelect(e.target.files[0]);
            }
        });
        
        function handleFileSelect(file) {
            if (!file.name.toLowerCase().endsWith('.stl')) {
                showStatus('请选择 STL 文件', 'error');
                return;
            }
            
            fileName.textContent = file.name;
            fileSize.textContent = formatFileSize(file.size);
            fileInfo.classList.add('show');
            convertBtn.disabled = false;
            status.classList.remove('show');
        }
        
        function formatFileSize(bytes) {
            if (bytes < 1024) return bytes + ' B';
            if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
            return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
        }
        
        function showStatus(message, type) {
            status.textContent = message;
            status.className = 'status show ' + type;
        }
        
        convertForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const formData = new FormData(convertForm);
            convertBtn.disabled = true;
            
            status.innerHTML = '<span class="spinner"></span> 正在转换中，请稍候...';
            status.className = 'status show processing';
            
            try {
                const response = await fetch('/convert', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (result.success) {
                    status.innerHTML = `✅ 转换成功！<br>
                        输出文件大小: ${result.output_size}<br>
                        <a href="/download/${result.file_id}" class="download-link">⬇️ 下载 STEP 文件</a>`;
                    status.className = 'status show success';
                } else {
                    showStatus('❌ 转换失败: ' + result.error, 'error');
                }
            } catch (error) {
                showStatus('❌ 网络错误: ' + error.message, 'error');
            }
            
            convertBtn.disabled = false;
        });
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/convert', methods=['POST'])
def convert():
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '没有上传文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': '没有选择文件'})
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': '只支持 STL 文件'})
        
        # Get options
        protocol = request.form.get('protocol', 'AP214')
        tolerance = float(request.form.get('tolerance', '1e-6'))
        make_solid = request.form.get('make_solid') == 'on'
        
        # Save uploaded file
        file_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        stl_path = os.path.join(app.config['UPLOAD_FOLDER'], f'{file_id}.stl')
        step_path = os.path.join(app.config['UPLOAD_FOLDER'], f'{file_id}.step')
        
        file.save(stl_path)
        
        # Convert
        success = convert_stl_to_step(
            stl_path=stl_path,
            step_path=step_path,
            tolerance=tolerance,
            make_solid=make_solid,
            application_protocol=protocol
        )
        
        if success and os.path.exists(step_path):
            output_size = os.path.getsize(step_path)
            
            # Format size
            if output_size < 1024:
                size_str = f'{output_size} B'
            elif output_size < 1024 * 1024:
                size_str = f'{output_size / 1024:.2f} KB'
            else:
                size_str = f'{output_size / (1024 * 1024):.2f} MB'
            
            return jsonify({
                'success': True,
                'file_id': file_id,
                'output_size': size_str,
                'original_name': os.path.splitext(filename)[0] + '.step'
            })
        else:
            return jsonify({'success': False, 'error': '转换过程中出错'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/download/<file_id>')
def download(file_id):
    try:
        step_path = os.path.join(app.config['UPLOAD_FOLDER'], f'{file_id}.step')
        
        if not os.path.exists(step_path):
            return jsonify({'error': '文件不存在'}), 404
        
        return send_file(
            step_path,
            as_attachment=True,
            download_name='converted.step',
            mimetype='application/step'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("STL to STEP Converter - Web Interface")
    print("=" * 60)
    print(f"临时文件目录: {app.config['UPLOAD_FOLDER']}")
    print()
    app.run(host='0.0.0.0', port=5000, debug=False)
