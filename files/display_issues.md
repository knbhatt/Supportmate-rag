# Dell XPS 13 (2023) — Display & Screen Troubleshooting

**Document Source:** Dell XPS 13 9335 User Manual, Chapter 4: Display Settings
**Last Updated:** 2023-11-15

## Problem: Screen Is Too Dim, Too Bright, or Not Displaying Correctly

### Symptoms
- Screen brightness is very low even at maximum
- Screen is too bright and hurts eyes
- Colors look washed out or wrong
- External monitor not detected
- Screen flickers or shows artifacts

### Step-by-Step Troubleshooting

#### Step 1: Adjust Brightness Using Keyboard (1 minute)

Your Dell XPS 13 has dedicated brightness keys on the keyboard:

**To decrease brightness:**
- Press **Fn + F5** (left arrow on key)
- You'll see brightness bar appear on screen
- Press multiple times to reduce

**To increase brightness:**
- Press **Fn + F6** (right arrow on key)
- You'll see brightness bar appear on screen
- Press multiple times to increase

**Note:** Brightness keys work in Windows, BIOS, and Linux.

**Source:** Dell XPS 13 User Manual, Page 28, Section 2.3.1

---

#### Step 2: Check Windows Brightness Settings (5 minutes)

If keyboard brightness controls don't work:

1. Open **Settings** (Windows key + I)
2. Go to **System** → **Display**
3. Look for **Brightness and contrast** section
4. Drag the **Brightness** slider to the right (increase)
5. Set to at least 75% initially
6. If still too dim, check if Auto-brightness is interfering

**Disable Auto-brightness (if enabled):**
1. In Display settings, find **Brightness** section
2. Toggle off **"Change brightness automatically"** if visible
3. Manually set brightness to 100%

**Source:** Dell XPS 13 User Manual, Page 61, Section 4.2.1

---

#### Step 3: Check for Keyboard Brightness Lock (2 minutes)

Some Dell XPS models have a brightness lock to prevent accidental changes:

1. Look at the **Fn key area** on your keyboard (bottom-left)
2. Some models have a small lock icon on F5/F6
3. Check if there's a **brightness lock indicator** in your taskbar (small lock icon)
4. If you see it, try pressing **Fn + Escape** (or **Fn + Scroll Lock**) to unlock
5. Then try **Fn + F5/F6** again

**Why this exists:** Prevents accidental brightness changes in BIOS and during startup.

**Source:** Dell XPS 13 User Manual, Page 30, Section 2.4.2

---

#### Step 4: Update Display Drivers (10 minutes)

Outdated Intel graphics drivers can cause brightness issues:

1. Open **Device Manager** (Windows key + X, select Device Manager)
2. Expand **Display adapters**
3. Right-click on **Intel Iris Xe Graphics** (or similar)
4. Select **Update driver**
5. Choose **Search automatically for drivers**
6. Windows will search and install latest drivers
7. Restart your computer if prompted

**Alternative:** Download from Intel directly:
1. Go to **intel.com/support**
2. Search for your graphics card model
3. Download latest driver
4. Run the installer
5. Restart computer

**Source:** Dell XPS 13 User Manual, Page 131, Section 8.2.1

---

#### Step 5: Check for Screen Scaling Issues (5 minutes)

On high-resolution screens (1080p or higher), Windows scaling can cause dimness:

1. Open **Settings** → **System** → **Display**
2. Look for **Scale and layout**
3. Check if it's set to 100%, 125%, or 150%
4. If set to 200% or higher, this can make text large but screen appear dimmer
5. Try reducing to 100% temporarily to see if brightness seems better
6. Note: This affects text size too, so restore to comfortable level

**Source:** Dell XPS 13 User Manual, Page 62, Section 4.2.2

---

#### Step 6: External Monitor Not Detected (10 minutes)

If connecting via USB-C to HDMI adapter or docking station:

1. **Disconnect and reconnect** the adapter/dock while laptop is ON
2. Windows should auto-detect within 5 seconds
3. If not detected:
   - Open **Settings** → **System** → **Display**
   - Scroll down and click **Detect** button
   - Wait 10 seconds
4. If still not detected:
   - Update graphics drivers (see Step 4)
   - Try different USB-C port (XPS 13 has ports on left and right)
   - Try different HDMI adapter (adapter may be faulty)

**Note:** Dell XPS 13 supports up to 4K external displays via USB-C Thunderbolt.

**Source:** Dell XPS 13 User Manual, Page 71, Section 4.5.1

---

#### Step 7: Screen Flickering (5 minutes)

If your screen flickers or shows artifacts:

1. **Restart your laptop** (this fixes most flickering)
2. If flickering persists:
   - Open **Settings** → **System** → **Display** → **Advanced display settings**
   - Look for **Refresh rate**
   - If it's below 60Hz, change it to 60Hz
   - If not available, update graphics drivers (Step 4)
3. Check for loose connections (external monitors only)

**When to contact support:**
- Flickering happens immediately on startup
- Happens on both internal and external screens
- Persists after driver update and restart

**Source:** Dell XPS 13 User Manual, Page 75, Section 4.6.2

---

### Display Specifications

| Specification | Value |
|---|---|
| **Screen Size** | 13.4 inches |
| **Resolution** | 1920 x 1200 (Full HD) or 3840 x 2400 (UHD) |
| **Refresh Rate** | 60Hz (standard) |
| **Panel Type** | OLED or IPS depending on model |
| **Max External Resolution** | 4K @ 60Hz (via Thunderbolt USB-C) |
| **Max External Displays** | 2 additional displays |

**Source:** Dell XPS 13 User Manual, Page 10, Table 1.1 Specifications

---

### Quick Brightness Troubleshooting

| Issue | Solution | Time |
|-------|----------|------|
| Screen too dim | Press Fn + F6 to increase | 1 min |
| Brightness keys don't work | Update drivers | 10 min |
| Auto-brightness interfering | Disable in Settings | 5 min |
| External monitor not shown | Click "Detect" in Display settings | 5 min |
| Screen flickering | Restart computer | 2 min |

---

### If Problem Persists

If you've tried all steps above, there may be a hardware issue:

**Contact Dell Support:**
- Phone: 1-800-DELL-US (US)
- Website: dell.com/support
- Chat: Available 24/7

**Have ready:**
- Service Tag (bottom of laptop)
- Description of issue
- Steps you've already tried
- Screenshot if possible (use phone to photograph screen issue)

**Source:** Dell XPS 13 User Manual, Page 150, Appendix A: Support

---

**Last Verified:** November 15, 2023
**Compatible Models:** Dell XPS 13 9335 (2023), Dell XPS 13 Plus
**Windows Version:** Windows 11
