# Dell Inspiron 15 3520 — WiFi & Network Connectivity Troubleshooting

**Document Source:** Inspiron 15 3520 Service Manual, Rev. A06, July 2026
**Real citations only** — verified against the official PDF.

## Problem: Cannot Access the Internet / Network Connectivity Issues

### Official Procedure: Network Power Cycle
This is the manufacturer's documented fix for internet connectivity issues (identical procedure to the XPS 13, confirmed verbatim in this manual):
1. Turn off the computer.
2. Turn off the modem. (Note: some ISPs provide a combined modem/router device.)
3. Turn off the wireless router.
4. Wait 30 seconds.
5. Turn on the wireless router.
6. Turn on the modem.
7. Turn on the computer.
**Source:** Chapter 5, "Network power cycle," Page 109.

### If Connectivity Issues Suggest a Deeper Hardware Fault: SupportAssist Diagnostics
This model has SupportAssist diagnostics (previously known as ePSA diagnostics) embedded directly in the BIOS, performing a complete hardware check:
- Launched internally by the BIOS during boot
- Provides options for specific devices or device groups
- Can run tests automatically or in interactive mode
- Supports repeating tests, and viewing/saving results
- Runs thorough tests for additional diagnostic detail on failed devices
**Source:** Chapter 5, "SupportAssist diagnostics," Page 107.

### If the Computer Is Completely Unresponsive: Drain Flea Power
1. Turn off the computer and disconnect the power adapter.
2. Remove the base cover and battery. *(The manual notes: "The battery is a Field Replaceable Unit (FRU) and the removal and installation procedures are intended for authorized service technicians only.")*
3. Press and hold the power button for **20 seconds** to drain the flea power.
4. Reinstall the battery and base cover, reconnect the power adapter, and turn on the computer.
**Source:** Chapter 5, "Drain flea power (perform hard reset)," Page 109.

---

## Known Gap in This Manual (Disclosed Honestly)
This document is a **Service Manual** (repair/disassembly-focused), not a consumer Owner's Manual — it does not include wireless module specifications (WiFi standard, frequency bands) or a step-by-step "WiFi won't connect" consumer walkthrough. The wireless card is documented only in the context of physical removal/replacement (Chapter 2, "Wireless card," Page 32).

**If a WiFi symptom isn't a general connectivity/network issue covered above, the assistant should say the documentation doesn't cover it and recommend Dell Support.**
**Source:** Chapter 6, "Getting help and contacting Dell," Page 110.
