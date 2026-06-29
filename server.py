from flask import Flask, request, jsonify, send_file
from Crypto.Cipher import AES
import hashlib
import hmac
import os

app = Flask(__name__)

# -----------------------------
# Configuration
# -----------------------------
ENCRYPTED_FOLDER = "encrypted_files"
UPLOAD_FOLDER = "uploads"

os.makedirs(ENCRYPTED_FOLDER, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load secret key
with open("secret.key", "rb") as f:
    KEY = f.read()


# -----------------------------
# Upload & Encrypt
# -----------------------------
@app.route('/upload', methods=['POST'])
def upload():

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']

    if file.filename == "":
        return jsonify({"error": "Filename missing"}), 400

    data = file.read()

    cipher = AES.new(KEY, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data)

    filename = file.filename
    enc_path = os.path.join(
        ENCRYPTED_FOLDER,
        filename + ".enc"
    )

    # Save encrypted file
    with open(enc_path, "wb") as f:
        f.write(cipher.nonce)
        f.write(tag)
        f.write(ciphertext)

    # Generate HMAC
    digest = hmac.new(
        KEY,
        ciphertext,
        hashlib.sha256
    ).hexdigest()

    with open(enc_path + ".hmac", "w") as f:
        f.write(digest)

    return jsonify({
        "message": "Encrypted Upload Successful",
        "file": filename
    }), 200


# -----------------------------
# Download & Decrypt
# -----------------------------
@app.route('/download/<filename>', methods=['GET'])
def download(filename):

    enc_path = os.path.join(
        ENCRYPTED_FOLDER,
        filename + ".enc"
    )

    hmac_path = enc_path + ".hmac"

    if not os.path.exists(enc_path):
        return jsonify({"error": "Encrypted file not found"}), 404

    if not os.path.exists(hmac_path):
        return jsonify({"error": "HMAC file missing"}), 404

    with open(enc_path, "rb") as f:
        nonce = f.read(16)
        tag = f.read(16)
        ciphertext = f.read()

    with open(hmac_path, "r") as f:
        stored_hmac = f.read()

    new_hmac = hmac.new(
        KEY,
        ciphertext,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(stored_hmac, new_hmac):
        return jsonify({
            "error": "Integrity Check Failed"
        }), 400

    cipher = AES.new(
        KEY,
        AES.MODE_EAX,
        nonce=nonce
    )

    try:
        plaintext = cipher.decrypt(ciphertext)
        cipher.verify(tag)
    except ValueError:
        return jsonify({
            "error": "Tag Verification Failed"
        }), 400

    output_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    with open(output_path, "wb") as f:
        f.write(plaintext)

    return send_file(
        output_path,
        as_attachment=True
    )


# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)