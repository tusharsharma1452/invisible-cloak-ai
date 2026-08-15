# 🌐 Live Cloud Deployment Guide

This guide explains how to deploy your **Invisible Cloak 2.0 Web Application** to the internet for **100% Free** so anyone can use it from their phone or laptop browser.

---

## 🚀 Option 1: Deploy to Streamlit Community Cloud (Recommended - 100% Free)

Streamlit Cloud gives you a permanent public URL (e.g. `https://invisible-cloak-ai.streamlit.app`) with 24/7 uptime.

### Step 1: Initialize Git and Push to GitHub

1. Open your terminal in this project folder and run:
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Invisible Cloak 2.0 Web App"
   ```
2. Create a new repository on [GitHub](https://github.com/new) (e.g., `invisible-cloak-ai`).
3. Link and push your code:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/invisible-cloak-ai.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io/) and Sign In with your GitHub account.
2. Click **"New app"**.
3. Select your repository: `YOUR_USERNAME/invisible-cloak-ai`.
4. Set Main file path: `app.py`.
5. Click **"Deploy!"** 🚀

Your app will be live within 2 minutes with a shareable public URL!

---

## 🤗 Option 2: Deploy to Hugging Face Spaces (Free AI Cloud)

1. Go to [Hugging Face Spaces](https://huggingface.co/spaces) and click **"Create new Space"**.
2. Name your space (e.g. `invisible-cloak`).
3. Select **Space SDK**: **Streamlit**.
4. Clone the repository and push your project files (`app.py`, `requirements.txt`, `backgrounds/`, `models/`).
5. Hugging Face will automatically build and launch your live AI web app!

---

## 💻 Test the Web App Locally

To test the web application on your local machine before deploying:

```powershell
streamlit run app.py
```

This will automatically open your web browser at `http://localhost:8501`.
