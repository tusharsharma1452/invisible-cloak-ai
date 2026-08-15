"""
HSV Color Tuner & Calibration Tool
==================================
An interactive OpenCV utility to calibrate HSV (Hue, Saturation, Value) color
ranges in real-time for any cloth, lighting condition, or background.

Features:
- Live trackbars for Lower & Upper HSV thresholds + morphological filtering
- Click-to-Sample Eyedropper: Click on your cloth in the live feed to auto-set sliders
- Real-time 3-in-1 display: Original feed, Binary Mask, Segmented Result
- One-key code generator: Press 'P' to copy HSV values directly into Python code
- Preset quick-loaders (Red, Blue, Green, Yellow, Purple)

Author: Antigravity
"""

import cv2
import numpy as np
import sys

# Window Names
MAIN_WINDOW = "HSV Color Tuner (Press 'q' to exit, 'p' to print config)"
TRACKBAR_WINDOW = "Tuner Controls"

# Default HSV values (Initialized for Red / generic colored cloth)
DEFAULT_SETTINGS = {
    "h_min": 0,
    "s_min": 100,
    "v_min": 70,
    "h_max": 10,
    "s_max": 255,
    "v_max": 255,
    "kernel_size": 3,
    "blur_size": 3,
    "tolerance_h": 12,
    "tolerance_s": 80,
    "tolerance_v": 80,
}

clicked_hsv = None


def nothing(x):
    """Dummy callback for OpenCV trackbars."""
    pass


def setup_trackbars():
    """Initializes OpenCV trackbar control window."""
    cv2.namedWindow(TRACKBAR_WINDOW, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(TRACKBAR_WINDOW, 450, 420)

    cv2.createTrackbar("Hue Min", TRACKBAR_WINDOW, DEFAULT_SETTINGS["h_min"], 179, nothing)
    cv2.createTrackbar("Hue Max", TRACKBAR_WINDOW, DEFAULT_SETTINGS["h_max"], 179, nothing)
    cv2.createTrackbar("Sat Min", TRACKBAR_WINDOW, DEFAULT_SETTINGS["s_min"], 255, nothing)
    cv2.createTrackbar("Sat Max", TRACKBAR_WINDOW, DEFAULT_SETTINGS["s_max"], 255, nothing)
    cv2.createTrackbar("Val Min", TRACKBAR_WINDOW, DEFAULT_SETTINGS["v_min"], 255, nothing)
    cv2.createTrackbar("Val Max", TRACKBAR_WINDOW, DEFAULT_SETTINGS["v_max"], 255, nothing)
    cv2.createTrackbar("Kernel Size", TRACKBAR_WINDOW, DEFAULT_SETTINGS["kernel_size"], 15, nothing)
    cv2.createTrackbar("Blur Size", TRACKBAR_WINDOW, DEFAULT_SETTINGS["blur_size"], 15, nothing)


def get_trackbar_values():
    """Reads current values from the trackbars."""
    h_min = cv2.getTrackbarPos("Hue Min", TRACKBAR_WINDOW)
    h_max = cv2.getTrackbarPos("Hue Max", TRACKBAR_WINDOW)
    s_min = cv2.getTrackbarPos("Sat Min", TRACKBAR_WINDOW)
    s_max = cv2.getTrackbarPos("Sat Max", TRACKBAR_WINDOW)
    v_min = cv2.getTrackbarPos("Val Min", TRACKBAR_WINDOW)
    v_max = cv2.getTrackbarPos("Val Max", TRACKBAR_WINDOW)
    k_size = max(1, cv2.getTrackbarPos("Kernel Size", TRACKBAR_WINDOW))
    b_size = max(1, cv2.getTrackbarPos("Blur Size", TRACKBAR_WINDOW))

    # Ensure blur size is odd for Gaussian Blur
    if b_size % 2 == 0:
        b_size += 1

    return {
        "h_min": h_min, "h_max": h_max,
        "s_min": s_min, "s_max": s_max,
        "v_min": v_min, "v_max": v_max,
        "kernel_size": k_size,
        "blur_size": b_size,
    }


def set_trackbar_values(values):
    """Sets trackbar positions programmatically."""
    cv2.setTrackbarPos("Hue Min", TRACKBAR_WINDOW, int(values.get("h_min", 0)))
    cv2.setTrackbarPos("Hue Max", TRACKBAR_WINDOW, int(values.get("h_max", 179)))
    cv2.setTrackbarPos("Sat Min", TRACKBAR_WINDOW, int(values.get("s_min", 0)))
    cv2.setTrackbarPos("Sat Max", TRACKBAR_WINDOW, int(values.get("s_max", 255)))
    cv2.setTrackbarPos("Val Min", TRACKBAR_WINDOW, int(values.get("v_min", 0)))
    cv2.setTrackbarPos("Val Max", TRACKBAR_WINDOW, int(values.get("v_max", 255)))


def mouse_callback(event, x, y, flags, param):
    """Captures mouse clicks on the live feed to auto-calibrate HSV values."""
    global clicked_hsv
    if event == cv2.EVENT_LBUTTONDOWN:
        frame = param.get("frame")
        if frame is not None and 0 <= y < frame.shape[0] and 0 <= x < frame.shape[1]:
            # Sample 5x5 pixel neighborhood for stable color average
            y1, y2 = max(0, y - 2), min(frame.shape[0], y + 3)
            x1, x2 = max(0, x - 2), min(frame.shape[1], x + 3)
            patch_bgr = frame[y1:y2, x1:x2]
            patch_hsv = cv2.cvtColor(patch_bgr, cv2.COLOR_BGR2HSV)
            avg_hsv = np.mean(patch_hsv, axis=(0, 1)).astype(int)

            h, s, v = avg_hsv[0], avg_hsv[1], avg_hsv[2]
            clicked_hsv = (h, s, v)

            # Auto-compute bounding range
            tol_h = DEFAULT_SETTINGS["tolerance_h"]
            tol_s = DEFAULT_SETTINGS["tolerance_s"]
            tol_v = DEFAULT_SETTINGS["tolerance_v"]

            new_vals = {
                "h_min": max(0, h - tol_h),
                "h_max": min(179, h + tol_h),
                "s_min": max(30, s - tol_s),
                "s_max": min(255, s + tol_s),
                "v_min": max(30, v - tol_v),
                "v_max": min(255, v + tol_v),
            }
            set_trackbar_values(new_vals)
            print(f"🎯 Sampled HSV at ({x}, {y}): H={h}, S={s}, V={v} -> Bounds Auto-Updated!")


def apply_color_filter(frame, params):
    """Processes frame with HSV thresholding and morphological smoothing."""
    # Apply Gaussian Blur to smooth noise
    blurred = cv2.GaussianBlur(frame, (params["blur_size"], params["blur_size"]), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    lower_bound = np.array([params["h_min"], params["s_min"], params["v_min"]])
    upper_bound = np.array([params["h_max"], params["s_max"], params["v_max"]])

    # Create Binary Mask
    mask = cv2.inRange(hsv, lower_bound, upper_bound)

    # Morphological Operations
    kernel = np.ones((params["kernel_size"], params["kernel_size"]), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    mask = cv2.dilate(mask, kernel, iterations=1)

    # Segmented color output
    segmented = cv2.bitwise_and(frame, frame, mask=mask)

    return mask, segmented


def main():
    print("=" * 60)
    print(" 🎨 HSV COLOR TUNER & CALIBRATOR FOR INVISIBLE CLOAK")
    print("=" * 60)
    print(" Controls:")
    print("   • Left Click on video : Sample cloth color (Eyedropper)")
    print("   • 'p'                : Print current HSV settings (Python format)")
    print("   • '1'                : Preset Red (Lower hue band)")
    print("   • '2'                : Preset Green")
    print("   • '3'                : Preset Blue")
    print("   • '4'                : Preset Yellow")
    print("   • '5'                : Preset Purple")
    print("   • 'q' or 'ESC'       : Quit Tuner")
    print("=" * 60)

    # Open Camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open webcam. Please verify your camera is connected.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    setup_trackbars()
    cv2.namedWindow(MAIN_WINDOW, cv2.WINDOW_NORMAL)

    mouse_params = {"frame": None}
    cv2.setMouseCallback(MAIN_WINDOW, mouse_callback, mouse_params)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Failed to grab frame from camera.")
            break

        # Flip horizontally for natural mirror feel
        frame = cv2.flip(frame, 1)
        mouse_params["frame"] = frame.copy()

        # Read trackbar values
        params = get_trackbar_values()

        # Apply HSV segmentation
        mask, segmented = apply_color_filter(frame, params)

        # Convert 1-channel mask to 3-channel for side-by-side concatenation
        mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)

        # Overlay text labels
        cv2.putText(frame, "1. Live Feed (Click to Sample)", (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(mask_bgr, "2. Binary Mask (White = Cloak)", (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(segmented, "3. Filtered Color Area", (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        # Stack horizontal layout
        combined_top = np.hstack([frame, mask_bgr])
        # Bottom panel with segmented output and instructions
        info_panel = np.zeros_like(frame)
        cv2.putText(info_panel, f"H: [{params['h_min']} - {params['h_max']}]", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
        cv2.putText(info_panel, f"S: [{params['s_min']} - {params['s_max']}]", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
        cv2.putText(info_panel, f"V: [{params['v_min']} - {params['v_max']}]", (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
        cv2.putText(info_panel, f"Kernel: {params['kernel_size']} | Blur: {params['blur_size']}", (20, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.putText(info_panel, "Keys: [1-5] Presets | [P] Print | [Q] Exit", (20, 210),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 200, 0), 1)

        combined_bottom = np.hstack([segmented, info_panel])
        final_display = np.vstack([combined_top, combined_bottom])

        # Resize for standard screen fit
        display_resized = cv2.resize(final_display, (960, 720))
        cv2.imshow(MAIN_WINDOW, display_resized)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # 'q' or ESC
            break
        elif key == ord('p') or key == ord('P'):
            print("\n📋 CURRENT HSV CALIBRATION CONFIG:")
            print("-" * 45)
            print(f"lower_hsv = np.array([{params['h_min']}, {params['s_min']}, {params['v_min']}])")
            print(f"upper_hsv = np.array([{params['h_max']}, {params['s_max']}, {params['v_max']}])")
            print(f"kernel_size = {params['kernel_size']}")
            print(f"blur_size = {params['blur_size']}")
            print("-" * 45 + "\n")
        elif key == ord('1'):  # Preset Red Lower
            set_trackbar_values({"h_min": 0, "h_max": 10, "s_min": 120, "s_max": 255, "v_min": 70, "v_max": 255})
            print("Switched to Preset: Red (Lower band)")
        elif key == ord('2'):  # Preset Green
            set_trackbar_values({"h_min": 35, "h_max": 85, "s_min": 50, "s_max": 255, "v_min": 50, "v_max": 255})
            print("Switched to Preset: Green")
        elif key == ord('3'):  # Preset Blue
            set_trackbar_values({"h_min": 95, "h_max": 130, "s_min": 70, "s_max": 255, "v_min": 50, "v_max": 255})
            print("Switched to Preset: Blue")
        elif key == ord('4'):  # Preset Yellow
            set_trackbar_values({"h_min": 20, "h_max": 35, "s_min": 100, "s_max": 255, "v_min": 100, "v_max": 255})
            print("Switched to Preset: Yellow")
        elif key == ord('5'):  # Preset Purple
            set_trackbar_values({"h_min": 130, "h_max": 165, "s_min": 50, "s_max": 255, "v_min": 50, "v_max": 255})
            print("Switched to Preset: Purple")

    cap.release()
    cv2.destroyAllWindows()
    print("👋 HSV Tuner closed successfully.")


if __name__ == "__main__":
    main()
