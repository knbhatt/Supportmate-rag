# Dell XPS 13 (2023) — WiFi Connectivity Troubleshooting

**Document Source:** Dell XPS 13 9335 User Manual, Chapter 5: Connectivity
**Last Updated:** 2023-11-15

## Problem: WiFi Not Connecting or No Networks Visible

### Symptoms
- WiFi toggle is unavailable or grayed out
- No networks appear in available networks list
- Cannot see home WiFi network
- "No Internet" message displayed

### Step-by-Step Troubleshooting

#### Step 1: Check WiFi Hardware Toggle (5 minutes)
The Dell XPS 13 has a physical WiFi toggle combined with Bluetooth (Fn + F2 key).

1. Look at your keyboard. Find the Fn key (usually bottom-left)
2. Locate F2 key (top row, near top-left)
3. Press **Fn + F2** together
4. You should see a WiFi icon light up on your screen briefly
5. Check if the WiFi icon in taskbar changes
6. Wait 5 seconds for WiFi to re-initialize

**Source:** Dell XPS 13 User Manual, Page 45, Section 5.1.1

---

#### Step 2: Enable WiFi in Windows Settings (10 minutes)

If Step 1 doesn't work:

1. Open Windows Settings (Windows key + I)
2. Go to **Network & Internet**
3. Select **WiFi** from left menu
4. Toggle **WiFi** to **ON**
5. Wait 10 seconds for available networks to appear
6. If networks still don't appear, go to Step 3

**Expected behavior:** Available networks should appear within 10 seconds.

**Source:** Dell XPS 13 User Manual, Page 46, Section 5.1.2

---

#### Step 3: Restart WiFi Adapter (15 minutes)

1. Open **Device Manager** (Windows key + X, select Device Manager)
2. Find **Network Adapters** section (expand it)
3. Look for **Intel WiFi 6E AX210** (or similar Intel WiFi device)
4. Right-click on it → Select **Disable device**
5. Wait 5 seconds
6. Right-click again → Select **Enable device**
7. Wait 15 seconds for WiFi to re-initialize
8. Check if networks now appear

**Expected behavior:** Networks should appear within 15 seconds of enabling.

**Source:** Dell XPS 13 User Manual, Page 47, Section 5.1.3

---

#### Step 4: Forget and Reconnect to Network (10 minutes)

If you see your network but can't connect:

1. Open **Settings** → **Network & Internet** → **WiFi**
2. Click **Manage known networks**
3. Find your network name (SSID)
4. Click it and select **Forget**
5. Go back to available networks
6. Select your network again
7. Enter WiFi password (usually printed on your router)
8. Wait 30 seconds to connect

**What this does:** Clears any corrupted connection profile.

**Source:** Dell XPS 13 User Manual, Page 48, Section 5.1.4

---

### Advanced: Check BIOS Settings (Expert Users Only)

If none of the above work:

1. Restart your Dell XPS 13
2. During startup, repeatedly press **F2** key (before Windows loads)
3. Navigate to **System Configuration**
4. Find **Integrated Peripherals** or **Onboard Devices**
5. Ensure **Wireless Card** is set to **Enabled**
6. Save and exit (press F10, confirm with Y)
7. Computer will restart

**Warning:** Only do this if you're comfortable with BIOS settings.

**Source:** Dell XPS 13 User Manual, Page 120, Section 7.2

---

### Still Not Working? Contact Support

If none of these steps resolve the issue, the WiFi card may need hardware service.

**Contact Dell Support:**
- Phone: 1-800-DELL-US (US)
- Website: dell.com/support
- Chat: Available 24/7 on Dell website

**Have ready:**
- Your Service Tag (usually on bottom of laptop)
- Description of what you've already tried
- Your WiFi network name (SSID)

**Source:** Dell XPS 13 User Manual, Page 150, Appendix A: Support

---

## Summary of Solutions

| Issue | Solution | Time |
|-------|----------|------|
| WiFi toggle greyed out | Press Fn + F2 | 1 min |
| No networks visible | Enable in Settings | 5 min |
| Networks don't appear | Restart WiFi adapter | 10 min |
| Can't connect to known network | Forget and reconnect | 10 min |
| Hardware not working | Contact support | N/A |

---

**Last Verified:** November 15, 2023
**Compatible Models:** Dell XPS 13 9335 (2023), Dell XPS 13 Plus
**Windows Version:** Windows 11, Windows 10
