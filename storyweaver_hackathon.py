import streamlit as st
import requests
import base64
import uuid
import json
import re
import time
import tempfile
import os
import numpy as np
from io import BytesIO
from PIL import Image
from google.oauth2 import service_account
from google.auth.transport.requests import Request

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="StoryWeaver AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0a0a0f;
    color: #e8e0d5;
}
.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #12101a 50%, #0d0d12 100%);
}
h1, h2, h3 { font-family: 'Playfair Display', serif !important; }
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 3.8rem;
    font-weight: 700;
    text-align: center;
    background: linear-gradient(135deg, #d4af7a 0%, #f0d5a0 40%, #c9a96e 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.02em;
    margin-bottom: 0.2rem;
    line-height: 1.1;
}
.hero-subtitle {
    text-align: center;
    color: #8a8070;
    font-size: 1.05rem;
    font-weight: 300;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 2.5rem;
}
.stTextArea textarea {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(212,175,122,0.25) !important;
    border-radius: 12px !important;
    color: #e8e0d5 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 1rem !important;
}
.stButton > button {
    background: linear-gradient(135deg, #d4af7a, #c9a96e) !important;
    color: #0a0a0f !important;
    border: none !important;
    border-radius: 50px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 1rem !important;
    padding: 0.7rem 2.5rem !important;
    letter-spacing: 0.05em !important;
    cursor: pointer !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(212,175,122,0.35) !important;
}
.stDownloadButton > button {
    background: transparent !important;
    border: 1px solid rgba(212,175,122,0.5) !important;
    color: #d4af7a !important;
    border-radius: 50px !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 0.6rem 2rem !important;
}
.golden-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(212,175,122,0.4), transparent);
    margin: 2rem 0;
}
.stTextArea label {
    color: #8a8070 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}
.interleaved-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(212,175,122,0.15), rgba(212,175,122,0.05));
    border: 1px solid rgba(212,175,122,0.3);
    border-radius: 50px;
    padding: 0.3rem 1rem;
    font-size: 0.75rem;
    color: #d4af7a;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# CONFIG
# -----------------------------
SERVICE_ACCOUNT_JSON = "/Users/vishakha/Desktop/storyweaver-ai/storyweaver-hackathon-490400-23216edf32b7.json"
PROJECT_ID = "storyweaver-hackathon-490400"
LOCATION = "us-central1"
INTERLEAVED_MODEL = "gemini-2.0-flash-preview-image-generation"

# -----------------------------
# AUTH
# -----------------------------
@st.cache_resource
def get_credentials():
    return service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_JSON,
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )

def get_fresh_token():
    creds = get_credentials()
    creds.refresh(Request())
    return creds.token

# -----------------------------
# GEMINI INTERLEAVED
# -----------------------------
def call_gemini_interleaved(prompt):
    token = get_fresh_token()
    url = (
        f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT_ID}"
        f"/locations/{LOCATION}/publishers/google/models/{INTERLEAVED_MODEL}:generateContent"
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    system_instruction = """You are a world-class creative director and visual storyteller.
You think cinematically — weaving narration and imagery together in a single fluid stream.
When telling a story, you naturally interleave your written scenes with generated illustrations,
just like a premium illustrated storybook."""

    story_prompt = f"""Create a beautiful 5-scene illustrated story based on: "{prompt}"

For EACH scene, do this in order:
1. Write a scene header like: ## Scene 1: [Title]
2. Write 3-4 sentences of vivid, poetic narration
3. Generate an illustration for that scene (inline image)
4. Write a one-line narrator's note in italics

Make the story emotional, cinematic, and visually stunning.
Story theme: {prompt}"""

    data = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": story_prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "maxOutputTokens": 8192,
            "responseModalities": ["TEXT", "IMAGE"],
        }
    }

    r = requests.post(url, headers=headers, json=data, timeout=120)
    if r.status_code != 200:
        st.error(f"Interleaved API Error {r.status_code}: {r.text[:500]}")
        return None
    return r.json()

# -----------------------------
# PARSE INTERLEAVED RESPONSE
# -----------------------------
def parse_interleaved_response(response):
    parts = []
    try:
        candidates = response.get("candidates", [])
        if not candidates:
            return parts
        content_parts = candidates[0].get("content", {}).get("parts", [])
        for part in content_parts:
            if "text" in part and part["text"].strip():
                parts.append({"type": "text", "content": part["text"]})
            elif "inlineData" in part:
                img_bytes = base64.b64decode(part["inlineData"]["data"])
                parts.append({"type": "image", "content": img_bytes})
    except Exception as e:
        st.error(f"Failed to parse interleaved response: {e}")
    return parts

# -----------------------------
# TEXT TO SPEECH
# -----------------------------
def synthesize_speech(text):
    try:
        token = get_fresh_token()
        url = "https://texttospeech.googleapis.com/v1/text:synthesize"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        clean_text = re.sub(r'[#*_`]', '', text).strip()
        clean_text = re.sub(r'\n+', ' ', clean_text).strip()
        if not clean_text:
            return None

        data = {
            "input": {"text": clean_text[:4500]},
            "voice": {
                "languageCode": "en-US",
                "name": "en-US-Neural2-F",
                "ssmlGender": "FEMALE"
            },
            "audioConfig": {
                "audioEncoding": "MP3",
                "speakingRate": 0.93,
                "pitch": 0.0
            }
        }
        r = requests.post(url, headers=headers, json=data, timeout=30)
        if r.status_code == 200:
            audio_bytes = base64.b64decode(r.json()["audioContent"])
            print(f"✅ TTS SUCCESS — {len(audio_bytes)} bytes")
            return audio_bytes
        else:
            st.error(f"TTS Error {r.status_code}: {r.text[:300]}")
            return None
    except Exception as e:
        st.error(f"TTS Exception: {e}")
        return None

# -----------------------------
# VIDEO GENERATION — Ken Burns Effect
# -----------------------------
def generate_ken_burns_video(image_bytes_list, audio_bytes, output_path):
    """
    Creates a cinematic Ken Burns (slow zoom/pan) video from images + audio narration.
    Each image gets equal screen time across the full audio duration.
    """
    try:
        from moviepy.editor import (
            ImageClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip
        )
        from moviepy.video.fx.all import fadein, fadeout

        if not image_bytes_list:
            return None

        # Save audio to temp file
        audio_path = None
        if audio_bytes:
            audio_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            audio_tmp.write(audio_bytes)
            audio_tmp.close()
            audio_path = audio_tmp.name

        # Calculate duration per image
        total_duration = 60  # default fallback
        if audio_path:
            try:
                audio_clip = AudioFileClip(audio_path)
                total_duration = audio_clip.duration
                audio_clip.close()
            except:
                pass

        duration_per_image = total_duration / len(image_bytes_list)

        # Video dimensions
        W, H = 1280, 720

        clips = []
        for i, img_bytes in enumerate(image_bytes_list):
            try:
                # Load and resize image
                img = Image.open(BytesIO(img_bytes)).convert("RGB")

                # Make image slightly larger for zoom effect (120% of target)
                zoom_w = int(W * 1.2)
                zoom_h = int(H * 1.2)
                img = img.resize((zoom_w, zoom_h), Image.LANCZOS)
                img_array = np.array(img)

                # Ken Burns: alternate between zoom-in and zoom-out
                fps = 24
                n_frames = int(duration_per_image * fps)

                def make_frame(t):
                    progress = t / duration_per_image  # 0 to 1

                    if i % 2 == 0:
                        # Zoom in: start at full zoom, end closer to center
                        scale = 1.0 + 0.15 * progress
                        # Pan slightly right
                        pan_x = int(0.05 * W * progress)
                        pan_y = int(0.03 * H * progress)
                    else:
                        # Zoom out + pan left
                        scale = 1.15 - 0.15 * progress
                        pan_x = int(0.05 * W * (1 - progress))
                        pan_y = int(0.03 * H * (1 - progress))

                    # Crop region for zoom
                    crop_w = int(W / scale)
                    crop_h = int(H / scale)

                    # Center crop with pan offset
                    x_start = (zoom_w - crop_w) // 2 + pan_x
                    y_start = (zoom_h - crop_h) // 2 + pan_y

                    # Clamp to valid range
                    x_start = max(0, min(x_start, zoom_w - crop_w))
                    y_start = max(0, min(y_start, zoom_h - crop_h))

                    cropped = img_array[y_start:y_start+crop_h, x_start:x_start+crop_w]
                    resized = np.array(
                        Image.fromarray(cropped).resize((W, H), Image.LANCZOS)
                    )
                    return resized

                clip = ImageClip(make_frame, duration=duration_per_image, ismask=False)
                clip = clip.set_fps(fps)

                # Add fade in/out
                if duration_per_image > 2:
                    clip = fadein(clip, 0.5)
                    clip = fadeout(clip, 0.5)

                clips.append(clip)

            except Exception as e:
                print(f"Error processing image {i}: {e}")
                # Fallback: static image
                img = Image.open(BytesIO(img_bytes)).convert("RGB").resize((W, H), Image.LANCZOS)
                clip = ImageClip(np.array(img), duration=duration_per_image)
                clips.append(clip)

        if not clips:
            return None

        # Concatenate all clips
        final_video = concatenate_videoclips(clips, method="compose")

        # Add audio
        if audio_path:
            try:
                audio_clip = AudioFileClip(audio_path)
                # Trim audio to video length if needed
                if audio_clip.duration > final_video.duration:
                    audio_clip = audio_clip.subclip(0, final_video.duration)
                final_video = final_video.set_audio(audio_clip)
            except Exception as e:
                print(f"Audio attachment failed: {e}")

        # Write video
        final_video.write_videofile(
            output_path,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            verbose=False,
            logger=None
        )

        # Cleanup
        if audio_path and os.path.exists(audio_path):
            os.unlink(audio_path)

        return output_path

    except Exception as e:
        st.error(f"Video generation failed: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None

# -----------------------------
# BUILD DOWNLOADABLE HTML
# -----------------------------
def build_download_html(interleaved_parts, all_text, audio_b64):
    content_html = ""
    for part in interleaved_parts:
        if part["type"] == "text":
            text = part["content"]
            text = re.sub(r'## (.*)', r'<h2>\1</h2>', text)
            text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
            text = text.replace('\n', '<br>')
            content_html += f'<div class="text-block">{text}</div>'
        elif part["type"] == "image":
            b64 = base64.b64encode(part["content"]).decode()
            content_html += f'<img src="data:image/png;base64,{b64}" style="width:100%;border-radius:12px;margin:1.5rem 0;box-shadow:0 8px 32px rgba(0,0,0,0.5);" />'

    audio_tag = ""
    if audio_b64:
        audio_tag = f'''<div class="audio-block">
            <p style="color:#d4af7a;font-size:0.85rem;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:0.5rem">🎙️ Full Story Narration</p>
            <audio controls style="width:100%"><source src="data:audio/mp3;base64,{audio_b64}" type="audio/mpeg"></audio>
        </div>'''

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>StoryWeaver AI</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=DM+Sans:wght@300;400&display=swap" rel="stylesheet">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ background:#0a0a0f; color:#e8e0d5; font-family:'DM Sans',sans-serif; max-width:860px; margin:0 auto; padding:3rem 2rem; }}
h1 {{ font-family:'Playfair Display',serif; font-size:2.8rem; background:linear-gradient(135deg,#d4af7a,#f0d5a0); -webkit-background-clip:text; -webkit-text-fill-color:transparent; text-align:center; margin-bottom:0.5rem; }}
h2 {{ font-family:'Playfair Display',serif; font-size:1.4rem; color:#d4af7a; font-style:italic; margin:2rem 0 0.8rem; }}
.text-block {{ color:#b8b0a5; line-height:1.9; font-weight:300; margin-bottom:1rem; }}
em {{ color:#e8d5b0; font-style:italic; }}
.badge {{ text-align:center; color:#8a8070; font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; margin-bottom:2rem; }}
.audio-block {{ background:rgba(212,175,122,0.05); border:1px solid rgba(212,175,122,0.2); border-radius:12px; padding:1.2rem; margin:2rem 0; }}
footer {{ text-align:center; color:#4a4040; margin-top:4rem; font-size:0.8rem; }}
</style>
</head>
<body>
<h1>✨ StoryWeaver AI</h1>
<p class="badge">✦ Gemini 2.0 Flash Native Interleaved Output · Google Cloud Vertex AI</p>
{audio_tag}
{content_html}
<footer>✨ Created with StoryWeaver AI — Powered by Gemini 2.0 Flash & Google Cloud</footer>
</body>
</html>"""

# =============================
# MAIN UI
# =============================
st.markdown('<h1 class="hero-title">✨ StoryWeaver AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-subtitle">Multimodal Storytelling · Text · Images · Audio · Video · Google Cloud</p>', unsafe_allow_html=True)

col_b1, col_b2, col_b3 = st.columns([1, 2, 1])
with col_b2:
    st.markdown(
        '<div style="text-align:center"><span class="interleaved-badge">✦ Gemini 2.0 Flash Native Interleaved Text + Image Output</span></div>',
        unsafe_allow_html=True
    )

col1, col2, col3 = st.columns([1, 3, 1])
with col2:
    prompt = st.text_area(
        "Your Story Idea",
        placeholder="e.g. A mermaid who collects forgotten memories discovers a locket that shows her a life she never lived...",
        height=110
    )
    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    with col_btn2:
        generate = st.button("✦ Weave My Story", use_container_width=True)

if generate:
    if not prompt.strip():
        st.warning("Please enter a story idea to begin.")
        st.stop()

    st.markdown('<div class="golden-divider"></div>', unsafe_allow_html=True)

    with st.status("🎬 Gemini is weaving your story...", expanded=True) as status:

        # STEP 1: Gemini interleaved
        st.write("🎭 Calling Gemini 2.0 Flash — generating text + images in one stream...")
        response = call_gemini_interleaved(prompt)
        if not response:
            status.update(label="Generation failed", state="error")
            st.stop()

        # STEP 2: Parse
        st.write("🔀 Parsing interleaved text + image stream...")
        interleaved_parts = parse_interleaved_response(response)
        text_parts = [p for p in interleaved_parts if p["type"] == "text"]
        image_parts = [p for p in interleaved_parts if p["type"] == "image"]
        st.write(f"✅ Received {len(text_parts)} text blocks + {len(image_parts)} inline images from Gemini")

        # STEP 3: TTS
        st.write("🎙️ Synthesizing full story narration...")
        all_text = " ".join([p["content"] for p in text_parts])
        audio_bytes = synthesize_speech(all_text)
        audio_b64 = base64.b64encode(audio_bytes).decode() if audio_bytes else None
        st.write("✅ Narration ready!" if audio_bytes else "⚠️ Narration unavailable")

        # STEP 4: Video
        video_path = None
        if image_parts:
            st.write("🎬 Generating cinematic Ken Burns video...")
            image_bytes_list = [p["content"] for p in image_parts]
            tmp_video = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
            tmp_video.close()
            video_path = generate_ken_burns_video(image_bytes_list, audio_bytes, tmp_video.name)
            if video_path:
                st.write("✅ Cinematic video ready!")
            else:
                st.write("⚠️ Video generation failed")

        status.update(label="✨ Your story is ready!", state="complete", expanded=False)

    # RENDER STORY
    st.markdown(
        '<h2 style="font-family:\'Playfair Display\',serif;font-size:2.2rem;'
        'background:linear-gradient(135deg,#d4af7a,#f0d5a0);-webkit-background-clip:text;'
        '-webkit-text-fill-color:transparent;text-align:center;margin:2rem 0 0.5rem">Your Story</h2>',
        unsafe_allow_html=True
    )

    # ---- VIDEO PLAYER — shown prominently at top ----
    if video_path and os.path.exists(video_path):
        st.markdown("### 🎬 Cinematic Story Video")
        with open(video_path, "rb") as f:
            video_bytes = f.read()
        st.video(video_bytes)
        st.markdown('<div class="golden-divider"></div>', unsafe_allow_html=True)

    # ---- AUDIO ----
    if audio_bytes:
        st.markdown("### 🎙️ Full Story Narration")
        st.audio(audio_bytes, format="audio/mpeg")
        st.markdown('<div class="golden-divider"></div>', unsafe_allow_html=True)

    # ---- INTERLEAVED TEXT + IMAGES ----
    st.markdown("### 📖 Illustrated Story")
    for part in interleaved_parts:
        if part["type"] == "text":
            text = part["content"]
            text = re.sub(r'## Scene (\d+):(.*)', r'**— Scene \1:\2 —**', text)
            st.markdown(
                f'<div style="color:#c8c0b5;line-height:1.9;font-size:1.05rem;'
                f'font-weight:300;margin:0.8rem 0">{text}</div>',
                unsafe_allow_html=True
            )
        elif part["type"] == "image":
            st.image(part["content"], width='stretch')
            st.markdown('<div style="height:0.5rem"></div>', unsafe_allow_html=True)

    st.markdown('<div class="golden-divider"></div>', unsafe_allow_html=True)

    # ---- DOWNLOADS ----
    st.markdown("### 📥 Download Your Story")
    col_d1, col_d2, col_d3 = st.columns([1, 1, 1])

    with col_d1:
        html_output = build_download_html(interleaved_parts, all_text, audio_b64)
        st.download_button(
            label="⬇️ Download Story (HTML)",
            data=html_output.encode("utf-8"),
            file_name=f"storyweaver_{uuid.uuid4().hex[:6]}.html",
            mime="text/html",
            use_container_width=True
        )

    with col_d2:
        if audio_bytes:
            st.download_button(
                label="⬇️ Download Narration (MP3)",
                data=audio_bytes,
                file_name=f"narration_{uuid.uuid4().hex[:6]}.mp3",
                mime="audio/mpeg",
                use_container_width=True
            )

    with col_d3:
        if video_path and os.path.exists(video_path):
            with open(video_path, "rb") as f:
                video_bytes_dl = f.read()
            st.download_button(
                label="⬇️ Download Video (MP4)",
                data=video_bytes_dl,
                file_name=f"storyweaver_{uuid.uuid4().hex[:6]}.mp4",
                mime="video/mp4",
                use_container_width=True
            )
            # Cleanup temp video
            try:
                os.unlink(video_path)
            except:
                pass

    # TECH BADGE
    st.markdown('<div class="golden-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center;color:#6a6060;font-size:0.78rem;letter-spacing:0.05em;line-height:2">
    ✦ Gemini 2.0 Flash Preview Image Generation &nbsp;·&nbsp; Native Interleaved Text + Image Output<br>
    Google Cloud Vertex AI &nbsp;·&nbsp; Cloud Text-to-Speech Neural2-F &nbsp;·&nbsp; Ken Burns Cinematic Video
    </div>
    """, unsafe_allow_html=True)