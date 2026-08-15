"""
🪄 INVISIBLE CLOAK 2.0 (AI & VFX EDITION)
=========================================
A Next-Generation Computer Vision & Deep Learning Application.

Dual Engine Architecture:
  1. 🤖 AI Deep Learning Engine (MediaPipe Neural Network):
     - No cloth needed! Segments the human body in real-time.
     - Full Invisibility, Headless Ghost (Floating Head), and Ghost Shimmer.
  2. 🎨 Classic Computer Vision Engine (HSV Color Masking):
     - Color presets (Red, Green, Blue, Yellow, Purple) + Click-to-Sample Eyedropper.

Features:
  • 🖱️ Interactive On-Screen Clickable Buttons (Mouse-controlled GUI)
  • 🖐️ AI Hand Gesture Wizard Spells (Gesture Recognition)
  • ⚡ Sci-Fi Neon Energy Shield outline around cloak boundaries
  • ✨ Magical Floating Sparkle Particle System
  • 🏰 Virtual Scenic Backgrounds (Cyberpunk, Galaxy, Hogwarts, Beach, Live Room)
  • 📸 High-Res Snapshot (`s`) & 🎥 Video Recording (`r`)

Author: Antigravity
"""

import os
import time
import math
import sys
import random
from datetime import datetime
import cv2
import numpy as np

# Optional MediaPipe import for Deep Learning Segmentation & Gesture Recognition
try:
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

# Paths & Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT_DIR = os.path.join(BASE_DIR, "snapshots")
RECORDING_DIR = os.path.join(BASE_DIR, "recordings")
BACKGROUNDS_DIR = os.path.join(BASE_DIR, "backgrounds")
MODELS_DIR = os.path.join(BASE_DIR, "models")

os.makedirs(SNAPSHOT_DIR, exist_ok=True)
os.makedirs(RECORDING_DIR, exist_ok=True)
os.makedirs(BACKGROUNDS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Window Names
MAIN_WINDOW = "🪄 Invisible Cloak 2.0 (AI & VFX Edition)"

# Engines
ENGINE_AI_DEEP_LEARNING = 0
ENGINE_CLASSIC_CLOTH = 1

ENGINE_NAMES = {
    ENGINE_AI_DEEP_LEARNING: "AI Body (No Cloth)",
    ENGINE_CLASSIC_CLOTH: "Classic Cloth",
}

# Illusion Modes
MODE_INVISIBILITY = 0
MODE_HEADLESS = 1
MODE_GHOST = 2
MODE_MULTIVIEW = 3
MODE_MASK = 4

MODE_NAMES = {
    MODE_INVISIBILITY: "Full Invisibility (100%)",
    MODE_HEADLESS: "Headless Ghost (Floating Head)",
    MODE_GHOST: "Ghost / Hologram Shimmer",
    MODE_MULTIVIEW: "Multi-View 4-Way Grid",
    MODE_MASK: "Binary Segmentation Mask",
}

# Classic Color Presets
COLOR_PRESETS = {
    "1": {
        "name": "Red Cloth",
        "ranges": [
            (np.array([0, 120, 70]), np.array([10, 255, 255])),
            (np.array([170, 120, 70]), np.array([180, 255, 255])),
        ],
    },
    "2": {
        "name": "Green Cloth",
        "ranges": [(np.array([35, 60, 50]), np.array([85, 255, 255]))],
    },
    "3": {
        "name": "Blue Cloth",
        "ranges": [(np.array([95, 80, 50]), np.array([130, 255, 255]))],
    },
    "4": {
        "name": "Yellow Cloth",
        "ranges": [(np.array([20, 100, 100]), np.array([35, 255, 255]))],
    },
    "5": {
        "name": "Purple Cloth",
        "ranges": [(np.array([130, 50, 50]), np.array([165, 255, 255]))],
    },
    "6": {
        "name": "Custom Eyedropper",
        "ranges": [(np.array([0, 100, 70]), np.array([15, 255, 255]))],
    },
}

# Global State - Start with Virtual Background #1 so effect is IMMEDIATELY VISIBLE!
current_engine = ENGINE_AI_DEEP_LEARNING if MEDIAPIPE_AVAILABLE else ENGINE_CLASSIC_CLOTH
current_mode = MODE_INVISIBILITY
current_preset_key = "1"
custom_hsv_ranges = [(np.array([0, 100, 70]), np.array([15, 255, 255]))]

# VFX Toggles
enable_neon_shield = True
enable_magic_particles = True
enable_gestures = True
cloak_active = True

show_hud = True
toast_message = "✨ Invisible Cloak 2.0 Ready! Move around to see magic."
toast_expiry = time.time() + 5.0
mouse_feed_frame = None

# Background Management - Default to Cyberpunk Scene (Index 1) so it works instantly!
virtual_background_index = 1
virtual_background_list = ["Live Room Background"]
loaded_background_cache = {}

# Gesture Cooldown & State
last_gesture_trigger_time = 0
GESTURE_COOLDOWN = 1.2
last_detected_gesture_name = "None"
last_spell_name = "Waiting for Spells..."

# Interactive On-Screen Clickable Buttons list: [(x1, y1, x2, y2, label, action_id), ...]
ui_buttons = []


# ==============================================================================
# 🌟 MAGICAL PARTICLE SYSTEM
# ==============================================================================
class MagicParticle:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-2.5, -0.5)
        self.radius = random.uniform(2.0, 4.5)
        self.life = 1.0
        self.decay = random.uniform(0.02, 0.05)
        colors = [
            (255, 220, 0),    # Cyan
            (0, 230, 255),    # Yellow/Gold
            (255, 100, 240),  # Pink/Magenta
            (100, 255, 150),  # Emerald
        ]
        self.color = random.choice(colors)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= self.decay
        self.radius = max(0.5, self.radius * 0.96)
        return self.life > 0

    def draw(self, image):
        if self.life > 0:
            alpha = max(0.0, min(1.0, self.life))
            overlay = image.copy()
            pt = (int(self.x), int(self.y))
            r = int(self.radius)
            if 0 <= pt[0] < image.shape[1] and 0 <= pt[1] < image.shape[0]:
                cv2.circle(overlay, pt, r, self.color, -1)
                cv2.addWeighted(overlay, alpha * 0.7, image, 1.0 - alpha * 0.7, 0, image)


particles_list = []


def update_and_draw_particles(image, mask):
    global particles_list
    if not enable_magic_particles or mask is None:
        return

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contours:
        if cv2.contourArea(cnt) > 800:
            if len(cnt) > 5 and len(particles_list) < 60:
                for _ in range(2):
                    rand_idx = random.randint(0, len(cnt) - 1)
                    pt = cnt[rand_idx][0]
                    particles_list.append(MagicParticle(pt[0], pt[1]))

    particles_list = [p for p in particles_list if p.update()]
    for p in particles_list:
        p.draw(image)


# ==============================================================================
# 🤖 MEDIAPIPE AI SEGMENTATION & GESTURE RECOGNITION
# ==============================================================================
ai_segmenter = None
ai_gesture_recognizer = None


def init_mediapipe_models():
    global ai_segmenter, ai_gesture_recognizer
    if not MEDIAPIPE_AVAILABLE:
        print("⚠️ MediaPipe not installed. Running Classic OpenCV mode.")
        return

    # 1. Initialize Selfie Segmenter with output_confidence_masks=True
    segmenter_path = os.path.join(MODELS_DIR, "selfie_segmenter.tflite")
    if os.path.exists(segmenter_path):
        try:
            base_opts = mp_python.BaseOptions(model_asset_path=segmenter_path)
            opts = mp_vision.ImageSegmenterOptions(base_options=base_opts, output_confidence_masks=True)
            ai_segmenter = mp_vision.ImageSegmenter.create_from_options(opts)
            print("✅ MediaPipe AI Selfie Segmenter initialized successfully.")
        except Exception as e:
            print(f"⚠️ Could not init Segmenter: {e}")

    # 2. Initialize Gesture Recognizer
    gesture_path = os.path.join(MODELS_DIR, "gesture_recognizer.task")
    if os.path.exists(gesture_path):
        try:
            base_opts_g = mp_python.BaseOptions(model_asset_path=gesture_path)
            opts_g = mp_vision.GestureRecognizerOptions(base_options=base_opts_g)
            ai_gesture_recognizer = mp_vision.GestureRecognizer.create_from_options(opts_g)
            print("✅ MediaPipe AI Gesture Recognizer initialized successfully.")
        except Exception as e:
            print(f"⚠️ Could not init Gesture Recognizer: {e}")


def run_ai_body_segmentation(frame_rgb):
    """
    Executes Deep Learning Human Body segmentation.
    Uses confidence mask channel 0 (person probability) > 0.45.
    """
    global ai_segmenter
    if ai_segmenter is None:
        return np.zeros(frame_rgb.shape[:2], dtype=np.uint8)

    try:
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        result = ai_segmenter.segment(mp_image)
        if result.confidence_masks and len(result.confidence_masks) > 0:
            confidence_mask = result.confidence_masks[0].numpy_view()
            mask = (confidence_mask > 0.45).astype(np.uint8) * 255
            if len(mask.shape) == 3:
                mask = mask[:, :, 0]
            return mask
    except Exception as e:
        pass

    return np.zeros(frame_rgb.shape[:2], dtype=np.uint8)


def process_hand_gestures(frame_rgb):
    """Recognizes hand gestures and triggers wizard spells."""
    global ai_gesture_recognizer, last_gesture_trigger_time
    global cloak_active, current_mode, virtual_background_index, enable_neon_shield
    global last_detected_gesture_name, last_spell_name

    if not enable_gestures or ai_gesture_recognizer is None:
        return

    try:
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        result = ai_gesture_recognizer.recognize(mp_image)

        if result.gestures and len(result.gestures) > 0:
            top_gesture = result.gestures[0][0]
            gesture_name = top_gesture.category_name
            score = top_gesture.score

            if score > 0.60 and gesture_name != "None":
                last_detected_gesture_name = gesture_name
                now = time.time()

                if now - last_gesture_trigger_time > GESTURE_COOLDOWN:
                    if gesture_name == "Open_Palm":
                        cloak_active = True
                        last_spell_name = "✨ Evanesco! (Cloak ON)"
                        trigger_toast(last_spell_name)
                        last_gesture_trigger_time = now

                    elif gesture_name == "Closed_Fist":
                        cloak_active = False
                        last_spell_name = "🛡️ Finite Incantatem! (Cloak OFF)"
                        trigger_toast(last_spell_name)
                        last_gesture_trigger_time = now

                    elif gesture_name == "Victory":
                        current_mode = (current_mode + 1) % 5
                        last_spell_name = f"🪄 Metamorphosis! ({MODE_NAMES[current_mode]})"
                        trigger_toast(last_spell_name)
                        last_gesture_trigger_time = now

                    elif gesture_name == "Thumb_Up":
                        cycle_virtual_background()
                        last_spell_name = f"🌌 Teleportation! ({virtual_background_list[virtual_background_index]})"
                        trigger_toast(last_spell_name)
                        last_gesture_trigger_time = now

                    elif gesture_name == "Pointing_Up":
                        enable_neon_shield = not enable_neon_shield
                        last_spell_name = f"⚡ Protego Shield ({'ON' if enable_neon_shield else 'OFF'})"
                        trigger_toast(last_spell_name)
                        last_gesture_trigger_time = now
    except Exception:
        pass


# ==============================================================================
# 🎨 BACKGROUND & VIRTUAL SCENE MANAGEMENT
# ==============================================================================
def load_all_virtual_backgrounds():
    global virtual_background_list, loaded_background_cache
    virtual_background_list = ["Live Room Background"]

    if os.path.isdir(BACKGROUNDS_DIR):
        for f in sorted(os.listdir(BACKGROUNDS_DIR)):
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                name = os.path.splitext(f)[0].replace("_", " ").title()
                virtual_background_list.append(name)
                img_path = os.path.join(BACKGROUNDS_DIR, f)
                img = cv2.imread(img_path)
                if img is not None:
                    loaded_background_cache[name] = img


def cycle_virtual_background():
    global virtual_background_index
    virtual_background_index = (virtual_background_index + 1) % len(virtual_background_list)


def get_current_background(static_room_bg, target_shape):
    bg_name = virtual_background_list[virtual_background_index]
    h, w = target_shape[:2]

    if bg_name == "Live Room Background" or bg_name not in loaded_background_cache:
        if static_room_bg is not None:
            return cv2.resize(static_room_bg, (w, h))
        return np.zeros((h, w, 3), dtype=np.uint8)

    bg_img = loaded_background_cache[bg_name]
    return cv2.resize(bg_img, (w, h))


# ==============================================================================
# ⚡ SCI-FI & MAGICAL VFX RENDERING
# ==============================================================================
def apply_neon_energy_shield(image, mask):
    if not enable_neon_shield or mask is None:
        return

    edges = cv2.Canny(mask, 100, 200)
    if np.count_nonzero(edges) == 0:
        return

    kernel = np.ones((5, 5), np.uint8)
    glow_mask = cv2.dilate(edges, kernel, iterations=2)

    pulse = 0.5 + 0.5 * math.sin(time.time() * 5.0)
    b = int(255 * (1.0 - 0.3 * pulse))
    g = int(220 * pulse)
    r = int(255 * pulse)
    neon_color = np.array([b, g, r], dtype=np.uint8)

    glow_layer = np.zeros_like(image)
    glow_layer[glow_mask > 0] = neon_color
    cv2.addWeighted(glow_layer, 0.75, image, 1.0, 0, image)


# ==============================================================================
# 🪄 CORE CLOAK ILLUSION RENDERER
# ==============================================================================
def generate_classic_color_mask(frame, ranges, kernel_size=3, blur_size=3):
    if blur_size % 2 == 0:
        blur_size += 1
    blurred = cv2.GaussianBlur(frame, (blur_size, blur_size), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    mask = np.zeros(frame.shape[:2], dtype=np.uint8)
    for lower, upper in ranges:
        sub_mask = cv2.inRange(hsv, lower, upper)
        mask = cv2.bitwise_or(mask, sub_mask)

    kernel = np.ones((kernel_size, kernel_size), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    mask = cv2.dilate(mask, kernel, iterations=1)
    return mask


def isolate_headless_ghost_mask(body_mask, frame_h):
    """Protects head/face area and masks only torso and limbs."""
    contours, _ = cv2.findContours(body_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return body_mask

    largest_cnt = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest_cnt)

    # Head is roughly top 26% of body contour
    head_cutoff_y = y + int(h * 0.26)

    torso_mask = body_mask.copy()
    torso_mask[0:head_cutoff_y, :] = 0
    return torso_mask


def render_cloaking_pipeline(frame, background, mask, mode, feather_blur=7):
    if not cloak_active:
        return frame

    if feather_blur % 2 == 0:
        feather_blur += 1
    feathered_mask = cv2.GaussianBlur(mask, (feather_blur, feather_blur), 0)
    alpha = (feathered_mask.astype(np.float32) / 255.0)[:, :, np.newaxis]

    if mode == MODE_INVISIBILITY or mode == MODE_HEADLESS:
        cloaked = (background.astype(np.float32) * alpha +
                   frame.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)
        return cloaked

    elif mode == MODE_GHOST:
        shimmer = 0.60 + 0.30 * math.sin(time.time() * 4.0)
        ghost_alpha = alpha * shimmer

        tinted_bg = background.copy().astype(np.float32)
        tinted_bg[:, :, 0] = np.clip(tinted_bg[:, :, 0] * 1.3, 0, 255)
        tinted_bg[:, :, 1] = np.clip(tinted_bg[:, :, 1] * 1.2, 0, 255)

        ghost_cloaked = (tinted_bg * ghost_alpha +
                         frame.astype(np.float32) * (1.0 - ghost_alpha)).astype(np.uint8)
        return ghost_cloaked

    elif mode == MODE_MASK:
        mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        green_mask = np.zeros_like(frame)
        green_mask[:, :, 1] = mask
        return cv2.addWeighted(mask_bgr, 0.6, green_mask, 0.4, 0)

    elif mode == MODE_MULTIVIEW:
        cloaked = (background.astype(np.float32) * alpha +
                   frame.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)
        mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)

        h, w = frame.shape[:2]
        half_w, half_h = w // 2, h // 2

        p1 = cv2.resize(frame, (half_w, half_h))
        p2 = cv2.resize(mask_bgr, (half_w, half_h))
        p3 = cv2.resize(background, (half_w, half_h))
        p4 = cv2.resize(cloaked, (half_w, half_h))

        cv2.putText(p1, "1. Live WebCam Feed", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        cv2.putText(p2, "2. AI / Cloth Mask", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        cv2.putText(p3, "3. Selected Scene", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 2)
        cv2.putText(p4, "4. Invisible Illusion", (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

        top = np.hstack([p1, p2])
        bottom = np.hstack([p3, p4])
        return np.vstack([top, bottom])

    return frame


# ==============================================================================
# 🎮 ON-SCREEN CLICKABLE BUTTONS & HUD
# ==============================================================================
def trigger_toast(msg, duration_sec=3.0):
    global toast_message, toast_expiry
    toast_message = msg
    toast_expiry = time.time() + duration_sec


def draw_hud_and_buttons(display_img, fps, is_recording):
    """
    Renders Top Status Bar, On-Screen Clickable Buttons, and Notification Badges.
    """
    global ui_buttons
    h, w = display_img.shape[:2]
    ui_buttons = []

    # 1. Top Glass Status Bar
    bar_h = 42
    overlay = display_img.copy()
    cv2.rectangle(overlay, (0, 0), (w, bar_h), (12, 12, 18), -1)
    cv2.addWeighted(overlay, 0.75, display_img, 0.25, 0, display_img)

    # Status Info
    engine_str = f"ENGINE: {ENGINE_NAMES[current_engine]}"
    mode_str = f"MODE: {MODE_NAMES[current_mode]}"
    scene_str = f"SCENE: {virtual_background_list[virtual_background_index][:13]}"
    fps_str = f"FPS: {fps:.1f}"

    cv2.putText(display_img, engine_str, (12, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 230, 255), 2)
    cv2.putText(display_img, mode_str, (250, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (120, 255, 160), 2)
    cv2.putText(display_img, scene_str, (540, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 200, 100), 2)
    cv2.putText(display_img, fps_str, (w - 100, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (220, 220, 220), 2)

    # 2. Interactive On-Screen Clickable Control Buttons (Row right below top bar)
    btn_y1 = 48
    btn_y2 = 82
    btn_h = btn_y2 - btn_y1

    buttons_def = [
        ("btn_engine", f"🔄 Engine: {ENGINE_NAMES[current_engine]}", (0, 180, 240)),
        ("btn_mode", f"🪄 Mode: {MODE_NAMES[current_mode].split('(')[0].strip()}", (0, 220, 120)),
        ("btn_scene", f"🌌 Scene: {virtual_background_list[virtual_background_index][:10]}", (240, 140, 0)),
        ("btn_shield", f"⚡ Shield: {'ON' if enable_neon_shield else 'OFF'}", (220, 0, 220)),
        ("btn_rec", f"⏺️ {'REC' if is_recording else 'Record'}", (0, 0, 240) if is_recording else (120, 120, 120)),
    ]

    cur_x = 10
    for action_id, text, color in buttons_def:
        t_size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.44, 1)
        btn_w = t_size[0] + 20
        btn_x1 = cur_x
        btn_x2 = cur_x + btn_w

        # Draw rounded button box
        btn_overlay = display_img.copy()
        cv2.rectangle(btn_overlay, (btn_x1, btn_y1), (btn_x2, btn_y2), (25, 25, 35), -1)
        cv2.addWeighted(btn_overlay, 0.80, display_img, 0.20, 0, display_img)
        cv2.rectangle(display_img, (btn_x1, btn_y1), (btn_x2, btn_y2), color, 1)

        # Draw button text
        cv2.putText(display_img, text, (btn_x1 + 10, btn_y1 + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 255, 255), 1)

        # Register button coordinates for mouse click handling
        ui_buttons.append((btn_x1, btn_y1, btn_x2, btn_y2, action_id))
        cur_x += btn_w + 10

    # 3. Gesture Spells Info Card (if gestures active)
    if enable_gestures and MEDIAPIPE_AVAILABLE:
        card_w, card_h = 220, 48
        cx, cy = w - card_w - 12, 90
        card_overlay = display_img.copy()
        cv2.rectangle(card_overlay, (cx, cy), (cx + card_w, cy + card_h), (20, 20, 30), -1)
        cv2.addWeighted(card_overlay, 0.75, display_img, 0.25, 0, display_img)
        cv2.rectangle(display_img, (cx, cy), (cx + card_w, cy + card_h), (0, 220, 255), 1)

        cv2.putText(display_img, f"🖐️ Hand: {last_detected_gesture_name}", (cx + 8, cy + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
        cv2.putText(display_img, f"⚡ {last_spell_name[:22]}", (cx + 8, cy + 38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.40, (180, 255, 180), 1)

    # 4. Bottom Quick-Help Ribbon
    cv2.rectangle(display_img, (0, h - 26), (w, h), (10, 10, 15), -1)
    guide = "👉 Click Buttons on Screen or Keys: [E] Engine | [M] Mode | [V] Scene | [B] Recapture | [S] Snap | [Q] Quit"
    cv2.putText(display_img, guide, (12, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (190, 190, 190), 1)

    # 5. Temporary Toast Notification Banner
    if time.time() < toast_expiry and toast_message:
        tw = min(620, w - 40)
        th = 36
        tx = (w - tw) // 2
        ty = h - 68

        toast_overlay = display_img.copy()
        cv2.rectangle(toast_overlay, (tx, ty), (tx + tw, ty + th), (15, 25, 20), -1)
        cv2.addWeighted(toast_overlay, 0.88, display_img, 0.12, 0, display_img)
        cv2.rectangle(display_img, (tx, ty), (tx + tw, ty + th), (0, 255, 150), 1)

        t_size, _ = cv2.getTextSize(toast_message, cv2.FONT_HERSHEY_SIMPLEX, 0.50, 1)
        cv2.putText(display_img, toast_message, (tx + (tw - t_size[0]) // 2, ty + 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 1)


# ==============================================================================
# 🖱️ MOUSE EVENT HANDLER (BUTTONS + EYEDROPPER)
# ==============================================================================
is_recording = False
video_writer = None


def handle_mouse_events(event, x, y, flags, param):
    global current_engine, current_mode, virtual_background_index, enable_neon_shield
    global is_recording, video_writer, current_preset_key, custom_hsv_ranges

    if event == cv2.EVENT_LBUTTONDOWN:
        # Check if clicked on any On-Screen Button
        for bx1, by1, bx2, by2, action_id in ui_buttons:
            if bx1 <= x <= bx2 and by1 <= y <= by2:
                if action_id == "btn_engine":
                    if MEDIAPIPE_AVAILABLE and ai_segmenter is not None:
                        current_engine = 1 - current_engine
                        trigger_toast(f"Engine Switched: {ENGINE_NAMES[current_engine]}")
                    else:
                        trigger_toast("⚠️ MediaPipe not available. Running Classic Cloth mode.")

                elif action_id == "btn_mode":
                    current_mode = (current_mode + 1) % 5
                    trigger_toast(f"Mode: {MODE_NAMES[current_mode]}")

                elif action_id == "btn_scene":
                    cycle_virtual_background()
                    trigger_toast(f"Scene: {virtual_background_list[virtual_background_index]}")

                elif action_id == "btn_shield":
                    enable_neon_shield = not enable_neon_shield
                    trigger_toast(f"Neon Shield: {'ON' if enable_neon_shield else 'OFF'}")

                elif action_id == "btn_rec":
                    is_recording = not is_recording
                    trigger_toast(f"{'🔴 Recording Started' if is_recording else '⏹️ Recording Stopped'}")

                return  # Handled button click

        # If not button, and we have live frame, sample color (Eyedropper)
        if mouse_feed_frame is not None:
            frame = mouse_feed_frame
            h_f, w_f = frame.shape[:2]
            if 0 <= y < h_f and 0 <= x < w_f:
                y1, y2 = max(0, y - 3), min(h_f, y + 4)
                x1, x2 = max(0, x - 3), min(w_f, x + 4)
                patch = frame[y1:y2, x1:x2]
                patch_hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
                avg = np.median(patch_hsv, axis=(0, 1)).astype(int)

                h, s, v = int(avg[0]), int(avg[1]), int(avg[2])
                custom_hsv_ranges = [(
                    np.array([max(0, h - 12), max(40, s - 70), max(40, v - 70)]),
                    np.array([min(179, h + 12), min(255, s + 70), min(255, v + 70)])
                )]
                COLOR_PRESETS["6"]["ranges"] = custom_hsv_ranges
                current_preset_key = "6"
                current_engine = ENGINE_CLASSIC_CLOTH
                trigger_toast(f"🎯 Color Sampled HSV({h}, {s}, {v}) -> Classic Cloth Mode Active!")


def capture_static_background(cap, countdown_seconds=3, average_frames=30):
    start_time = time.time()
    while True:
        elapsed = time.time() - start_time
        remaining = countdown_seconds - elapsed

        ret, frame = cap.read()
        if not ret:
            continue
        frame = cv2.flip(frame, 1)

        if remaining <= 0:
            break

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.45, frame, 0.55, 0, frame)

        h, w = frame.shape[:2]
        center_x, center_y = w // 2, h // 2
        radius = 80
        progress_angle = int((remaining / countdown_seconds) * 360)

        cv2.circle(frame, (center_x, center_y), radius + 8, (60, 60, 60), 4)
        cv2.ellipse(frame, (center_x, center_y), (radius + 8, radius + 8), -90, 0, progress_angle, (0, 220, 255), 6)

        count_str = str(max(1, math.ceil(remaining)))
        t_size, _ = cv2.getTextSize(count_str, cv2.FONT_HERSHEY_DUPLEX, 2.5, 5)
        cv2.putText(frame, count_str, (center_x - t_size[0] // 2, center_y + t_size[1] // 2),
                    cv2.FONT_HERSHEY_DUPLEX, 2.5, (0, 255, 255), 5)

        subtext = "STEP OUT OF FRAME! Capturing room background..."
        st_size, _ = cv2.getTextSize(subtext, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
        cv2.putText(frame, subtext, (w // 2 - st_size[0] // 2, center_y + radius + 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)

        cv2.imshow(MAIN_WINDOW, frame)
        if cv2.waitKey(1) & 0xFF == 27:
            return None

    frames_buffer = []
    print("📸 Averaging static background frames...")
    for _ in range(average_frames):
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            frames_buffer.append(frame.astype(np.float32))
        time.sleep(0.02)

    if not frames_buffer:
        return None

    trigger_toast("✨ Room background captured successfully!")
    return np.mean(frames_buffer, axis=0).astype(np.uint8)


# ==============================================================================
# 🚀 MAIN APPLICATION LOOP
# ==============================================================================
def main():
    global current_engine, current_mode, current_preset_key
    global enable_neon_shield, enable_magic_particles, enable_gestures
    global show_hud, mouse_feed_frame, is_recording, video_writer

    print("\n" + "=" * 70)
    print(" 🪄 INVISIBLE CLOAK 2.0 (AI & VFX EDITION)")
    print("=" * 70)
    print(" Controls:")
    print("   • Click on any ON-SCREEN BUTTON with your mouse!")
    print("   • [E]           : Switch Engine (AI Body <-> Classic Cloth)")
    print("   • [M]           : Cycle Mode (Invisibility, Headless Ghost, Ghost Shimmer, 4-Way)")
    print("   • [V]           : Switch Scene (Cyberpunk, Galaxy, Hogwarts, Beach, Room)")
    print("   • [Left Click]  : Eyedropper on cloth")
    print("   • [B]           : Recapture Room Background")
    print("   • [S]           : Take Snapshot to 'snapshots/'")
    print("   • [R]           : Toggle Video Recording")
    print("   • [Q] or [ESC]  : Quit Application")
    print("=" * 70 + "\n")

    init_mediapipe_models()
    load_all_virtual_backgrounds()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not access camera.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    cv2.namedWindow(MAIN_WINDOW, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(MAIN_WINDOW, 960, 720)
    cv2.setMouseCallback(MAIN_WINDOW, handle_mouse_events)

    # Capture initial room background
    room_background = capture_static_background(cap, countdown_seconds=3, average_frames=20)
    if room_background is None:
        print("Exiting.")
        cap.release()
        cv2.destroyAllWindows()
        return

    prev_time = time.time()
    fps = 30.0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            mouse_feed_frame = frame.copy()

            # Measure FPS
            now = time.time()
            dt = now - prev_time
            prev_time = now
            if dt > 0:
                fps = 0.9 * fps + 0.1 * (1.0 / dt)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # 1. Process AI Hand Gestures
            if enable_gestures and MEDIAPIPE_AVAILABLE:
                process_hand_gestures(frame_rgb)

            # 2. Get active background scene
            active_bg = get_current_background(room_background, frame.shape)

            # 3. Generate segmentation mask according to active Engine
            if current_engine == ENGINE_AI_DEEP_LEARNING and MEDIAPIPE_AVAILABLE and ai_segmenter is not None:
                mask = run_ai_body_segmentation(frame_rgb)
                if current_mode == MODE_HEADLESS:
                    mask = isolate_headless_ghost_mask(mask, frame.shape[0])
            else:
                preset = COLOR_PRESETS.get(current_preset_key, COLOR_PRESETS["1"])
                mask = generate_classic_color_mask(frame, preset["ranges"], kernel_size=3, blur_size=3)

            # 4. Render cloaking illusion
            output = render_cloaking_pipeline(frame, active_bg, mask, current_mode, feather_blur=7)

            # 5. Apply Visual Effects (Neon Shield & Magical Particles)
            if current_mode != MODE_MULTIVIEW and current_mode != MODE_MASK:
                if enable_neon_shield:
                    apply_neon_energy_shield(output, mask)
                if enable_magic_particles:
                    update_and_draw_particles(output, mask)

            # 6. Video Recording
            if is_recording:
                if video_writer is None:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    rec_filename = f"cloak2_rec_{timestamp}.avi"
                    rec_filepath = os.path.join(RECORDING_DIR, rec_filename)
                    fourcc = cv2.VideoWriter_fourcc(*'XVID')
                    h_rec, w_rec = frame.shape[:2]
                    video_writer = cv2.VideoWriter(rec_filepath, fourcc, 25.0, (w_rec, h_rec))
                rec_frame = output
                if current_mode == MODE_MULTIVIEW:
                    rec_frame = cv2.resize(output, (frame.shape[1], frame.shape[0]))
                video_writer.write(rec_frame)
            else:
                if video_writer is not None:
                    video_writer.release()
                    video_writer = None

            # 7. Render Interactive On-Screen Buttons & HUD Overlay
            display_frame = output.copy()
            if show_hud:
                draw_hud_and_buttons(display_frame, fps, is_recording)

            cv2.imshow(MAIN_WINDOW, display_frame)

            # Handle Key Presses (also supported alongside mouse clicks)
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q') or key == 27:
                break

            elif key == ord('e') or key == ord('E'):
                if MEDIAPIPE_AVAILABLE and ai_segmenter is not None:
                    current_engine = 1 - current_engine
                    trigger_toast(f"Engine Switched: {ENGINE_NAMES[current_engine]}")
                else:
                    trigger_toast("⚠️ MediaPipe not available. Running Classic Cloth mode.")

            elif key == ord('m') or key == ord('M'):
                current_mode = (current_mode + 1) % 5
                trigger_toast(f"Mode: {MODE_NAMES[current_mode]}")

            elif key == ord('v') or key == ord('V'):
                cycle_virtual_background()
                trigger_toast(f"Scene: {virtual_background_list[virtual_background_index]}")

            elif key == ord('g') or key == ord('G'):
                enable_gestures = not enable_gestures
                trigger_toast(f"AI Hand Gestures {'Enabled' if enable_gestures else 'Disabled'}")

            elif key == ord('x') or key == ord('X'):
                enable_neon_shield = not enable_neon_shield
                trigger_toast(f"Neon Shield {'ON' if enable_neon_shield else 'OFF'}")

            elif key == ord('b') or key == ord('B'):
                new_bg = capture_static_background(cap, countdown_seconds=3, average_frames=20)
                if new_bg is not None:
                    room_background = new_bg

            elif key in [ord('1'), ord('2'), ord('3'), ord('4'), ord('5'), ord('6')]:
                current_preset_key = chr(key)
                current_engine = ENGINE_CLASSIC_CLOTH
                trigger_toast(f"Preset: {COLOR_PRESETS[current_preset_key]['name']}")

            elif key == ord('s') or key == ord('S'):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"cloak2_snap_{timestamp}.png"
                filepath = os.path.join(SNAPSHOT_DIR, filename)
                cv2.imwrite(filepath, output)
                trigger_toast(f"📸 Snapshot saved: {filename}")

            elif key == ord('r') or key == ord('R'):
                is_recording = not is_recording
                trigger_toast(f"{'🔴 Recording Started' if is_recording else '⏹️ Recording Saved!'}")

            elif key == ord('h') or key == ord('H'):
                show_hud = not show_hud

    finally:
        if video_writer is not None:
            video_writer.release()
        cap.release()
        cv2.destroyAllWindows()
        print("👋 Invisible Cloak 2.0 closed.")


if __name__ == "__main__":
    main()
