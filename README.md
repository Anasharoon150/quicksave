# QuickSave — Pinterest media PWA

A small installable web app that accepts a Pinterest share URL and attempts to download publicly accessible Pin media through `yt-dlp`.

## Important limitations
- Pinterest does not provide a general-purpose public API for downloading arbitrary Pins. This project uses `yt-dlp` extractors; Pinterest may change its site and extraction can stop working. Keep `yt-dlp` updated.
- It only accepts `pinterest.com` and `pin.it` links. It does not log into Pinterest, bypass private-Pin access, or defeat access controls.
- Download only media you own or have permission to save. Follow Pinterest's terms and applicable copyright law.
- The app stores downloaded files temporarily on the server. The in-memory download-token map resets on restart; downloads can disappear when the hosting platform restarts or replaces the instance.
- The app is a working starter, not a guaranteed extractor for every Pin. Test with a public Pin before relying on it.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000. For Android testing on the same Wi-Fi, open `http://YOUR_COMPUTER_LAN_IP:8000` in Chrome. PWA installation and Android share-target behavior require HTTPS (or localhost); use a public HTTPS deployment for the real workflow.

## Deploy to Render

1. Create a GitHub repository and push this folder.
2. In Render, choose **New → Blueprint**, connect the repository, and let it read `render.yaml`.
3. Wait for deployment and open the HTTPS `onrender.com` URL.
4. On Android Chrome, open the site, use the browser menu → **Install app** / **Add to Home screen**.
5. Open Pinterest → open a Pin → three dots → Share → choose QuickSave. If it is not listed, use Android's share-sheet app list and ensure the PWA is installed in Chrome.
6. QuickSave should open with the shared URL filled in. Tap **Download file**.

A persistent disk is recommended if you want files to survive service restarts. This starter uses temporary local storage and no persistent disk.

## Desktop
Open the deployed URL, paste a Pin URL, click Fetch, then Download file.

## Security and production hardening
Before exposing this publicly, add authentication or rate limiting, request-size/time limits, per-user quotas, periodic cleanup of old download folders, and persistent job storage. Do not make this an unrestricted public proxy. Use HTTPS only in production.

## Troubleshooting
- **No extractor / unsupported Pin:** update `yt-dlp`; some Pinterest formats or Pins may not be supported.
- **Share target missing:** install the PWA from Chrome first; share-target is supported by Chromium-based browsers, not every browser.
- **Download opens instead of saving:** use the browser's download prompt or check the Downloads folder.
- **Private or restricted Pin:** this app intentionally does not sign in or bypass access controls.
