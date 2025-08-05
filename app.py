
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

submissions = []

@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/personal-info', methods=['GET', 'POST'])
def personal_info():
    if request.method == 'POST':
        session['personal_info'] = dict(request.form)
        return redirect(url_for('verify'))
    return render_template('personal_info.html')

@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if request.method == 'POST':
        personal_info = session.get('personal_info', {})
        # Save uploaded files
        id_front = request.files.get('id_front')
        id_back = request.files.get('id_back')
        selfie_image = request.form.get('selfie_image')

        id_front_url = id_back_url = selfie_url = None
        if id_front:
            id_front_filename = secure_filename(id_front.filename)
            id_front.save(os.path.join(app.config['UPLOAD_FOLDER'], id_front_filename))
            id_front_url = url_for('uploaded_file', filename=id_front_filename)
        if id_back:
            id_back_filename = secure_filename(id_back.filename)
            id_back.save(os.path.join(app.config['UPLOAD_FOLDER'], id_back_filename))
            id_back_url = url_for('uploaded_file', filename=id_back_filename)
        if selfie_image and selfie_image.startswith("data:image"):
            import base64
            import uuid
            img_data = selfie_image.split(",")[1]
            selfie_bytes = base64.b64decode(img_data)
            selfie_filename = f"selfie_{uuid.uuid4().hex}.png"
            selfie_path = os.path.join(app.config['UPLOAD_FOLDER'], selfie_filename)
            with open(selfie_path, "wb") as f:
                f.write(selfie_bytes)
            selfie_url = url_for('uploaded_file', filename=selfie_filename)

        # Store submission in memory
        submissions.append({
            'personal_info': personal_info,
            'id_front_url': id_front_url,
            'id_back_url': id_back_url,
            'selfie_url': selfie_url
        })
        session['submitted'] = True
        return redirect(url_for('thankyou'))
    return render_template('verify.html')

@app.route('/thankyou')
def thankyou():
    return render_template('thankyou.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', submissions=submissions)

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)
