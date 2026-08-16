# Dell XPS 13 9350 — Audio & Sound Troubleshooting

**Document Source:** XPS 13 9350 Owner's Manual, Rev. A03, July 2026
**Real citations only** — verified against the official PDF.

## Audio Specifications (Verbatim from Manual)
Speaker configuration: two tweeter speakers + two woofer speakers (4 total). External-speaker amplifier supported. Speaker output: 2W+2W (tweeter), 2W+2W (woofer) average; 2.5W+2.5W peak per pair. Microphone: dual digital-array microphones, located on the top view of the laptop near the hinge — used for audio recording and voice calls. External volume is controlled via keyboard shortcut controls.
**Source:** Chapter 3, "Audio," Table 9, Page 15-16; Chapter 1, "Top view," Figure 3, Page 6.

## Problem: No Sound / Distorted Audio / Microphone Issues

### What the Manual Confirms
- Volume is adjustable via keyboard shortcuts (the manual does not specify exact F-key numbers in extractable text — the top row is a capacitive touch panel toggled by `fn`; press `fn+esc` to lock the current mode).
- The system has 2 built-in digital-array microphones, not a single microphone, positioned at the top of the keyboard deck.

**Source:** Chapter 3, "Audio," Page 15-16; Chapter 1, "Top view," Page 6.

### If Audio Issues Coincide With a Hardware/System Fault
Run Motherboard Built-In Self-Test (M-BIST) to rule out a system board issue:
1. Ensure the computer is powered off.
2. Press and hold both the **M key** and the **power button** to initiate M-BIST.
3. Battery-status light behavior: **Off** = no fault detected. **Amber and White** = system board problem detected (a specific error code will blink for 30 seconds).
**Source:** Chapter 8, "Motherboard Built-In Self-Test (M-BIST)," Page 99-100.

### Full Hardware Check via SupportAssist
For persistent audio issues not resolved by basic checks:
1. Press **F12** as the Dell logo appears during boot.
2. Select **Diagnostics** to run the embedded SupportAssist hardware check, which covers audio components among others. You can run tests interactively and view detailed results for failed devices.
**Source:** Chapter 8, "SupportAssist diagnostics" description, Page 99.

---

## Known Gap in This Manual (Disclosed Honestly)
The Owner's Manual does **not** include a consumer walkthrough for "no sound," "microphone not detected in Windows," or Windows Sound Settings/Volume Mixer navigation. It also does not document a headphone jack — this model uses Thunderbolt 4/USB-C ports only (both left and right side), so headphone troubleshooting steps referencing a 3.5mm jack do not apply to this exact model.

**If an audio symptom isn't covered above, the assistant should say the documentation doesn't cover it and recommend Dell Support rather than guessing Windows menu paths.**
**Source:** Chapter 9, "Getting help and contacting Dell," Page 104.
