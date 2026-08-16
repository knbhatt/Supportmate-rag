# Dell XPS 13 9350 — Display & Screen Troubleshooting

**Document Source:** XPS 13 9350 Owner's Manual, Rev. A03, July 2026
**Real citations only** — verified against the official PDF.

## Display Specifications
Available panel options: Full HD+ (FHD+), Quad HD+ (QHD+), or OLED — all Eyesafe, low blue light, Wide Viewing Angle (WVA) panel technology. Touch is available on QHD+ and OLED options, not on FHD+.
**Source:** Chapter 3, "Display," Table 17, Page 20-21.

An **ambient-light sensor** on the front of the laptop detects surrounding light levels and automatically adjusts both the keyboard backlight and display brightness.
**Source:** Chapter 1, "Front view," Figure 4, Page 7.

## External Display Support (Real Port Specs)
Both the left and right Thunderbolt 4 (USB-C) ports support DisplayPort 1.4 and external display connection (with a USB-C to DisplayPort adapter, sold separately). Thunderbolt 4 supports up to **three 4K displays, one 5K display, or one 8K display** (with internal display off), at data rates up to 40 Gbps.
**Source:** Chapter 1, "Right view" / "Left view," Figure 1-2, Page 5.

## Problem: Screen Flickering, Distortion, Fuzzy Image, Lines, or Color Fade

### Official Procedure: LCD Built-In Self-Test (LCD-BIST)
This is Dell's official diagnostic tool to determine whether a screen abnormality is caused by the LCD panel itself or by the graphics card/software:
1. Turn off the computer.
2. Disconnect all peripherals. Connect only the AC adapter (charger).
3. Ensure the screen is clean (no dust on the surface).
4. Press and hold the **D key** and press the **power button** to enter LCD-BIST mode.
5. If no failure is detected, the LCD will cycle through solid color test screens for 30 seconds, then turn off.
6. If a failure is detected, the battery-status light flashes an error code.
**Source:** Chapter 8, "LCD Built-in Self-Test (LCD-BIST)," Page 100-101.

### Full Hardware Check via SupportAssist
For persistent display issues not resolved by LCD-BIST alone:
1. Press **F12** as the Dell logo appears during boot.
2. Select **Diagnostics** to run SupportAssist — a complete embedded hardware check covering the display and other components.
**Source:** Chapter 8, "SupportAssist diagnostics" description, Page 99.

### Diagnostic Light Codes Relevant to Display
| Blinking Code | Problem Description |
|---|---|
| 2,7 | Check that the display cable is properly connected |
| 2,8 | Failure on the LCD power rail of the system board — no power supplied to LCD |

**Source:** Chapter 8, "System-diagnostic lights," Table 44, Page 100.

**Interpretation for the user:** Run LCD-BIST first. If the screen shows clean solid colors during the test, the panel itself is healthy and the issue is likely a driver/software setting. If distortion appears even during LCD-BIST, this points to a hardware fault — contact Dell Support.

---

## Known Gap in This Manual (Disclosed Honestly)
The manual does **not** document Windows brightness slider navigation or which specific icon on the capacitive touch row controls brightness — only that the row exists and toggles via `fn` (Chapter 1, Page 6). It also does not cover step-by-step "external monitor not detected" troubleshooting — only the physical port capabilities are documented.

**If a display symptom isn't screen distortion/flicker covered by LCD-BIST, the assistant should say so and recommend Dell Support.**
**Source:** Chapter 9, "Getting help and contacting Dell," Page 104.
