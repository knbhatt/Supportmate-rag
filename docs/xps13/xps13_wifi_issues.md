# Dell XPS 13 9350 — WiFi & Network Connectivity Troubleshooting

**Document Source:** XPS 13 9350 Owner's Manual, Rev. A03, July 2026
**Real citations only** — verified against the official PDF.

## Wireless Module Specifications
Your XPS 13 9350 uses a wireless card supporting WiFi 802.11a/b/g, Wi-Fi 4 (802.11n), Wi-Fi 5 (802.11ac), Wi-Fi 6 (802.11ax), and Wi-Fi 7 (802.11be), across 2.4 GHz/5 GHz/6 GHz bands, plus Bluetooth 5.4. Encryption supported: 64-bit/128-bit WEP, AES-CCMP, TKIP.
**Source:** Chapter 3, "Wireless module," Page 15.

## Problem: Cannot Access the Internet / Network Connectivity Issues

### Official Procedure: Network Power Cycle
This is the manufacturer's documented fix for internet connectivity issues:
1. Turn off the computer.
2. Turn off the modem. (Note: some ISPs provide a combined modem/router device.)
3. Turn off the wireless router.
4. Wait 30 seconds.
5. Turn on the wireless router.
6. Turn on the modem.
7. Turn on the computer.
**Source:** Chapter 8, "Network power cycle," Page 102.

### If Connectivity Issues Suggest a Deeper Hardware Fault: Run SupportAssist Diagnostics
The XPS 13 has a built-in hardware diagnostic tool, embedded directly in the BIOS:
1. Turn on your computer.
2. As the computer boots, press the **F12** key as soon as the Dell logo appears.
3. On the boot menu screen, select **Diagnostics** to start SupportAssist (formerly called ePSA diagnostics).
4. The diagnostic test starts automatically and performs a complete check of your hardware, including network adapters. You can run tests automatically or interactively, repeat tests, and view/save results.
**Source:** Chapter 8, "Running the Pre-Boot System Diagnostics," Page 99; "SupportAssist diagnostics" description.

### If the Computer Won't Boot/Respond At All: Drain Flea Power
1. Turn off the computer and disconnect the power adapter.
2. (Authorized technician step) Remove base cover and battery.
3. Press and hold the power button for 20 seconds to drain flea power.
4. Reassemble and reconnect the power adapter, then turn on the computer.
**Source:** Chapter 8, "Drain flea power (perform hard reset)," Page 102-103.
Note: Step 2 is explicitly marked in the manual as intended for authorized service technicians only.

## Physical Reference: Capacitive Function Row
The top row of the keyboard is a capacitive touch panel (not physical keys) that displays either standard F1-F12 functions or media/display controls. Press and hold **fn** to switch between the two sets. Press **fn + esc** to lock the current mode.
**Source:** Chapter 1, "Top view," Figure 3, Page 6.

---

## Known Gap in This Manual (Disclosed Honestly)
The manual does **not** provide a consumer walkthrough for "no networks visible in Windows" or "forget/reconnect network" — that lives in separate Dell Support knowledge-base articles, not this PDF. It also does not specify which icon on the capacitive touch row controls WiFi on/off — only that the row exists and toggles via `fn`.

**If retrieved documentation does not cover a specific WiFi symptom, the assistant should say so explicitly and recommend Dell Support rather than guessing a key combination.**
**Source:** Chapter 9, "Getting help and contacting Dell," Page 104.
