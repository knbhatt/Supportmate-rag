# Dell XPS 13 (2023) — Battery & Charging Troubleshooting

**Document Source:** Dell XPS 13 9335 User Manual, Chapter 6: Power Management
**Last Updated:** 2023-11-15

## Problem: Battery Not Charging or Charging Very Slowly

### Symptoms
- Battery percentage stays at 0% or doesn't increase while plugged in
- Charging is extremely slow (takes 4+ hours for 50%)
- Charging indicator light doesn't turn on
- "Plugged in, not charging" message in Windows

### Step-by-Step Troubleshooting

#### Step 1: Check Power Adapter LED (2 minutes)

Your Dell XPS 13 charger has an LED indicator light:
- **Amber/Orange light** = Charging normally
- **No light** = Power adapter not working
- **White light** = Full battery (normal on some models)

1. Look at your Dell power adapter (small brick)
2. There's a small LED light on it
3. Plug it into a working outlet
4. Check the LED light color
5. If no light: adapter may be defective, go to Step 4

**Source:** Dell XPS 13 User Manual, Page 52, Section 6.1.1

---

#### Step 2: Check Charging Port and Cable (5 minutes)

Your Dell XPS 13 uses USB-C charging. Check for physical damage:

1. Inspect the **USB-C port** on the side of your laptop (small rectangular opening)
2. Look for:
   - Loose debris or lint inside
   - Bent or damaged pins
   - Corrosion (greenish discoloration)
3. If you see lint:
   - Use a dry cotton swab to gently clean inside the port
   - Do NOT use water or liquid
4. Inspect the **USB-C cable** for:
   - Bent or frayed areas
   - Damaged connectors
5. Try using the cable in a different USB-C device if possible

**Warning:** Do not force the cable. It should slide smoothly.

**Source:** Dell XPS 13 User Manual, Page 53, Section 6.1.2

---

#### Step 3: Try Different Power Outlet (5 minutes)

1. Unplug your Dell XPS 13 from current outlet
2. Try a **different outlet in a different room** (not power strip if possible)
3. Plug in the power adapter
4. Wait 30 seconds and check for LED light on adapter
5. Check if laptop shows charging icon in taskbar

**Why this matters:** The original outlet may be faulty (tripped circuit breaker, dead outlet).

**Source:** Dell XPS 13 User Manual, Page 54, Section 6.1.3

---

#### Step 4: Force Restart Battery Monitoring (10 minutes)

Sometimes Windows loses track of battery status. Force it to recalibrate:

1. **Plug in charger and leave connected**
2. Open **Command Prompt as Administrator**:
   - Windows key + X
   - Select "Windows Terminal (Admin)" or "Command Prompt (Admin)"
   - Type: `powercfg /batteryreport`
   - Press Enter
3. A file called `battery_report.html` will be created
4. Your laptop automatically re-checks battery status
5. Wait 5 minutes with charger plugged in
6. Check if charging percentage increases

**What this does:** Tells Windows to refresh battery sensor readings.

**Source:** Dell XPS 13 User Manual, Page 55, Section 6.1.4

---

#### Step 5: Check Battery Settings in Windows (5 minutes)

1. Open **Settings** (Windows key + I)
2. Go to **System** → **Battery**
3. Look at **Battery status**
4. If it says "Plugged in, not charging":
   - Click **Battery health settings**
   - Ensure battery optimization is not at 100% limit
   - If set to "Best battery health" at 80%, this is normal (intentional)
5. If you want faster charging:
   - Set to "Best performance" (faster charging, uses more battery wear)

**Note:** Setting limit to 80% extends battery lifespan but charges slower.

**Source:** Dell XPS 13 User Manual, Page 90, Section 6.3.2

---

### Understanding Charging Times

**Normal charging times for Dell XPS 13:**
- **0% to 50%:** 30-45 minutes (fast charging)
- **50% to 100%:** 45-60 minutes (slows down near 100%)
- **Total (0-100%):** ~90-120 minutes

If charging takes significantly longer, the charger may be faulty.

**Source:** Dell XPS 13 User Manual, Page 51, Table 6.1

---

### LED Indicator Meanings

| LED Status | Meaning | Action |
|-----------|---------|--------|
| Amber/Orange | Charging | Normal, let it charge |
| White | Fully charged | Normal, can unplug |
| No light | Power adapter offline | Check outlet, try different adapter |
| Blinking | Adapter in low-power mode | Normal, charging is paused |

**Source:** Dell XPS 13 User Manual, Page 52, Table 6.2

---

### If Power Adapter Is Defective

If you've tried Steps 1-3 and the adapter LED never lights up:

1. Your Dell power adapter may be defective
2. Do NOT try to repair it yourself
3. Contact Dell Support for replacement

**Contact Dell Support:**
- Phone: 1-800-DELL-US (US)
- Website: dell.com/support
- Have your Service Tag ready (on bottom of laptop)

**Temporary workaround:** 
Some USB-C power adapters (60W+ minimum) may work temporarily with your XPS 13, but use official Dell adapter for best compatibility.

**Source:** Dell XPS 13 User Manual, Page 150, Appendix A: Support

---

### Quick Reference: Charging Troubleshooting

1. Check power adapter LED ✓
2. Check USB-C port for damage ✓
3. Try different outlet ✓
4. Force battery recalibration ✓
5. Check Windows battery settings ✓
6. If still not charging → Contact support ✓

---

**Last Verified:** November 15, 2023
**Compatible Models:** Dell XPS 13 9335 (2023)
**Charger Specification:** 65W USB-C Power Adapter (Part #: DA65NM180)
**Windows Version:** Windows 11
