# Four Education — Image Upload via Cloudflare R2

A single-service Flask app: upload form + gallery, backed by Cloudflare R2 storage.

## Files

- `app.py` — the Flask app (routes: `/`, `/api/upload-image`, `/api/images`)
- `requirements.txt` — Python dependencies
- `.env.example` — copy to `.env` and fill in your R2 credentials
- `.gitignore` — keeps `.env` and Python cache out of git
- `Procfile` — tells Render/Heroku how to start the app with gunicorn

## Local setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # then fill in your real R2 values
python app.py
```

Visit `http://localhost:5000`.

## Cloudflare R2 setup

1. Cloudflare dashboard → R2 → create a bucket.
2. R2 → Manage API Tokens → create a token with Object Read & Write for that bucket.
   Save the Account ID, Access Key ID, and Secret Access Key into `.env`.
3. For public viewing: enable the bucket's public R2.dev URL, or connect a custom
   domain under bucket Settings → Custom Domains. Put that URL in `R2_PUBLIC_URL`
   (no trailing slash).

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

## Deploy on Render

1. New → Web Service → connect this GitHub repo.
2. Build command: `pip install -r requirements.txt`
3. Start command: `gunicorn app:app`
4. Add the same environment variables from `.env` under the service's Environment tab.
5. Enable auto-deploy on push to `main`.
