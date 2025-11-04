from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess, json

app=Flask(__name__)
CORS(app)

@app.post("/buscar-cedula")
def buscar_cedula():
    data=request.get_json(force=True)
    cedula=data.get('cedula')
    try:
        result = subprocess.run(['python','API_CedulaProfesional.py', cedula],
                                capture_output=True, text=True, check=True, encoding='utf-8')
        if result.stdout:
            try:
                return jsonify(json.loads(result.stdout))
            except json.JSONDecodeError:
                return jsonify({'status':'error','mensaje':'Salida no es JSON','salida_recibida':result.stdout}),500
        return jsonify({'status':'error','mensaje':'Script no devolvió salida'}),500
    except subprocess.CalledProcessError as e:
        return jsonify({'status':'error','mensaje':e.stderr or str(e),'stdout':e.stdout}),500

@app.get("/health")
def health(): return {"ok":True,"service":"cedula"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
