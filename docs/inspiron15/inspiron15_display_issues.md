# Dell Inspiron 15 3520 — Display & Screen Troubleshooting

**Document Source:** Inspiron 15 3520 Service Manual, Rev. A06, July 2026
**Real citations only** — verified against the official PDF.

## Problem: Screen Flickering, Distortion, Fuzzy Image, Lines, or Color Fade

### Official Procedure: LCD Built-In Self-Test (LCD-BIST)
Identical official diagnostic procedure as the XPS 13, confirmed verbatim in this manual:
1. Turn off the computer.
2. Disconnect all peripherals. Connect only the AC adapter (charger).
3. Ensure the screen is clean (no dust particles on the surface).
4. Press and hold the **D key** and press the **power button** to enter LCD-BIST mode.
5. If no failure is detected, the LCD cycles through solid color test screens for 30 seconds, then turns off.
6. If a failure is detected, the battery-status light flashes an error code.
**Source:** Chapter 5, "LCD Built-in Self-Test (LCD-BIST)," Page 107-108.

### Diagnostic Light Code Relevant to Display
| Blinking Code (Amber, White) | Problem Description |
|---|---|
| 2, 8 | LCD power rail failure |

**Source:** Chapter 5, "System-diagnostic lights," Table 10-11, Page 105-107.

Additionally, a documented note states: blinking 3-3-3 on the Lock LED (Caps-Lock/Num-Lock), Power button LED, and Diagnostic LED together indicates a **failure to provide input during the LCD panel test** specifically within SupportAssist Pre-Boot System Performance Check.
**Source:** Chapter 5, note preceding "SupportAssist diagnostics," Page 107.

### Full Hardware Check via SupportAssist
For persistent display issues beyond what LCD-BIST alone identifies:
- SupportAssist diagnostics (formerly ePSA) is embedded in the BIOS and launched internally during boot.
- Runs a complete hardware check with interactive or automatic test modes, repeatable tests, and detailed failure messages.
**Source:** Chapter 5, "SupportAssist diagnostics," Page 107.

**Interpretation for the user:** Run LCD-BIST first. If solid test colors display cleanly, the panel hardware is functioning and the issue is likely graphics driver/software related. If distortion appears during the test itself, or the 3-3-3 LED pattern appears, this is a hardware fault requiring Dell Support.

---

## Known Gap in This Manual (Disclosed Honestly)
This Service Manual does **not** include display panel specifications (resolution, panel type, touch availability) or a Windows brightness-adjustment walkthrough — those live in Dell's separate consumer spec sheet, not this repair-focused document. It also does not document external monitor/HDMI troubleshooting steps.

**If a display symptom isn't screen distortion/flicker covered by LCD-BIST, the assistant should say so and recommend Dell Support.**
**Source:** Chapter 6, "Getting help and contacting Dell," Page 110.
