FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir flask==3.0.3 flask-cors==4.0.1 PyMySQL==1.1.1 python-dotenv==1.0.1 cryptography==43.0.1 qrcode==7.4.2 Pillow==10.4.0 requests==2.32.3
COPY . .
CMD ["python","main.py"]
