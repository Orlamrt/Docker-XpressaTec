import sys, json
cedula = sys.argv[1] if len(sys.argv)>1 else "N/A"
print(json.dumps({"status":"ok","cedula":cedula,"nombre":"Dummy","valida":True}, ensure_ascii=False))
