# android-pattern-unlock
Unlock Android 11 pattern login with dead touch&amp;screen
*Created with AI and verified as hobby developer. But it saved my data.*

# Blind Android Pattern Unlock & Data Recovery via USB OTG (`scrcpy --otg`)

Recover data from an Android phone (verified on **Xiaomi Mi 9 Lite / MIUI**, `1080 × 2340`) with a dead display and non-working touchscreen when **USB debugging is already enabled** (`unauthorized` in `adb devices`).

*Best to have a working phone (same type and brand) to verify the exact inputs.*

---

## 🧠 Key Technical Findings

1. **USB HID Single-Step Clamping (`±127` Packet Limit):**
   Sending a large relative mouse jump in a single `moveRel()` call hits the 8-bit signed USB HID packet limit (`-127` to `+127`) or `scrcpy` window capture boundary, leaving the cursor stuck near the bottom-left corner.
   * **Fix:** Split every movement—corner slams and jumps to the starting dot—into small incremental steps (`smooth_move` with ≤ `60` units per packet).
2. **Windows DPI Scaling & Pointer Acceleration Distortion:**
   Windows mouse acceleration (*"Enhance pointer precision"*) and display scaling (`125%` / `150%`) distort relative mouse deltas.
   * **Fix:** Set Windows display scaling to **100%** and uncheck **Enhance pointer precision** in Windows Mouse Properties before running.
3. **Exact Screen Wake & `Space` Key Behavior on MIUI:**
   * Plugging in the USB cable turns the display **on**. Pressing the physical **Power button** once puts it back to **sleep**.
   * Starting the script and immediately pressing the **Power button** once wakes the display right before `scrcpy --otg` captures input, and pressing `Space` cleanly opens the pattern grid without needing an upward swipe.
4. **Haptic Vibration vs. Lockout Counter:**
   Touching **even 1 dot** triggers a short haptic tick on MIUI, while Android only counts an attempt toward the **5-attempt lockout limit** once **4 or more dots** are connected. After 5 failed 4+ dot attempts, MIUI triggers a 30-second (escalating) lockout timer where pattern input is temporarily ignored.

---

## 🛠️ Prerequisites

1. **Windows PC** with Python 3 installed.
2. **`pydirectinput`** library:
   ```bash
   pip install pydirectinput
   ```
3. **[`scrcpy` v5.0.1+](https://github.com)** (`scrcpy-win64-v5.0.1`).
4. **Windows Mouse & Display Settings:**
   * Set Display Scale to **100%**.
   * Open **Mouse Properties → Pointer Options** and uncheck **Enhance pointer precision**.

---

## 📜 Scripts

### Script 1: `unlock_pattern-and-enable_mtp.py` (Pattern Unlock + Enable File Transfer / MTP)
Edit the `moves` list to match your own `3 × 3` pattern (`1` = top-left, `5` = center, `9` = bottom-right). The sanitized example attached traces **`5 → 4 → 7 → 1 → 8 → 2`**, then sends **`Up → Up → Up → Down → Space`** to switch USB mode to File Transfer (MTP).

---

### Script 2: `autorize-device.py` (Archive Old Keys, Re-Trigger Prompt & Authorize ADB)
Once the phone is unlocked and MTP is enabled (and you have closed the first `scrcpy --otg` window), run this script to archive old `adbkey` files, re-trigger the **"Allow USB debugging?"** pop-up, accept it with **`Tab → Tab → Enter`**, and confirm `device` status.

### Additional script: `vibrate.py`
If your phone is muted and you think that sound would be useful, I attached also a script which can be used to switch the bell icon on power hold menu.

---

## 🖥️ Mirroring & Full-Speed Data Backup (Once Authorized)

* **Mirror & Control via UHID (`--mouse=uhid`):**
  MIUI blocks standard `scrcpy` touch clicks unless *"USB debugging (Security settings)"* is enabled (which requires a Mi Account login). Use UHID mouse/keyboard mode at default resolution:
  ```bash
  scrcpy.exe --mouse=uhid --keyboard=uhid --stay-awake
  ```
* **Pull All User Data via ADB:**
  ```bash
  mkdir C:\Phone_Backup
  adb.exe pull /sdcard/DCIM C:\Phone_Backup\DCIM
  adb.exe pull /sdcard/Pictures C:\Phone_Backup\Pictures
  adb.exe pull /sdcard/Download C:\Phone_Backup\Download
  adb.exe pull /sdcard/Documents C:\Phone_Backup\Documents
  adb.exe pull /sdcard/MIUI C:\Phone_Backup\MIUI
  adb.exe pull /sdcard/Android/media/com.whatsapp C:\Phone_Backup\WhatsApp_Media
  ```
