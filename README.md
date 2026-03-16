# ✨ StoryWeaver AI
### Multimodal Storytelling · Powered by Gemini 2.0 Flash · Google Cloud

> A cinematic AI creative director that weaves text, images, audio & video into one fluid multimodal stream using Gemini's native interleaved output.

🔗 **Live Demo**: https://storyweaver-ai-379966171327.us-central1.run.app

---

## 🌟 What it does

StoryWeaver AI transforms any story idea into a fully illustrated, narrated, cinematic experience:

- **📝 Text** — Gemini 2.0 Flash generates poetic, emotionally resonant scene narration
- **🖼️ Images** — Illustrations appear *inline*, exactly where Gemini interleaves them in the story
- **🎙️ Audio** — Google Cloud TTS Neural2-F narrates the full story with a cinematic voice
- **🎬 Video** — A Ken Burns cinematic video stitches all scenes with slow zoom/pan effects into a downloadable MP4
- **📥 Downloads** — Self-contained HTML, MP3 narration, and MP4 video all downloadable

The key differentiator: **one single Gemini API call** returns text and images natively interleaved — not stitched together separately.

---

## 🏗️ Architecture

```
User Prompt
    ↓
Streamlit Frontend (Google Cloud Run)
    ↓
Gemini 2.0 Flash [responseModalities: TEXT + IMAGE]  ← Google GenAI SDK
    ↓ (single interleaved stream)
┌─────────────────┬──────────────────┬─────────────────┐
│  Illustrated    │  Cloud TTS       │  Ken Burns      │
│  Story          │  Neural2-F       │  Video (MP4)    │
│  (text+images)  │  (MP3 audio)     │  (MoviePy)      │
└─────────────────┴──────────────────┴─────────────────┘
    ↓
Downloads: HTML · MP3 · MP4
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| `gemini-2.0-flash-preview-image-generation` | Native interleaved text + image generation |
| Google GenAI SDK (`google-generativeai`) | Official SDK for Gemini API calls |
| Google Cloud Vertex AI | Model hosting and inference |
| Google Cloud Text-to-Speech | Neural2-F voice narration |
| Google Cloud Run | Serverless deployment |
| Streamlit | Interactive frontend |
| MoviePy + ffmpeg | Ken Burns cinematic video generation |
| Pillow + NumPy | Image processing for video frames |

---

## 🚀 Local Setup & Spin-Up

### Prerequisites

- Python 3.11+
- Google Cloud project with billing enabled
- Service account JSON key with the following APIs enabled:
  - Vertex AI API
  - Cloud Text-to-Speech API
  - Cloud Run API

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/storyweaver-ai.git
cd storyweaver-ai
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your service account key

Place your Google Cloud service account JSON file in the project root:

```
storyweaver-ai/
├── storyweaver_hackathon.py
├── requirements.txt
├── Dockerfile
├── your-service-account-key.json   ← add this
└── README.md
```

### 5. Update the config

In `storyweaver_hackathon.py`, update these lines:

```python
SERVICE_ACCOUNT_JSON = "your-service-account-key.json"  # your key filename
PROJECT_ID = "your-gcp-project-id"                       # your project ID
```

### 6. Run the app

```bash
streamlit run storyweaver_hackathon.py
```

Open your browser at **http://localhost:8501**

---

## ☁️ Deploy to Google Cloud Run

### 1. Authenticate with Google Cloud

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

### 2. Deploy

```bash
gcloud run deploy storyweaver-ai \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --timeout 300 \
  --project YOUR_PROJECT_ID
```

Deployment takes ~5 minutes. You'll get a live URL when it's done.

---

## 📋 Requirements

```
streamlit
requests
google-auth
google-cloud-texttospeech
google-generativeai
moviepy==1.0.3
pillow
numpy
```

---

## 🎯 Hackathon Requirements Met

| Requirement | Implementation |
|---|---|
| ✅ Gemini model | `gemini-2.0-flash-preview-image-generation` |
| ✅ Google GenAI SDK | `google-generativeai` — `client.models.generate_content()` |
| ✅ Google Cloud service | Vertex AI + Cloud Run + Cloud TTS |
| ✅ Interleaved output | `responseModalities: ["TEXT", "IMAGE"]` — single API call |
| ✅ Hosted on Google Cloud | Deployed on Cloud Run |

---

## 💡 Example Prompts

- *"A blind painter who sees the world through music creates a masterpiece that makes everyone who sees it hear colors"*
- *"A clockmaker who can freeze time falls in love with a woman who only exists in the last 5 minutes of every day"*
- *"A mermaid who collects forgotten memories from the ocean floor discovers a locket that shows her a life she never lived"*

---

## 📁 Project Structure

```
storyweaver-ai/
├── storyweaver_hackathon.py   # Main app
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container config for Cloud Run
└── README.md                   # This file
```

---

*Built for the Gemini Live Agent Challenge Hackathon · Powered by Google Cloud & Gemini 2.0 Flash*