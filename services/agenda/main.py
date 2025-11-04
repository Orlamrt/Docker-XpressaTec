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

@app.post("/guardar-cita")
def guardar_cita():
    data=request.get_json(force=True)
    id_paciente=data.get('idPaciente')
    id_terapeuta=data.get('idTerapeuta')
    fecha_cita=data.get('fechaCita')

    conn=get_conn(); cur=conn.cursor()
    try:
        if not id_paciente:
            id_tutor=data.get('idTutor')
            if id_tutor:
                cur2=conn.cursor()
                cur2.execute("SELECT id_paciente FROM r_tutor_paciente WHERE id_tutor=%s LIMIT 1",(id_tutor,))
                r=cur2.fetchone(); cur2.close()
                id_paciente=r[0] if r else None

        if not id_paciente or not id_terapeuta or not fecha_cita:
            return jsonify({"success":False,"message":"Datos incompletos (idPaciente/idTerapeuta/fechaCita)"}),400

        cur.execute("INSERT INTO Agenda (id_paciente, id_terapeuta, cita) VALUES (%s,%s,%s)",
                    (id_paciente, id_terapeuta, fecha_cita))
        conn.commit()
        return jsonify({"success":True,"message":"Cita guardada correctamente"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success":False,"message":str(e)}),500
    finally:
        cur.close(); conn.close()

@app.get("/health")
def health(): return {"ok":True,"service":"agenda"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
