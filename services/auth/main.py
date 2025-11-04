from flask import Flask, request, jsonify
from flask_cors import CORS
import os, uuid, base64, logging, traceback, pymysql, requests
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from dotenv import load_dotenv
app = Flask(__name__)
CORS(app)
load_dotenv()

DB_HOST=os.getenv("DB_HOST","mysql"); DB_USER=os.getenv("DB_USER","root")
DB_PASS=os.getenv("DB_PASS","root");  DB_NAME=os.getenv("DB_NAME","xpressatec")
PASSWORD_KEY=os.getenv("PASSWORD_KEY","mQudz77awbBB7s4fqKickVscZgrgqkZi")
LOG_FILE=os.getenv("LOG_FILE","/opt/xpressaBack/register.log")
PERSONAS_URL=os.getenv("PERSONAS_URL","http://personas:8000")

logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(message)s")

def get_conn():
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=DB_NAME, charset="utf8mb4")

def pad(b:bytes)->bytes:
    pad_len = 16 - (len(b) % 16)
    return b + bytes([pad_len])*pad_len
def unpad(b:bytes)->bytes:
    return b[:-b[-1]]

def encrypt_password(password:str, key:str)->str:
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key.encode("utf-8")), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()
    ct = enc.update(pad(password.encode("utf-8"))) + enc.finalize()
    return base64.b64encode(iv+ct).decode("utf-8")

def decrypt_password(encrypted:str, key:str)->str:
    blob = base64.b64decode(encrypted)
    iv, ct = blob[:16], blob[16:]
    dec = Cipher(algorithms.AES(key.encode("utf-8")), modes.CBC(iv), backend=default_backend()).decryptor()
    pt = unpad(dec.update(ct)+dec.finalize())
    return pt.decode("utf-8")
@app.post("/register")
def register():
    cur=None; conn=None
    try:
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password = request.form.get('password')
        fecha_nacimiento = request.form.get('fecha_nacimiento')
        rol = request.form.get('rol')
        cedula = request.form.get('cedula')

        if not all([nombre, email, password, rol, fecha_nacimiento]):
            return jsonify({"status":"error","message":"Faltan campos obligatorios"}), 400

        user_uuid = 'OM' + str(uuid.uuid4())
        password_enc = encrypt_password(password, PASSWORD_KEY)

        conn = get_conn()
        cur = conn.cursor()
        sql = """INSERT INTO Personas (`nombre`, `fecha_nacimiento`, `ruta_imagen`, `correo`, `contraseña`, `rol`, `cedula_profesional`, `UUID`)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"""
        cur.execute(sql, (nombre, fecha_nacimiento, None, email, password_enc, rol,
                          cedula if (rol or "").lower()=='terapeuta' else None, user_uuid))
        conn.commit()
        id_persona = cur.lastrowid
        logging.info(f"[auth] Persona registrada: {nombre} ({rol}) uuid={user_uuid} id={id_persona}")

        if (rol or "").lower()=='terapeuta' and cedula:
            cur.execute("INSERT INTO Terapeutas (id_persona, cedula_profesional, especialidad, tipo_sector) VALUES (%s,%s,%s,%s)",
                        (id_persona, cedula, None, 'PR'))
            conn.commit()

        if (rol or "").lower()=='paciente':
            try:
                r = requests.post(f"{PERSONAS_URL}/personas/qr/{user_uuid}", timeout=10)
                logging.info(f"[auth] QR solicitado -> personas_service status={r.status_code}")
            except Exception as e:
                logging.error(f"[auth] Error solicitando QR: {e}")

        return jsonify({"status":"success","message":"Registro exitoso.","id_persona":id_persona,"uuid":user_uuid})

    except Exception:
        if conn: conn.rollback()
        logging.error("Error en /register:\n" + traceback.format_exc())
        return jsonify({"status":"error","message":"Error interno"}), 500
    finally:
        if cur: cur.close()
        if conn: conn.close()
@app.post("/login")
def login():
    cur=None; conn=None
    try:
        data=request.get_json(force=True)
        correo=data.get('email'); password=data.get('password')
        if not correo or not password:
            return jsonify({"success":False,"message":"Falta email o contraseña"}), 400

        conn=get_conn(); cur=conn.cursor()
        cur.execute("SELECT id_persona, nombre, `contraseña`, rol, UUID FROM Personas WHERE correo=%s", (correo,))
        row=cur.fetchone()
        if not row:
            return jsonify({"success":False,"message":"Correo no encontrado."})

        id_persona, nombre, enc_pwd, rol, user_uuid = row
        try:
            plain = decrypt_password(enc_pwd, PASSWORD_KEY)
        except Exception:
            return jsonify({"success":False,"message":"Error al descifrar contraseña."}), 500

        if password==plain:
            return jsonify({"success":True,"idPersona":id_persona,"nombre":nombre,"rol":rol,"uuid":user_uuid})
        else:
            return jsonify({"success":False,"message":"Contraseña incorrecta."})
    except Exception as e:
        return jsonify({"success":False,"message":str(e)})
    finally:
        if cur: cur.close()
        if conn: conn.close()
@app.get("/health")
def health(): return {"ok":True,"service":"auth"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
