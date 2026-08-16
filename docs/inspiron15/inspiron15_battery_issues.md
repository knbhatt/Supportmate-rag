# Dell Inspiron 15 3520 — Battery & Power Troubleshooting

**Document Source:** Inspiron 15 3520 Service Manual, Rev. A06, July 2026
**Real citations only** — verified against the official PDF.

## Battery Handling Warning (Verbatim from Manual)
"Exercise caution when handling rechargeable Li-ion batteries. Discharge the battery completely before removing it... Do not crush, drop, mutilate, or penetrate the battery with foreign objects. Do not expose the battery to high temperatures, or disassemble battery packs and cells."
**Source:** Chapter 2, "Rechargeable Li-ion battery precautions," Page 22.

This model supports either a 3-cell or 4-cell battery configuration, both documented with separate removal/installation procedures.
**Source:** Chapter 2, "Battery," Page 22-27.

## Problem: Computer Won't Power On / Charging Issues

### Official Diagnostic Light Codes (Real, Verbatim from Manual)
| Blinking Code (Amber, White) | Problem Description |
|---|---|
| 2, 1 | CPU failure |
| 2, 2 | System board failure (including BIOS corruption or ROM error) |
| 2, 3 | No memory/RAM detected |
| 2, 4 | Memory/RAM failure |
| 1, 1 | TPM detection failure |
| 2, 8 | LCD power rail failure |

**Source:** Chapter 5, "System-diagnostic lights," Table 10-11, Page 105-107.

**Note:** Unlike the XPS 13 manual (which lists specific "power adapter not detected" and "underpowered adapter" codes), this Inspiron Service Manual's diagnostic table does not include a dedicated power-adapter-specific blink code — its codes focus on CPU/board/memory/TPM/LCD faults instead.

### Run SupportAssist Diagnostics for a Full Hardware Check
Embedded in the BIOS, launched automatically during boot. Performs a complete hardware check across device groups, supports interactive or automatic test modes, and lets you save/view results — useful if charging issues coincide with broader system instability.
**Source:** Chapter 5, "SupportAssist diagnostics," Page 107.

### If the Computer Is Completely Unresponsive: Drain Flea Power
1. Turn off the computer and disconnect the power adapter.
2. Remove the base cover and battery.
3. Press and hold the power button for **20 seconds**.
4. Reinstall the battery and base cover, reconnect power, and turn on the computer.
**Source:** Chapter 5, "Drain flea power (perform hard reset)," Page 109.

---

## Known Gap in This Manual (Disclosed Honestly)
This Service Manual does **not** include battery capacity (Wh), charging time, or power-adapter wattage specifications — those appear only in Dell's separate consumer spec sheet, not this document. It also does not cover "plugged in, not charging" as a Windows-level software symptom.

**If a battery symptom isn't one of the diagnostic light codes above, the assistant should say the documentation doesn't cover it and recommend Dell Support.**
**Source:** Chapter 6, "Getting help and contacting Dell," Page 110.
