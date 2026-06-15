import os
import subprocess
import tempfile
import io
from flask import Flask, request, render_template_string, send_file

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # Лимит 100 МБ

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>tlock Web Interface</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 40px; color: #333; }
        .container { max-width: 650px; margin: auto; background: #fff; padding: 30px; border-radius: 12px; box-shadow: 0 8px 16px rgba(0,0,0,0.1); }
        h2 { text-align: center; color: #2c3e50; margin-bottom: 30px; border-bottom: 2px solid #eee; padding-bottom: 10px; }
        h3 { color: #34495e; border-left: 4px solid #3498db; padding-left: 10px; margin-top: 30px; }
        form { margin-bottom: 20px; padding: 20px; background: #fcfcfc; border: 1px solid #e0e0e0; border-radius: 8px; }
        label { display: block; margin-bottom: 8px; font-weight: 600; color: #555; }
        input[type="file"], input[type="text"], select { 
            width: 100%; padding: 10px; margin-bottom: 20px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; font-size: 14px; 
        }
        input[type="submit"] { 
            width: 100%; background-color: #2ecc71; color: white; padding: 14px; border: none; border-radius: 6px; cursor: pointer; font-size: 16px; font-weight: bold; transition: background 0.3s; 
        }
        input[type="submit"]:hover { background-color: #27ae60; }
        .decrypt-btn { background-color: #3498db; }
        .decrypt-btn:hover { background-color: #2980b9; }
        .note { font-size: 12px; color: #7f8c8d; margin-top: -15px; margin-bottom: 15px; }
    </style>
</head>
<body>
    <div class="container">
        <h2>🔒 tlock (tle) Web Interface</h2>
        
        <h3>Encrypt File (Зашифровать)</h3>
        <form action="/encrypt" method="post" enctype="multipart/form-data">
            <label>1. Файл для шифрования:</label>
            <input type="file" name="file" required>
            
            <label>2. Параметр времени (Duration или Round):</label>
            <input type="text" name="time_param" placeholder="Например: 10s, 5m, 1h, 2d ИЛИ номер раунда 123456" required>
            <p class="note">Примеры: 10s (10 секунд), 5m (5 минут), 1h (1 час). Используется сеть mainnet quicknet.</p>
            
            <label>3. Тип параметра:</label>
            <select name="param_type">
                <option value="duration">Duration / Задержка (-D)</option>
                <option value="round">Specific Round / Конкретный раунд (-r)</option>
            </select>
            
            <input type="submit" value="Зашифровать и скачать">
        </form>

        <h3>Decrypt File (Расшифровать)</h3>
        <form action="/decrypt" method="post" enctype="multipart/form-data">
            <label>Загрузите зашифрованный файл:</label>
            <input type="file" name="file" required>
            <p class="note">Расшифровка сработает только если прошло заданное время или сеть drand достигла нужного раунда.</p>
            <input type="submit" class="decrypt-btn" value="Расшифровать и скачать">
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/encrypt', methods=['POST'])
def encrypt():
    if 'file' not in request.files: return "Ошибка: Нет файла", 400
    file = request.files['file']
    time_param = request.form.get('time_param')
    param_type = request.form.get('param_type')
    
    if file.filename == '' or not time_param: return "Ошибка: Не указан файл или параметры", 400

    temp_dir = tempfile.mkdtemp()
    input_path = os.path.join(temp_dir, "input_file")
    file.save(input_path)

    # ИСПРАВЛЕНИЕ: Добавлен явный флаг '-e' (encrypt), который теперь обязателен в tle v1.2.0+
    if param_type == 'duration':
        cmd = ["tle", "-e", "-D", time_param, input_path]
    else:
        cmd = ["tle", "-e", "-r", time_param, input_path]
        
    try:
        result = subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        os.remove(input_path)
        os.rmdir(temp_dir)
        return f"Ошибка шифрования: {e.stderr.decode('utf-8')}", 500
    except FileNotFoundError:
        return "Ошибка: утилита 'tle' не найдена в контейнере.", 500

    os.remove(input_path)
    os.rmdir(temp_dir)

    return send_file(io.BytesIO(result.stdout), as_attachment=True, download_name=f"encrypted_{file.filename}.tle")




@app.route('/decrypt', methods=['POST'])
def decrypt():
    if 'file' not in request.files: return "Ошибка: Нет файла", 400
    file = request.files['file']
    if file.filename == '': return "Ошибка: Файл не выбран", 400

    temp_dir = tempfile.mkdtemp()
    input_path = os.path.join(temp_dir, "input_file.tle")
    file.save(input_path)

    cmd = ["tle", "-d", input_path]
    
    try:
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, cmd, result.stdout, result.stderr)
    except subprocess.CalledProcessError as e:
        os.remove(input_path); os.rmdir(temp_dir)
        err_msg = e.stderr.decode('utf-8') if e.stderr else "Неизвестная ошибка (Возможно, время еще не наступило?)"
        return f"Ошибка расшифровки: {err_msg}", 500
    except FileNotFoundError:
        return "Ошибка: утилита 'tle' не найдена в контейнере.", 500

    os.remove(input_path)
    os.rmdir(temp_dir)

    clean_name = file.filename.replace('.tle', '').replace('.enc', '')
    return send_file(io.BytesIO(result.stdout), as_attachment=True, download_name=f"decrypted_{clean_name}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=49381)
