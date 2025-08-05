from flask import Flask, render_template, request, redirect, url_for, flash
import os, sqlite3, uuid, base64
from datetime import datetime
import smtplib
from email.message import EmailMessage
from config import EMAIL_ADDRESS, EMAIL_PASSWORD
from face_utils import compare_faces

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024 * 1024  # 64 MB limit

UPLOAD_FOLDER = 'static/uploads'
DB_PATH = 'database.db'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS submissions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  email TEXT, id_path TEXT,
                  selfie_path TEXT, result TEXT,
                  timestamp TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    user_email = request.form.get('email')
    id_image = request.files.get('id_image')
    selfie_file = request.files.get('selfie_image')
    selfie_data = request.form.get('selfie_data')

    # Save ID image
    id_filename = uuid.uuid4().hex + os.path.splitext(id_image.filename)[1]
    id_path = os.path.join(UPLOAD_FOLDER, id_filename)
    id_image.save(id_path)

    # Save selfie
    if selfie_file and selfie_file.filename:
        selfie_filename = uuid.uuid4().hex + os.path.splitext(selfie_file.filename)[1]
        selfie_path = os.path.join(UPLOAD_FOLDER, selfie_filename)
        selfie_file.save(selfie_path)
    elif selfie_data:
        header, encoded = selfie_data.split(',', 1)
        data = base64.b64decode(encoded)
        selfie_filename = uuid.uuid4().hex + '.jpg'
        selfie_path = os.path.join(UPLOAD_FOLDER, selfie_filename)
        with open(selfie_path, 'wb') as f:
            f.write(data)
    else:
        flash('No selfie provided', 'error')
        return redirect(url_for('index'))

    # Compare faces
    match, result_message = compare_faces(id_path, selfie_path)

    # Log submission
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO submissions (email, id_path, selfie_path, result, timestamp) VALUES (?, ?, ?, ?, ?)',
              (user_email, id_path, selfie_path, result_message, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

    # Email notification
    send_email_notification(user_email)

    return redirect(url_for('thank_you'))

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, email, result, timestamp FROM submissions ORDER BY timestamp DESC')
    rows = c.fetchall()
    submissions = [{'id':r[0],'email':r[1],'result':r[2],'timestamp':r[3]} for r in rows]
    conn.close()
    return render_template('dashboard.html', submissions=submissions)

@app.route('/view/<int:sub_id>')
def view_submission(sub_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, email, id_path, selfie_path, result, timestamp FROM submissions WHERE id=?', (sub_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        flash('Submission not found','error')
        return redirect(url_for('dashboard'))
    sub = dict(id=row[0],email=row[1],id_path=row[2],selfie_path=row[3],result=row[4],timestamp=row[5])
    return render_template('view_submission.html', sub=sub)

@app.route('/delete/<int:sub_id>')
def delete_submission(sub_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM submissions WHERE id=?',(sub_id,))
    conn.commit()
    conn.close()
    flash('Submission deleted','info')
    return redirect(url_for('dashboard'))

@app.route('/thankyou')
def thank_you():
    return render_template('thankyou.html')

def send_email_notification(user_email):
    msg = EmailMessage()
    msg['Subject'] = 'New Verification Submission Received'
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = EMAIL_ADDRESS
    msg.set_content(f"""
    A new verification has been submitted.

    Submitted email: {user_email}
    Please log in to the admin dashboard to review it.
    """)
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com',465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
    except Exception as e:
        print(f"Failed to send email: {e}" )

if __name__=='__main__':
    app.run(debug=True)
