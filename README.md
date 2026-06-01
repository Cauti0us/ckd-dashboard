# CKD AI Prediction Dashboard

Options to share the app so others can open on their phones:

## Deploy to Streamlit Community Cloud (recommended)
1. Push this repository to GitHub.
2. Go to https://share.streamlit.io and connect your GitHub repo.
3. Select `app.py` as the main file and deploy. Streamlit Cloud will provide a public URL you can share.

## Temporary public URL with ngrok
1. Sign up for a free ngrok account: https://dashboard.ngrok.com/signup
2. Get your authtoken from https://dashboard.ngrok.com/get-started/your-authtoken
3. Install ngrok and set the authtoken locally:
```powershell
ngrok authtoken <YOUR_AUTHTOKEN>
ngrok http 8501
```
4. Share the generated `https://...ngrok.io` URL with others.

## Notes
- Streamlit Cloud is easiest for non-technical users and gives a persistent public URL.
- ngrok is quick for temporary sharing but requires an ngrok account and exposes your local machine.
