# android-pattern-unlock
Unlock Android 11 pattern login with dead touch&amp;screen
*Created with AI and verified as hobby developer. But it saved my data.*

# Blind Android Pattern Unlock & Data Recovery via USB OTG (`scrcpy --otg`)

Recover data from an Android phone (verified on **Xiaomi Mi 9 Lite / MIUI**, `1080 × 2340`) with a dead display and non-working touchscreen when **USB debugging is already enabled** (`unauthorized` in `adb devices`).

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

### Script 1: `1_unlock_and_mtp.py` (Pattern Unlock + Enable File Transfer / MTP)
Edit the `moves` list to match your own `3 × 3` pattern (`1` = top-left, `5` = center, `9` = bottom-right). The sanitized example below traces **`5 → 2 → 3 → 6 → 9 → 8`**, then sends **`Up → Up → Up → Down → Space`** to switch USB mode to File Transfer (MTP).

```python
import time
import os
import subprocess
import pydirectinput

pydirectinput.PAUSE = 0.005
SCRCPY_PATH = os.path.expanduser(r"~\Desktop\scrcpy-win64-v5.0.1\scrcpy.exe")

# Calibrated for 1080 x 2340 MIUI lockscreen (with 3-button navigation bar)
SCALE = 0.62

STEP_X = int(230 * SCALE)
STEP_Y = int(250 * SCALE)
''' Other Mi9 loved this one
OFFSET_X = int(305 * SCALE)   # Dot 5 (Center X)
OFFSET_Y = int(535 * SCALE)   # Dot 5 (Center Y from bottom)
'''
OFFSET_X = int(315 * SCALE)   # Dot 5 (Center X)
OFFSET_Y = int(545 * SCALE)   # Dot 5 (Center Y from bottom)


def smooth_move(dx, dy, steps=15, delay=0.005):
    """Splits relative movements into small packets (< 127 units) to avoid USB HID clamping."""
    sent_x, sent_y = 0, 0
    for i in range(1, steps + 1):
        target_x = round(dx * i / steps)
        target_y = round(dy * i / steps)
        pydirectinput.moveRel(target_x - sent_x, target_y - sent_y, relative=True)
        sent_x, sent_y = target_x, target_y
        time.sleep(delay)

print("1. Connect USB cable (screen wakes), then press POWER button once (screen sleeps).")
print("2. Start script, immediately press POWER button once to wake screen, and CLICK INSIDE SCRCPY WINDOW!")
proc = subprocess.Popen([SCRCPY_PATH, "--otg"])

for i in range(4, 0, -1):
    print(f"Starting in {i}...")
    time.sleep(1)

# 1. Open pattern screen using SPACE
pydirectinput.press('space')
time.sleep(0.7)

# 2. Slam cursor to bottom-left corner (0, 2340) in small steps (< 127 per step)
for _ in range(25):
    pydirectinput.moveRel(-60, 100, relative=True)

# 3. Move to Dot 5 (Center) using smooth_move
smooth_move(OFFSET_X, -OFFSET_Y, steps=15, delay=0.005)
time.sleep(0.15)

# 4. Draw pattern (Sanitized example: 5 -> 2 -> 3 -> 6 -> 9 -> 8)
pydirectinput.mouseDown()
time.sleep(0.1)

''' Other Mi9 loved this one
moves = [
    (-STEP_X-10, 0),            # 5 -> 4
    (0, STEP_Y+20),             # 4 -> 7
    (0, -2 * STEP_Y),        # 7 -> 1
    (STEP_X-30, 2 * STEP_Y),    # 1 -> 8
    (0, -2 * STEP_Y),        # 8 -> 2
]
'''

moves = [
    (-STEP_X-10, 0),            # 5 -> 4
    (0, STEP_Y+20),             # 4 -> 7
    (0, -2 * STEP_Y),        # 7 -> 1
    (STEP_X-30, 2 * STEP_Y),    # 1 -> 8
    (0, -2 * STEP_Y),        # 8 -> 2
]


for dx, dy in moves:
    smooth_move(dx, dy, steps=10, delay=0.006)
    time.sleep(0.06)

pydirectinput.mouseUp()
print("Pattern done! Listen for unlock sound.")
time.sleep(1.5)

# 5. Select File Transfer (MTP) on MIUI 'Use USB for' dialog
print("Sending MTP File Transfer keystrokes (Up x3, Down, Space)...")
for key in ['up', 'up', 'up', 'down', 'space']:
    pydirectinput.press(key)
    time.sleep(0.2)

print("Done! Check Windows File Explorer for Internal Storage, then close scrcpy --otg before Script 2.")
```

---

### Script 2: `2_authorize_adb.py` (Archive Old Keys, Re-Trigger Prompt & Authorize ADB)
Once the phone is unlocked and MTP is enabled (and you have closed the first `scrcpy --otg` window), run this script to archive old `adbkey` files, re-trigger the **"Allow USB debugging?"** pop-up, accept it with **`Tab → Tab → Enter`**, and confirm `device` status.

```python
import time
import os
import shutil
import subprocess
import pydirectinput

pydirectinput.PAUSE = 0.05
SCRCPY_DIR = os.path.expanduser(r"~\Desktop\scrcpy-win64-v5.0.1")
SCRCPY_PATH = os.path.join(SCRCPY_DIR, "scrcpy.exe")
ADB_PATH = os.path.join(SCRCPY_DIR, "adb.exe")
ANDROID_DIR = os.path.expanduser(r"~\.android")

# 1. Stop ADB server
print("1. Stopping ADB server...")
subprocess.run([ADB_PATH, "kill-server"], check=False)
time.sleep(1)

# 2. Archive existing adbkey and adbkey.pub so Android generates a fresh authorization prompt
timestamp = time.strftime("%Y%m%d_%H%M%S")
backup_dir = os.path.join(ANDROID_DIR, f"backup_{timestamp}")
archived = False

for filename in ["adbkey", "adbkey.pub"]:
    src = os.path.join(ANDROID_DIR, filename)
    if os.path.exists(src):
        os.makedirs(backup_dir, exist_ok=True)
        shutil.move(src, os.path.join(backup_dir, filename))
        archived = True

if archived:
    print(f"2. Archived old ADB keys to: {backup_dir}")
else:
    print("2. No existing ADB keys found to archive.")

# 3. Run 'adb devices' to generate new keys and trigger the pop-up on the phone
print("3. Triggering fresh ADB authorization prompt on phone...")
subprocess.run([ADB_PATH, "devices"], check=False)
time.sleep(1.5)

# 4. Open scrcpy --otg and accept the 'Allow USB debugging?' prompt (Tab -> Tab -> Enter)
print("4. Launching scrcpy --otg... CLICK INSIDE THE SCRCPY WINDOW NOW!")
proc = subprocess.Popen([SCRCPY_PATH, "--otg"])

for i in range(4, 0, -1):
    print(f"Sending Tab -> Tab -> Enter in {i}...")
    time.sleep(1)

''' Other Mi9 loved this one
for key in ['tab', 'tab', 'enter']:
    pydirectinput.press(key)
    time.sleep(1)
'''

for key in ['tab', 'tab', 'tab', 'enter']:
    pydirectinput.press(key)
    time.sleep(1)

print("5. Close the scrcpy --otg window now to verify ADB status...")
proc.wait()

# 6. Verify device is now authorized ('device')
result = subprocess.run([ADB_PATH, "devices"], capture_output=True, text=True)
print("\n--- ADB DEVICES OUTPUT ---")
print(result.stdout)
```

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
