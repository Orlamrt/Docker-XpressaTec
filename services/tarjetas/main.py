from flask import Flask, jsonify
from flask_cors import CORS
import os, unicodedata, pymysql
from dotenv import load_dotenv

app=Flask(__name__)
CORS(app)
load_dotenv()

DB_HOST=os.getenv("DB_HOST","mysql"); DB_USER=os.getenv("DB_USER","root")
DB_PASS=os.getenv("DB_PASS","root");  DB_NAME=os.getenv("DB_NAME","xpressatec")

def get_conn():
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=DB_NAME, charset="utf8mb4")

def normalizar_nombre(s:str)->str:
    s=s.strip().lower()
    s=unicodedata.normalize('NFKD', s)
    s=''.join(ch for ch in s if not unicodedata.combining(ch))
    return s.replace(' ','_')

@app.get("/imagenes/<color_carpeta>")
def obtener_imagenes(color_carpeta):
    color = normalizar_nombre(color_carpeta).replace('_',' ')
    conn=get_conn(); cur=conn.cursor()
    try:
        sql = """SELECT id_tarjeta, nom_tarjeta, color, icono, texto, componente_gramatical
                 FROM tarjetas WHERE LOWER(color)=LOWER(%s) ORDER BY nom_tarjeta"""
        cur.execute(sql, (color,))
        rows = cur.fetchall()
        cols=['id_tarjeta','nom_tarjeta','color','icono','texto','componente_gramatical']
        return jsonify({"success":True,"imagenes":[dict(zip(cols,r)) for r in rows]})
    finally:
        cur.close(); conn.close()

@app.get("/health")
def health(): return {"ok":True,"service":"tarjetas"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
