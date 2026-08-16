# Dell Inspiron 15 3520 — Audio & Sound Troubleshooting

**Document Source:** Inspiron 15 3520 Service Manual, Rev. A06, July 2026
**Real citations only** — verified against the official PDF.

## What the Manual Confirms
The Inspiron 15 3520 has a documented **Speakers** component, covered under hardware removal/replacement procedures (physical location and disassembly only — no audio output specs, wattage, or microphone array details are listed in this Service Manual).
**Source:** Chapter 2, "Speakers," component listing, Page 32 (CRU/FRU list, Page 13).

## Problem: Audio Issues Coinciding With a Hardware/System Fault

### Official Procedure: Motherboard Built-In Self-Test (M-BIST)
If audio failure appears alongside other system instability, this rules out a system board-level fault:
1. Ensure the computer is powered off.
2. Press and hold both the **M key** and the **power button** to initiate M-BIST.
3. Battery-status light: **Off** = no fault detected. **Amber and White blinking** = system board problem (specific error code follows).
**Source:** Chapter 5, "Motherboard Built-In Self-Test (M-BIST)," Page 107.

### Full Hardware Check via SupportAssist
For persistent audio issues not resolved by basic checks:
- SupportAssist diagnostics (formerly ePSA) is embedded in the BIOS, launched internally during boot.
- Performs a complete hardware check across device groups, including audio-related components.
- Supports automatic or interactive test modes, repeatable tests, and detailed results for failed devices.
**Source:** Chapter 5, "SupportAssist diagnostics," Page 107.

---

## Known Gap in This Manual (Disclosed Honestly)
This Service Manual does **not** include audio chip specifications, speaker wattage, microphone type/count, or a "no sound / Windows Volume Mixer" consumer troubleshooting walkthrough — this is a repair/disassembly manual, not a consumer support guide. Unlike the XPS 13 (which documents dual digital-array microphones and a 4-speaker tweeter/woofer configuration), no equivalent audio specification table exists in this document for the Inspiron 15.

**If an audio symptom isn't a hardware/system-board-level fault covered by M-BIST or SupportAssist above, the assistant should say the documentation doesn't cover it and recommend Dell Support rather than guessing Windows menu paths.**
**Source:** Chapter 6, "Getting help and contacting Dell," Page 110.
