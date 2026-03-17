import streamlit as st
import requests
import os
import json
from datetime import datetime

# --- CẤU HÌNH HỆ THỐNG ---
st.set_page_config(page_title="AI Video Factory v7.1", layout="wide")
N8N_WEBHOOK_URL = "http://34.126.175.249.nip.io:5678/webhook/process-file"
BASE_PATH = "/home/tranmanhduy0907/audio-factory"
INCOMING_DIR = os.path.join(BASE_PATH, "videos/incoming")
SAMPLES_DIR = os.path.join(BASE_PATH, "samples")

# Đảm bảo thư mục tồn tại
os.makedirs(INCOMING_DIR, exist_ok=True)
os.makedirs(SAMPLES_DIR, exist_ok=True)

# --- QUẢN LÝ TRẠNG THÁI (SESSION STATE) ---
if "step" not in st.session_state:
    st.session_state.step = 1
if "config" not in st.session_state:
    # Khởi tạo khung dữ liệu chuẩn ngay từ đầu
    st.session_state.config = {
        "video_type": "",
        "trend": {},
        "production": {"kol_image": "", "audio": "", "pitch": 0, "bpm_sync": False},
        "enhancement": {"loop": "No Loop", "nature": [], "ambient_vol": 0.3, "freq": "None"},
        "branding": {"type": "Text", "value": "TONY THƯ GIÃN", "position": "Bottom Right"}
    }

def next_step(): st.session_state.step += 1
def prev_step(): st.session_state.step -= 1

# --- GIAO DIỆN HEADER ---
st.title("🏭 AI Content Factory v7.1")
steps_labels = ["Trend Intelligence", "Video Type", "Production Engine", "Enhancement", "Branding", "Render & Export"]
st.progress((st.session_state.step - 1) / (len(steps_labels) - 1))
st.write(f"### Step {st.session_state.step}: {steps_labels[st.session_state.step-1]}")

# -----------------------------
# STEP 1 - TREND INTELLIGENCE
# -----------------------------
if st.session_state.step == 1:
    col1, col2 = st.columns(2)
    with col1:
        keyword = st.text_input("Keyword / Topic", placeholder="Thiền định, Nhạc Remix, AI Idol...")
        platform = st.multiselect("Platform Scan", ["TikTok Creative Center", "YouTube Trending"], default=["TikTok Creative Center"])
    with col2:
        st.info("AI sẽ phân tích: Viral Score, BPM, Tone màu và Phong cách video.")

    if st.button("🔎 Scan Trends"):
        st.metric("Viral Score", "89/100")
        st.session_state.config["trend"] = {"keyword": keyword, "platform": platform}
        st.success("Đã tìm thấy xu hướng! Nhấn Next để tiếp tục.")

    st.button("Next ➜", on_click=next_step)

# -----------------------------
# STEP 2 - VIDEO TYPE
# -----------------------------
elif st.session_state.step == 2:
    video_type = st.radio("Chọn loại luồng sản xuất:", 
                          ["2.1 Creative AI Video (Tạo từ Prompt)", "2.2 Video Sync Engine (AI Idol / Lip Sync)"])
    st.session_state.config["video_type"] = video_type
    
    c1, _, c2 = st.columns([1,2,1])
    c1.button("⬅ Back", on_click=prev_step)
    c2.button("Next ➜", on_click=next_step)

# -----------------------------
# STEP 3 - PRODUCTION ENGINE
# -----------------------------
elif st.session_state.step == 3:
    if "2.1" in st.session_state.config.get("video_type", ""):
        st.subheader("🎬 Creative Video Engine")
        model = st.selectbox("AI Model", ["Veo", "Runway Gen-3", "Kling", "Luma"])
        v_len = st.slider("Tổng thời lượng (s)", 10, 60, 30)
        s_len = st.selectbox("Thời lượng mỗi phân cảnh (s)", [4, 6, 8])
        scenes_count = int(v_len / s_len)
        st.info(f"Số phân cảnh cần thiết: {scenes_count}")
        
        uploaded_scenes = st.file_uploader("Upload các Scene đã tạo", accept_multiple_files=True, type=["mp4"])
        if uploaded_scenes:
            for file in uploaded_scenes:
                with open(os.path.join(INCOMING_DIR, file.name), "wb") as f:
                    f.write(file.getbuffer())
            st.session_state.config["scenes"] = [f.name for f in uploaded_scenes]
    else:
        st.subheader("🎤 AI Idol Lip Sync Engine")
        col1, col2 = st.columns(2)
        with col1:
            kol_img = st.file_uploader("Upload ảnh KOL", type=["png","jpg"])
            audio_in = st.file_uploader("Upload Audio bài hát", type=["mp3","wav"])
        with col2:
            pitch = st.slider("Pitch Shift", -12, 12, 0)
            bpm_sync = st.checkbox("BPM Match Sync")
        
        if kol_img and audio_in:
            with open(os.path.join(SAMPLES_DIR, kol_img.name), "wb") as f: f.write(kol_img.getbuffer())
            with open(os.path.join(INCOMING_DIR, audio_in.name), "wb") as f: f.write(audio_in.getbuffer())
            st.session_state.config["production"] = {
                "kol_image": kol_img.name, 
                "audio": audio_in.name, 
                "pitch": pitch, 
                "bpm_sync": bpm_sync
            }

    c1, _, c2 = st.columns([1,2,1])
    c1.button("⬅ Back", on_click=prev_step)
    c2.button("Next ➜", on_click=next_step)

# -----------------------------
# STEP 4 - ENHANCEMENT
# -----------------------------
elif st.session_state.step == 4:
    st.subheader("✨ Video Enhancement")
    loop = st.selectbox("Loop Duration", ["No Loop", "10 minutes", "30 minutes", "60 minutes"])
    nature = st.multiselect("Ambient Sounds", ["Rain", "Ocean", "Forest", "Wind", "Fireplace"])
    ambient_vol = st.slider("Âm lượng nhạc nền (%)", 0, 100, 30)
    freq = st.selectbox("Healing Frequency", ["None", "432Hz", "528Hz", "Theta 6Hz", "Alpha 10Hz"])
    
    st.session_state.config["enhancement"] = {
        "loop": loop, 
        "nature": nature, 
        "ambient_vol": ambient_vol / 100, 
        "freq": freq
    }
    
    c1, _, c2 = st.columns([1,2,1])
    c1.button("⬅ Back", on_click=prev_step)
    c2.button("Next ➜", on_click=next_step)

# -----------------------------
# STEP 5 - BRANDING
# -----------------------------
elif st.session_state.step == 5:
    st.subheader("🏷 Branding & Watermark")
    wm_type = st.radio("Loại Watermark", ["Text", "Logo"])
    wm_val = ""
    
    if wm_type == "Text":
        wm_val = st.text_input("Nội dung chữ", value="TONY THƯ GIÃN")
    else:
        logo_upload = st.file_uploader("Upload Logo PNG", type=["png"])
        if logo_upload:
            with open(os.path.join(SAMPLES_DIR, logo_upload.name), "wb") as f: f.write(logo_upload.getbuffer())
            wm_val = logo_upload.name

    pos = st.selectbox("Vị trí", ["Bottom Right", "Top Right", "Center"])
    st.session_state.config["branding"] = {"type": wm_type, "value": wm_val, "position": pos}

    c1, _, c2 = st.columns([1,2,1])
    c1.button("⬅ Back", on_click=prev_step)
    c2.button("Next ➜", on_click=next_step)

# -----------------------------
# STEP 6 - RENDER & EXPORT
# -----------------------------
elif st.session_state.step == 6:
    st.subheader("🚀 Render & Export")
    st.json(st.session_state.config)
    
    if st.button("🔥 START RENDER JOB", use_container_width=True):
        payload = {
            "timestamp": str(datetime.now()),
            "config": st.session_state.config,
            "user": "tranmanhduy0907"
        }
        try:
            r = requests.post(N8N_WEBHOOK_URL, json=payload)
            if r.status_code == 200:
                st.success("✅ Đã gửi lệnh sản xuất sang n8n! Vui lòng kiểm tra Telegram.")
                st.balloons()
            else: st.error(f"Lỗi n8n: {r.status_code}")
        except Exception as e: st.error(f"Lỗi kết nối: {e}")

    st.button("⬅ Back", on_click=prev_step)
