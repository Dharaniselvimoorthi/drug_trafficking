import os
import json
import pickle
import pandas as pd
from flask import Flask, request, render_template, jsonify, send_file
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from pymongo import MongoClient
from ml.predict import analyze_dataset
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import datetime

load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['REPORT_FOLDER'] = 'reports'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

os.makedirs('uploads', exist_ok=True)
os.makedirs('reports', exist_ok=True)

# --- MongoDB Connection ---
client = MongoClient(os.getenv('mongodb+srv://DharaniselviMoorthi:dharani31@cluster0.v2jzapg.mongodb.net/<drug_detectio>?appName=Cluster0'))
db = client['drug_detection']
results_collection = db['analysis_results']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Only CSV files are allowed'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    # Run ML analysis
    results = analyze_dataset(filepath)

    # Save results to MongoDB
    record = {
        'filename': filename,
        'timestamp': datetime.datetime.utcnow(),
        'total_messages': results['total_messages'],
        'suspicious_users': results['suspicious_users']
    }
    inserted = results_collection.insert_one(record)
    results['record_id'] = str(inserted.inserted_id)

    return jsonify(results)

@app.route('/results')
def results_page():
    return render_template('results.html')

@app.route('/report/csv/<record_id>')
def download_csv(record_id):
    from bson import ObjectId
    record = results_collection.find_one({'_id': ObjectId(record_id)})
    if not record:
        return 'Not found', 404

    df = pd.DataFrame(record['suspicious_users'])
    report_path = os.path.join(app.config['REPORT_FOLDER'], f'report_{record_id}.csv')
    df.to_csv(report_path, index=False)
    return send_file(report_path, as_attachment=True)

@app.route('/report/pdf/<record_id>')
def download_pdf(record_id):
    from bson import ObjectId
    record = results_collection.find_one({'_id': ObjectId(record_id)})
    if not record:
        return 'Not found', 404

    pdf_path = os.path.join(app.config['REPORT_FOLDER'], f'report_{record_id}.pdf')
    c = canvas.Canvas(pdf_path, pagesize=letter)
    c.setFont('Helvetica-Bold', 16)
    c.drawString(50, 750, 'Drug Trafficking Detection Report')
    c.setFont('Helvetica', 11)
    c.drawString(50, 725, f"File: {record['filename']}")
    c.drawString(50, 708, f"Date: {record['timestamp'].strftime('%Y-%m-%d %H:%M')}")
    c.drawString(50, 691, f"Total messages analysed: {record['total_messages']}")
    c.drawString(50, 674, f"Suspicious users found: {len(record['suspicious_users'])}")

    y = 645
    c.setFont('Helvetica-Bold', 11)
    c.drawString(50, y, 'Username')
    c.drawString(200, y, 'Risk Score')
    c.drawString(300, y, 'Suspicious Messages')
    c.drawString(450, y, 'Keywords')

    c.setFont('Helvetica', 10)
    for user in record['suspicious_users']:
        y -= 20
        if y < 60:
            c.showPage()
            y = 750
        c.drawString(50,  y, str(user.get('username', '')))
        c.drawString(200, y, str(user.get('risk_score', '')))
        c.drawString(300, y, str(user.get('suspicious_count', '')))
        kw = ', '.join(user.get('keywords', []))[:40]
        c.drawString(450, y, kw)

    c.save()
    return send_file(pdf_path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)