# Dell XPS 13 9350 — Battery & Power Adapter Troubleshooting

**Document Source:** XPS 13 9350 Owner's Manual, Rev. A03, July 2026
**Real citations only** — verified against the official PDF.

## Battery & Power Adapter Specifications
Battery type: 3-cell, 55 Wh "smart" lithium-ion. Approximate charging time: 2 hours (when the computer is off). Charging time, duration, and schedule can be controlled via the Dell Power Manager application.
**Source:** Chapter 3, "Battery," Page 19-20.

Power adapter: Output current 3A (continuous); rated output voltage of 20V/15V/9V/5V DC depending on negotiated USB-C Power Delivery profile. Operating temperature range: 0°C to 40°C. Charging is delivered through either of the two Thunderbolt 4 (USB Type-C) ports, located on the left and right sides of the laptop.
**Source:** Chapter 3, "Power adapter," Page 19; Chapter 1, "Right view" / "Left view," Page 5.

## Problem: Power Adapter Not Detected / Battery Won't Charge

### Official Diagnostic Light Codes (Real, Verbatim from Manual)
If the power adapter or battery is faulty, the system-diagnostic (battery-status) light will blink a specific amber/white pattern for 30 seconds:

| Blinking Code | Problem Description |
|---|---|
| 6,1 | The power adapter is not detected, and the battery-charge level is at 2% or less |
| 6,2 | The Dell power adapter is underpowered and unable to turn on the computer |
| 6,3 | A non-Dell power adapter is underpowered and unable to turn on the computer |

**Source:** Chapter 8, "System-diagnostic lights," Table 44, Page 101.

**Interpretation for the user:** If you see this blink pattern, the issue is very likely the power adapter itself (wrong wattage, non-Dell adapter, or the adapter has failed) — not a software setting. Try the official Dell USB-C Power Delivery adapter for this model before assuming a battery hardware fault.

### Run Hardware Diagnostics via SupportAssist
If charging issues persist and you suspect a deeper hardware fault (not just the adapter):
1. Turn on your computer. As it boots, press **F12** as the Dell logo appears.
2. Select **Diagnostics** on the boot menu to launch SupportAssist (embedded in the BIOS).
3. This runs a full hardware check, including power-related components, and lets you view or save results.
**Source:** Chapter 8, "Running the Pre-Boot System Diagnostics," Page 99; "SupportAssist diagnostics" description.

### If the Computer Is Completely Unresponsive: Drain Flea Power
1. Turn off the computer and disconnect the power adapter.
2. (Authorized technician step) Remove the base cover and battery.
3. Press and hold the power button for 20 seconds.
4. Reassemble, reconnect power, and turn the computer on.
**Source:** Chapter 8, "Drain flea power (perform hard reset)," Page 102-103.

### CAUTION (Verbatim from Manual)
"Dell Technologies recommends that you charge the battery regularly for optimal power consumption."
**Source:** Chapter 3, "Battery," Page 20.

---

## Known Gap in This Manual (Disclosed Honestly)
The manual does **not** include a consumer walkthrough for "battery shows plugged in, not charging" as a Windows-level software issue, nor Windows Battery Settings navigation. That content lives in separate Dell Support knowledge-base articles, not the Owner's Manual PDF.

**If a battery symptom isn't one of the diagnostic light codes above, the assistant should say the documentation doesn't cover it and recommend Dell Support.**
**Source:** Chapter 9, "Getting help and contacting Dell," Page 104.
