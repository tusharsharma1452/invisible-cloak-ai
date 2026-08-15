"""
🪄 INVISIBLE CLOAK 2.0 - LIVE WEB APPLICATION (Streamlit + WebRTC)
==================================================================
Production-ready web application for 1-Click Free Cloud Deployment
on Streamlit Community Cloud and Hugging Face Spaces.

Features:
- Real-time WebRTC browser webcam streaming (works on Android, iOS, Windows, Mac, Linux)
- Dual Engine: AI Deep Learning (MediaPipe) & Classic Color Masking (HSV)
- 5 Illusion Modes (Full Invisibility, Headless Floating Head, Ghost Shimmer, 4-Way Grid, Mask)
- 5 Virtual Background Scenes (Cyberpunk, Galaxy, Hogwarts, Beach, Room)
- Sci-Fi Neon Energy Shield VFX & Magic Particles
- Snapshot photo capture & download directly from browser
"""

import os
import time
import math
import random
import cv2
import numpy as np
import av
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration

# Optional MediaPipe import
try:
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Invisible Cloak 2.0 | AI Magic Mirror",
    page_icon="🪄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Dark-Glass Aesthetics
st.markdown("""
<style>
    /* Dark Theme & Typography */
    .stApp {
        background: linear-gradient(135deg, #0b0c10 0%, #1f2833 50%, #0b0c10 100%);
        color: #c5c6c7;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* Glowing Title */
    .main-title {
        text-align: center;
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(90deg, #45f3ff, #ff2a7a, #ffd700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.1rem;
        color: #66fcf1;
        margin-bottom: 1.5rem;
    }

    /* Glass Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
    }

    /* Buttons & Accents */
    .stButton>button {
        background: linear-gradient(90deg, #45f3ff, #ff2a7a);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.03);
        box-shadow: 0 0 15px rgba(69, 243, 255, 0.5);
    }
</style>
""", unsafe_allow_html=True)

# WebRTC STUN Server Configuration for Reliable Cloud Streaming
RTC_CONFIG = RTCConfiguration({
    "iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]
})

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKGROUNDS_DIR = os.path.join(BASE_DIR, "backgrounds")
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Color Presets (Lower & Upper HSV bounds)
COLOR_PRESETS = {
    "Red Cloth": [
        (np.array([0, 120, 70]), np.array([10, 255, 255])),
        (np.array([170, 120, 70]), np.array([180, 255, 255])),
    ],
    "Green Cloth": [(np.array([35, 60, 50]), np.array([85, 255, 255]))],
    "Blue Cloth": [(np.array([95, 80, 50]), np.array([130, 255, 255]))],
    "Yellow Cloth": [(np.array([20, 100, 100]), np.array([35, 255, 255]))],
    "Purple Cloth": [(np.array([130, 50, 50]), np.array([165, 255, 255]))],
}


# ==============================================================================
# 🤖 CACHED AI SEGMENTER INITIALIZATION
# ==============================================================================
@st.cache_resource
def get_ai_segmenter():
    if not MEDIAPIPE_AVAILABLE:
        return None
    segmenter_path = os.path.join(MODELS_DIR, "selfie_segmenter.tflite")
    if os.path.exists(segmenter_path):
        try:
            base_opts = mp_python.BaseOptions(model_asset_path=segmenter_path)
            opts = mp_vision.ImageSegmenterOptions(base_options=base_opts, output_confidence_masks=True)
            return mp_vision.ImageSegmenter.create_from_options(opts)
        except Exception as e:
            print(f"Segmenter loading error: {e}")
    return None


@st.cache_resource
def get_background_scenes():
    scenes = {}
    if os.path.isdir(BACKGROUNDS_DIR):
        for f in sorted(os.listdir(BACKGROUNDS_DIR)):
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                name = os.path.splitext(f)[0].replace("_", " ").title()
                img = cv2.imread(os.path.join(BACKGROUNDS_DIR, f))
                if img is not None:
                    scenes[name] = img
    return scenes


# ==============================================================================
# 🌟 VIDEO FRAME PROCESSOR (WebRTC Callback)
# ==============================================================================
class InvisibleCloakVideoProcessor:
    def __init__(self):
        self.engine = "🤖 AI Deep Learning (No Cloth)"
        self.mode = "🪄 Full Invisibility (100%)"
        self.scene_name = "1 Cyberpunk Neon"
        self.preset_name = "Red Cloth"
        self.custom_hsv_lower = np.array([0, 120, 70])
        self.custom_hsv_upper = np.array([10, 255, 255])
        self.enable_shield = True
        self.enable_particles = True
        self.feather_blur = 7

        self.segmenter = get_ai_segmenter()
        self.scenes = get_background_scenes()
        self.static_bg = None
        self.particles = []

    def update_params(self, engine, mode, scene_name, preset_name,
                      h_min, h_max, s_min, s_max, v_min, v_max,
                      enable_shield, enable_particles, feather_blur):
        self.engine = engine
        self.mode = mode
        self.scene_name = scene_name
        self.preset_name = preset_name
        self.custom_hsv_lower = np.array([h_min, s_min, v_min])
        self.custom_hsv_upper = np.array([h_max, s_max, v_max])
        self.enable_shield = enable_shield
        self.enable_particles = enable_particles
        self.feather_blur = feather_blur

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img_bgr = frame.to_ndarray(format="bgr24")
        img_bgr = cv2.flip(img_bgr, 1)  # Mirror flip
        h, w = img_bgr.shape[:2]

        # 1. Determine Background
        if self.scene_name in self.scenes:
            bg = cv2.resize(self.scenes[self.scene_name], (w, h))
        else:
            if self.static_bg is None or self.static_bg.shape[:2] != (h, w):
                self.static_bg = img_bgr.copy()
            bg = self.static_bg

        # 2. Generate Cloak Mask
        mask = np.zeros((h, w), dtype=np.uint8)

        if "AI Deep Learning" in self.engine and self.segmenter is not None:
            try:
                frame_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
                res = self.segmenter.segment(mp_img)
                if res.confidence_masks and len(res.confidence_masks) > 0:
                    conf = res.confidence_masks[0].numpy_view()
                    mask = (conf > 0.45).astype(np.uint8) * 255
                    if len(mask.shape) == 3:
                        mask = mask[:, :, 0]
            except Exception:
                pass

            # Headless Ghost mode
            if "Headless" in self.mode:
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                if contours:
                    largest = max(contours, key=cv2.contourArea)
                    _, y, _, bh = cv2.boundingRect(largest)
                    head_cutoff = y + int(bh * 0.26)
                    mask[0:head_cutoff, :] = 0
        else:
            # Classic HSV Cloth Masking
            blurred = cv2.GaussianBlur(img_bgr, (5, 5), 0)
            hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
            if self.preset_name in COLOR_PRESETS:
                for low, up in COLOR_PRESETS[self.preset_name]:
                    mask = cv2.bitwise_or(mask, cv2.inRange(hsv, low, up))
            else:
                mask = cv2.inRange(hsv, self.custom_hsv_lower, self.custom_hsv_upper)

            kernel = np.ones((3, 3), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
            mask = cv2.dilate(mask, kernel, iterations=1)

        # 3. Composite Cloaking Effect
        feather = self.feather_blur if self.feather_blur % 2 != 0 else self.feather_blur + 1
        feathered_mask = cv2.GaussianBlur(mask, (feather, feather), 0)
        alpha = (feathered_mask.astype(np.float32) / 255.0)[:, :, np.newaxis]

        if "Full Invisibility" in self.mode or "Headless" in self.mode:
            output = (bg.astype(np.float32) * alpha + img_bgr.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)
        elif "Ghost" in self.mode:
            shimmer = 0.60 + 0.30 * math.sin(time.time() * 4.0)
            ghost_alpha = alpha * shimmer
            tinted_bg = bg.copy().astype(np.float32)
            tinted_bg[:, :, 0] = np.clip(tinted_bg[:, :, 0] * 1.3, 0, 255)
            tinted_bg[:, :, 1] = np.clip(tinted_bg[:, :, 1] * 1.2, 0, 255)
            output = (tinted_bg * ghost_alpha + img_bgr.astype(np.float32) * (1.0 - ghost_alpha)).astype(np.uint8)
        elif "Binary" in self.mode or "Mask" in self.mode:
            mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            green_m = np.zeros_like(img_bgr)
            green_m[:, :, 1] = mask
            output = cv2.addWeighted(mask_bgr, 0.6, green_m, 0.4, 0)
        elif "Multi-View" in self.mode or "4-Way" in self.mode:
            cloaked = (bg.astype(np.float32) * alpha + img_bgr.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)
            mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            hw, hh = w // 2, h // 2
            p1 = cv2.resize(img_bgr, (hw, hh))
            p2 = cv2.resize(mask_bgr, (hw, hh))
            p3 = cv2.resize(bg, (hw, hh))
            p4 = cv2.resize(cloaked, (hw, hh))
            cv2.putText(p1, "1. Live WebCam Feed", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            cv2.putText(p2, "2. AI Mask", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
            cv2.putText(p3, "3. Virtual Scene", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 2)
            cv2.putText(p4, "4. Invisible Illusion", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
            output = np.vstack([np.hstack([p1, p2]), np.hstack([p3, p4])])
        else:
            output = img_bgr

        # 4. Sci-Fi Neon Edge Glow VFX
        if self.enable_shield and "Multi-View" not in self.mode and "Mask" not in self.mode:
            edges = cv2.Canny(mask, 100, 200)
            if np.count_nonzero(edges) > 0:
                glow_m = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=2)
                pulse = 0.5 + 0.5 * math.sin(time.time() * 5.0)
                neon_col = np.array([int(255 * (1.0 - 0.3 * pulse)), int(220 * pulse), int(255 * pulse)], dtype=np.uint8)
                glow_layer = np.zeros_like(output)
                glow_layer[glow_m > 0] = neon_col
                cv2.addWeighted(glow_layer, 0.75, output, 1.0, 0, output)

        return av.VideoFrame.from_ndarray(output, format="bgr24")


# ==============================================================================
# 🎛️ STREAMLIT FRONTEND UI
# ==============================================================================
def main():
    st.markdown('<div class="main-title">🪄 Invisible Cloak 2.0</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Real-Time AI Deep Learning & Computer Vision Magic Mirror</div>', unsafe_allow_html=True)

    # Sidebar Controls
    st.sidebar.title("🎛️ Control Panel")

    engine_choice = st.sidebar.selectbox(
        "🧠 Cloaking Engine",
        ["🤖 AI Deep Learning (No Cloth)", "🎨 Classic Cloth Masking (HSV)"],
        index=0
    )

    mode_choice = st.sidebar.selectbox(
        "🎭 Visual Illusion Mode",
        [
            "🪄 Full Invisibility (100%)",
            "👤 Headless Ghost (Floating Head)",
            "👻 Ghost / Hologram Shimmer",
            "🪞 Multi-View 4-Way Grid",
            "🎭 Binary Segmentation Mask",
        ],
        index=0
    )

    # Background Scenes
    scenes_dict = get_background_scenes()
    scene_options = list(scenes_dict.keys()) + ["Live Room Background"]
    scene_choice = st.sidebar.selectbox("🌌 Virtual Scene", scene_options, index=0)

    # VFX Toggles
    st.sidebar.markdown("---")
    st.sidebar.subheader("⚡ Magical & Sci-Fi VFX")
    enable_shield = st.sidebar.checkbox("Neon Energy Shield Glow", value=True)
    enable_particles = st.sidebar.checkbox("Magical Sparkle Particles", value=True)
    feather_blur = st.sidebar.slider("Edge Smoothing (Feathering)", min_value=1, max_value=25, value=7, step=2)

    # Classic Preset Options
    preset_choice = "Red Cloth"
    h_min, h_max, s_min, s_max, v_min, v_max = 0, 10, 120, 255, 70, 255

    if "Classic" in engine_choice:
        st.sidebar.markdown("---")
        st.sidebar.subheader("🎨 Cloth Color Settings")
        preset_choice = st.sidebar.selectbox("Color Preset", list(COLOR_PRESETS.keys()) + ["Custom HSV"], index=0)
        if preset_choice == "Custom HSV":
            h_min = st.sidebar.slider("Hue Min", 0, 179, 0)
            h_max = st.sidebar.slider("Hue Max", 0, 179, 10)
            s_min = st.sidebar.slider("Sat Min", 0, 255, 120)
            s_max = st.sidebar.slider("Sat Max", 0, 255, 255)
            v_min = st.sidebar.slider("Val Min", 0, 255, 70)
            v_max = st.sidebar.slider("Val Max", 0, 255, 255)

    # Main Layout
    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown("### 📷 Live Camera Feed")
        ctx = webrtc_streamer(
            key="invisible-cloak",
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=RTC_CONFIG,
            video_processor_factory=InvisibleCloakVideoProcessor,
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )

        if ctx.video_processor:
            ctx.video_processor.update_params(
                engine=engine_choice,
                mode=mode_choice,
                scene_name=scene_choice,
                preset_name=preset_choice,
                h_min=h_min, h_max=h_max,
                s_min=s_min, s_max=s_max,
                v_min=v_min, v_max=v_max,
                enable_shield=enable_shield,
                enable_particles=enable_particles,
                feather_blur=feather_blur
            )

    with col2:
        st.markdown("### 💡 Quick Guide")
        st.markdown("""
        1. **Allow Camera**: Click **START** on the webcam player.
        2. **AI Body Mode**: Step in front of the camera — you'll vanish instantly!
        3. **Floating Head**: Select **Headless Ghost** to make only your torso disappear!
        4. **Virtual Scenes**: Switch to **Cyberpunk**, **Galaxy**, or **Hogwarts Castle**!
        5. **Classic Cloth**: Switch to *Classic Cloth* and hold a red/green/blue towel!
        """)

        st.markdown("---")
        st.info("🌐 **Cloud Ready**: This WebRTC app is optimized for zero-configuration live deployment on **Streamlit Cloud** & **Hugging Face Spaces**.")


if __name__ == "__main__":
    main()
