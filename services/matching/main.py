from flask import Flask, request, jsonify
from flask_cors import CORS
import os, pymysql
from dotenv import load_dotenv

app=Flask(__name__)
CORS(app)
load_dotenv()

DB_HOST=os.getenv("DB_HOST","mysql"); DB_USER=os.getenv("DB_USER","root")
DB_PASS=os.getenv("DB_PASS","root");  DB_NAME=os.getenv("DB_NAME","xpressatec")

def get_conn():
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=DB_NAME, charset="utf8mb4")

@app.post("/tutor-por-paciente")
def obtener_tutor_por_paciente():
    data=request.get_json(force=True)
    nombre_paciente=data.get('nombrePaciente')
    if not nombre_paciente:
        return jsonify({"success":False,"message":"Falta nombre del paciente"}),400

    conn=get_conn(); cur=conn.cursor()
    try:
        cur.execute("SELECT id_persona FROM Personas WHERE nombre=%s AND rol='Paciente' LIMIT 1",(nombre_paciente,))
        rp=cur.fetchone()
        if not rp: return jsonify({"success":False,"message":"Paciente no encontrado"}),404
        id_paciente=rp[0]

        cur.execute("SELECT id_tutor FROM r_tutor_paciente WHERE id_paciente=%s LIMIT 1",(id_paciente,))
        rt=cur.fetchone()
        if not rt: return jsonify({"success":False,"message":"No hay tutor asignado"}),404
        id_tutor=rt[0]

        cur.execute("SELECT nombre FROM Personas WHERE id_persona=%s LIMIT 1",(id_tutor,))
        tutor_row=cur.fetchone()
        nombre_tutor=tutor_row[0] if tutor_row else None

        cur.execute("SELECT id_terapeuta FROM r_tutor_terapeuta WHERE id_tutor=%s AND estado IN ('Activa','Espera') LIMIT 1",(id_tutor,))
        rtt=cur.fetchone()
        id_terapeuta=rtt[0] if rtt else None

        return jsonify({"success":True,"idPaciente":id_paciente,"idTutor":id_tutor,"nombreTutor":nombre_tutor,"idTerapeuta":id_terapeuta})
    finally:
        cur.close(); conn.close()

@app.get("/health")
def health(): return {"ok":True,"service":"matching"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
