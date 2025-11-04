from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os, logging, traceback, pymysql
from qrcode import QRCode
from dotenv import load_dotenv

app = Flask(__name__)
CORS(app)
load_dotenv()

DB_HOST=os.getenv("DB_HOST","mysql"); DB_USER=os.getenv("DB_USER","root")
DB_PASS=os.getenv("DB_PASS","root");  DB_NAME=os.getenv("DB_NAME","xpressatec")
QR_DIR=os.getenv("QR_DIR","/opt/xpressaBack/qr_codes")
LOG_FILE=os.getenv("LOG_FILE","/opt/xpressaBack/register.log")

os.makedirs(QR_DIR, exist_ok=True)
logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(message)s")

def get_conn():
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=DB_NAME, charset="utf8mb4")

@app.post("/personas/qr/<uuid_code>")
def gen_qr(uuid_code):
    cur=None; conn=None
    try:
        qr_file = os.path.join(QR_DIR, f"{uuid_code}.png")
        qr = QRCode(version=1, box_size=10, border=5)
        qr.add_data(uuid_code); qr.make(fit=True)
        qr.make_image(fill_color='black', back_color='white').save(qr_file)

        conn=get_conn(); cur=conn.cursor()
        cur.execute("UPDATE Personas SET ruta_imagen=%s WHERE UUID=%s AND rol='Paciente'", (qr_file, uuid_code))
        conn.commit()
        return jsonify({"ok":True,"qr_path":qr_file})
    except Exception:
        if conn: conn.rollback()
        logging.error("Error gen_qr:\n"+traceback.format_exc())
        return jsonify({"ok":False}),500
    finally:
        if cur: cur.close()
        if conn: conn.close()

def _get_patient_qr(uuid_code):
    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("SELECT ruta_imagen FROM Personas WHERE UUID=%s AND rol='Paciente'", (uuid_code,))
        r=cur.fetchone()
        return r[0] if r else None
    finally:
        cur.close(); conn.close()

@app.post("/get-patient-qr")
def get_patient_qr_route():
    data=request.get_json(force=True)
    uuid_code=data.get('uuid')
    if not uuid_code: return jsonify({"success":False,"message":"Falta uuid"}),400
    qr_path=_get_patient_qr(uuid_code)
    if qr_path and os.path.exists(qr_path):
        return send_file(qr_path, mimetype='image/png')
    return jsonify({"success":False,"message":"Paciente no encontrado o ruta inválida."}),404

@app.get("/health")
def health(): return {"ok":True,"service":"personas"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
