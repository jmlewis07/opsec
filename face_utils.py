import face_recognition

def compare_faces(id_image_path, selfie_image_path):
    try:
        id_image = face_recognition.load_image_file(id_image_path)
        selfie_image = face_recognition.load_image_file(selfie_image_path)
        id_encodings = face_recognition.face_encodings(id_image)
        selfie_encodings = face_recognition.face_encodings(selfie_image)
        if not id_encodings or not selfie_encodings:
            return False, "No face detected in one of the images."
        match = face_recognition.compare_faces([id_encodings[0]], selfie_encodings[0])[0]
        return match, "Match" if match else "No match"
    except Exception as e:
        return False, str(e)
