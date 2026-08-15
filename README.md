# 🪄 Invisible Cloak 2.0 (AI & VFX Edition)

A next-generation **AI, Deep Learning & Computer Vision** project built using **Python**, **MediaPipe**, **OpenCV**, and **NumPy**.

Invisible Cloak 2.0 moves beyond basic color filtering by combining **Real-Time Deep Learning Body Segmentation** with **AI Hand Gesture Recognition (Wizard Spells)**, **Sci-Fi Visual Effects**, and **Virtual Backgrounds**.

---

## 🌟 What's New in Version 2.0?

```
┌────────────────────────────────────────────────────────────────────────┐
│                   🪄 INVISIBLE CLOAK 2.0 (AI & VFX EDITION)             │
├──────────────────────────────────┬─────────────────────────────────────┤
│ 🤖 1. AI Deep Learning Engine    │ No cloth needed! Deep neural network│
│    (MediaPipe Body Segmentation) │ makes your entire body or torso     │
│                                  │ vanish in real-time.                │
├──────────────────────────────────┼─────────────────────────────────────┤
│ 🖐️ 2. AI Hand Gesture Spells     │ Real-time hand landmark tracking    │
│    (MediaPipe Gesture AI)        │ lets you cast spells with gestures! │
├──────────────────────────────────┼─────────────────────────────────────┤
│ ⚡ 3. Sci-Fi & Magic VFX         │ Glowing Neon Energy Shield borders  │
│    (Neon Shield & Particles)     │ and floating magic sparkle embers.  │
├──────────────────────────────────┼─────────────────────────────────────┤
│ 🏰 4. Virtual Backgrounds        │ Teleport to Hogwarts Castle,        │
│    (Custom Scenic Backgrounds)   │ Cyberpunk Neon, Galaxy, or Beach!   │
├──────────────────────────────────┼─────────────────────────────────────┤
│ 🎨 5. Classic Cloth Engine       │ Red, Green, Blue, Yellow presets +  │
│    (HSV Color Masking)           │ Click-to-Sample Eyedropper.         │
└──────────────────────────────────┴─────────────────────────────────────┘
```

---

## 🖐️ AI Hand Gesture Magic Spells

Control the application hands-free like a real wizard:

| Gesture | Magic Spell | Action |
| :---: | :--- | :--- |
| 🖐️ **Open Palm** | *Evanesco!* | **Activate Invisibility Cloak** |
| ✊ **Closed Fist** | *Finite Incantatem!* | **Deactivate Cloak** (Return to normal) |
| ✌️ **Peace / Victory** | *Metamorphosis!* | **Cycle Illusion Modes** (*Full $\rightarrow$ Ghost $\rightarrow$ Headless $\rightarrow$ Multi-View*) |
| 👍 **Thumbs Up** | *Teleportation!* | **Switch Virtual Background Scene** |
| ☝️ **Pointing Up** | *Protego Shield!* | **Toggle Sci-Fi Neon Energy Shield VFX** |

---

## 🎭 5 Visual Illusion Modes

1. **🪄 Full Invisibility (100%)**: Complete background substitution (vanish completely).
2. **👻 Ghost / Predator Shimmer**: Holographic translucent cloaking with pulsing alpha shimmer.
3. **👤 Headless Ghost (Floating Head)**: AI isolates the body so only your head floats in mid-air!
4. **🪞 Multi-View Quad Grid**: 2x2 side-by-side view (Live Camera, AI Mask, Background, Final Cloaked output).
5. **🎭 Binary Segmentation Mask**: Debug view showing the raw neural network / color mask.

---

## 🏰 Built-in Virtual Backgrounds

Press **`v`** or show **👍 Thumbs Up** to cycle through:
- 🏠 **Live Room Background** (Captured during initial 3-second countdown or with `b`)
- 🌆 **Cyberpunk Neon City**
- 🌌 **Cosmic Galaxy & Nebula**
- 🏰 **Hogwarts Grand Magic Hall**
- 🌅 **Tropical Sunset Beach**

*(You can also drop any `.jpg` / `.png` image inside the `backgrounds/` folder to use your own scenes!)*

---

## 🎮 Keyboard Controls Guide

| Key | Action |
| :--- | :--- |
| **`e`** | **Switch Engine** (*AI Deep Learning Body Cloak* $\leftrightarrow$ *Classic Cloth Cloak*) |
| **`m`** | **Cycle Illusion Modes** (*Invisibility $\rightarrow$ Ghost $\rightarrow$ Headless $\rightarrow$ Multi-View $\rightarrow$ Mask*) |
| **`v`** | **Switch Virtual Background Scene** |
| **`g`** | **Toggle AI Hand Gesture Recognition** ON / OFF |
| **`x`** | **Toggle Neon Energy Shield VFX** ON / OFF |
| **`1` – `5`** | Switch Classic Presets (**1**: Red, **2**: Green, **3**: Blue, **4**: Yellow, **5**: Purple) |
| **Left Click** | **Eyedropper**: Click on any cloth in the webcam feed to auto-calibrate |
| **`b`** | **Recapture Room Background** (3-second animated countdown) |
| **`s`** | **Save High-Res Snapshot** to `snapshots/` |
| **`r`** | **Toggle Video Recording** to `recordings/` |
| **`h`** | **Toggle HUD Overlay** |
| **`q` / `ESC`** | **Quit Application** |

---

## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Invisible Cloak 2.0
```bash
python invisible_cloak.py
```

### 3. (Optional) Run HSV Color Tuner Tool
```bash
python hsv_color_tuner.py
```

---

## 📁 Project Structure

```
Built an Invisible Cloak project/
│
├── invisible_cloak.py       # 🚀 Main Application (AI & VFX Edition)
├── hsv_color_tuner.py       # 🎨 Standalone HSV calibration & tuning tool
├── test_cloak_pipeline.py   # 🧪 Headless automated unit tests
├── requirements.txt         # 📦 Dependencies (OpenCV, NumPy, MediaPipe)
├── README.md                # 📖 Complete Documentation
│
├── models/                  # 🤖 MediaPipe Neural Network Models
│   ├── selfie_segmenter.tflite
│   └── gesture_recognizer.task
│
├── backgrounds/             # 🏰 Virtual scenic backgrounds
│   ├── 1_cyberpunk_neon.jpg
│   ├── 2_cosmic_space.jpg
│   ├── 3_hogwarts_hall.jpg
│   └── 4_sunset_beach.jpg
│
├── snapshots/               # 📸 Saved photos
└── recordings/              # 🎥 Saved video clips
```
