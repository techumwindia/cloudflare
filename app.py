"""
Four Education - Image Upload/View via Cloudflare R2 (Flask)

Setup:
    pip install flask boto3 python-dotenv

Environment variables (put these in a .env file or your host's env settings):
    R2_ACCOUNT_ID=your_account_id
    R2_ACCESS_KEY_ID=your_access_key
    R2_SECRET_ACCESS_KEY=your_secret_key
    R2_BUCKET_NAME=four-education-images
    R2_PUBLIC_URL=https://your-public-bucket-url  (R2.dev URL or custom domain, no trailing slash)

Run:
    python app.py
"""

import os
import uuid
from flask import Flask, request, jsonify, render_template_string
import boto3
from botocore.config import Config
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

R2_ACCOUNT_ID = os.environ.get("R2_ACCOUNT_ID")
R2_ACCESS_KEY_ID = os.environ.get("R2_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY")
R2_BUCKET_NAME = os.environ.get("R2_BUCKET_NAME")
R2_PUBLIC_URL = os.environ.get("R2_PUBLIC_URL")

s3 = boto3.client(
    "s3",
    endpoint_url=f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY,
    config=Config(signature_version="s3v4"),
    region_name="auto",
)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


PAGE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Four Education — Image Upload</title>
<style>
  body { font-family: sans-serif; max-width: 700px; margin: 40px auto; padding: 0 20px; }
  h1 { color: #0E3255; }
  .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; margin-top: 20px; }
  .gallery img { width: 100%; border-radius: 8px; border: 1px solid #ddd; }
  button { background: #439F54; color: white; border: none; padding: 10px 18px; border-radius: 6px; cursor: pointer; }
  #status { margin-top: 10px; color: #555; }
</style>
</head>
<body>
  <h1>Image Upload (R2)</h1>
  <input type="file" id="fileInput" accept="image/*">
  <button onclick="uploadImage()">Upload</button>
  <p id="status"></p>
  <div class="gallery" id="gallery"></div>

<script>
  async function uploadImage() {
    const input = document.getElementById("fileInput");
    if (!input.files[0]) return alert("Choose a file first");

    const formData = new FormData();
    formData.append("image", input.files[0]);

    document.getElementById("status").textContent = "Uploading...";
    const res = await fetch("/api/upload-image", { method: "POST", body: formData });

    if (res.ok) {
      const data = await res.json();
      document.getElementById("status").textContent = "Uploaded!";
      const img = document.createElement("img");
      img.src = data.url;
      document.getElementById("gallery").prepend(img);
    } else {
      document.getElementById("status").textContent = "Upload failed.";
    }
  }

  async function loadGallery() {
    const res = await fetch("/api/images");
    const data = await res.json();
    const gallery = document.getElementById("gallery");
    data.images.forEach(url => {
      const img = document.createElement("img");
      img.src = url;
      gallery.appendChild(img);
    });
  }
  loadGallery();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE_TEMPLATE)


@app.route("/api/upload-image", methods=["POST"])
def upload_image():
    if "image" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["image"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file"}), 400

    ext = file.filename.rsplit(".", 1)[1].lower()
    key = f"uploads/{uuid.uuid4()}.{ext}"

    try:
        s3.upload_fileobj(
            file,
            R2_BUCKET_NAME,
            key,
            ExtraArgs={"ContentType": file.mimetype},
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    url = f"{R2_PUBLIC_URL}/{key}"
    return jsonify({"url": url, "key": key})


@app.route("/api/images", methods=["GET"])
def list_images():
    try:
        response = s3.list_objects_v2(Bucket=R2_BUCKET_NAME, Prefix="uploads/")
        urls = [
            f"{R2_PUBLIC_URL}/{obj['Key']}"
            for obj in response.get("Contents", [])
        ]
        return jsonify({"images": urls})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
