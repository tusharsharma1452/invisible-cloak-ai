"""
Automated Test Suite for Invisible Cloak 2.0 (AI & VFX Edition)
===============================================================
Tests core algorithms:
- Classic HSV color segmentation
- Headless ghost body isolation
- Dual engine blending & feathering
- Neon shield edge contouring
- Magical particle updates
- Virtual background scene integration
"""

import os
import unittest
import numpy as np
import cv2

from invisible_cloak import (
    generate_classic_color_mask,
    isolate_headless_ghost_mask,
    render_cloaking_pipeline,
    apply_neon_energy_shield,
    MagicParticle,
    COLOR_PRESETS,
    MODE_INVISIBILITY,
    MODE_GHOST,
    MODE_HEADLESS,
    MODE_MULTIVIEW,
    MODE_MASK,
    SNAPSHOT_DIR,
    RECORDING_DIR,
    BACKGROUNDS_DIR,
)


class TestInvisibleCloak2Pipeline(unittest.TestCase):

    def setUp(self):
        self.height, self.width = 480, 640
        self.background = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        self.background[:, :] = (120, 80, 40)  # Solid background

        # Create live frame with a red cloak rectangle in center
        self.live_frame = self.background.copy()
        cv2.rectangle(self.live_frame, (200, 150), (440, 350), (0, 0, 255), -1)

    def test_classic_red_mask(self):
        """Tests dual-range HSV detection for red cloth."""
        red_ranges = COLOR_PRESETS["1"]["ranges"]
        mask = generate_classic_color_mask(self.live_frame, red_ranges)

        self.assertEqual(mask.shape, (self.height, self.width))
        self.assertEqual(mask[250, 300], 255, "Cloth center should be masked")
        self.assertEqual(mask[50, 50], 0, "Background should be unmasked")

    def test_headless_ghost_mask_isolation(self):
        """Tests that head region is excluded from the cloak mask."""
        body_mask = np.zeros((self.height, self.width), dtype=np.uint8)
        # Create person silhouette from y=100 to y=400
        cv2.rectangle(body_mask, (250, 100), (390, 400), 255, -1)

        headless_mask = isolate_headless_ghost_mask(body_mask, self.height)

        # Head region (y=120) should be 0 (kept visible)
        self.assertEqual(headless_mask[120, 320], 0, "Head region must not be cloaked")
        # Torso region (y=250) should be 255 (cloaked)
        self.assertEqual(headless_mask[250, 320], 255, "Torso region must be cloaked")

    def test_invisibility_rendering(self):
        """Tests 100% background substitution."""
        red_ranges = COLOR_PRESETS["1"]["ranges"]
        mask = generate_classic_color_mask(self.live_frame, red_ranges)

        output = render_cloaking_pipeline(
            self.live_frame, self.background, mask, MODE_INVISIBILITY, feather_blur=5
        )

        self.assertEqual(output.shape, self.live_frame.shape)
        diff = np.abs(output[250, 300].astype(int) - self.background[250, 300].astype(int))
        self.assertLess(np.max(diff), 5, "Cloaked pixel should match background")

    def test_neon_shield_vfx(self):
        """Tests that neon energy shield modifies edge pixels without error."""
        mask = np.zeros((self.height, self.width), dtype=np.uint8)
        cv2.circle(mask, (320, 240), 80, 255, -1)

        test_img = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        apply_neon_energy_shield(test_img, mask)

        # Non-zero pixels should exist along the circle border
        self.assertGreater(np.count_nonzero(test_img), 0, "Neon shield must render glow along borders")

    def test_magic_particle_system(self):
        """Tests particle physics and decay."""
        particle = MagicParticle(100, 100)
        initial_life = particle.life
        is_alive = particle.update()

        self.assertTrue(is_alive)
        self.assertLess(particle.life, initial_life, "Particle life must decay")
        self.assertLess(particle.y, 100, "Particle must float upward (negative vy)")

    def test_virtual_backgrounds_exist(self):
        """Verifies scenic virtual backgrounds are present."""
        bg_files = os.listdir(BACKGROUNDS_DIR)
        self.assertGreaterEqual(len(bg_files), 4, "Must have at least 4 virtual backgrounds")


if __name__ == "__main__":
    unittest.main()
