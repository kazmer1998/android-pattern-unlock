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
