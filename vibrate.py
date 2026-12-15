import time
import os
import subprocess
import pydirectinput

pydirectinput.PAUSE = 0.005
SCRCPY_PATH = os.path.expanduser(r"~\Desktop\scrcpy-win64-v5.0.1\scrcpy.exe")

SCALE = 0.62

OFFSET_X = int(390 * SCALE)   # 
OFFSET_Y = int(800 * SCALE)   # 

def smooth_move(dx, dy, steps=15, delay=0.005):
    sent_x, sent_y = 0, 0
    for i in range(1, steps + 1):
        target_x = round(dx * i / steps)
        target_y = round(dy * i / steps)
        pydirectinput.moveRel(target_x - sent_x, target_y - sent_y, relative=True)
        sent_x, sent_y = target_x, target_y
        time.sleep(delay)

print("1. Press VOLUME UP on phone now so screen is awake")
print("2. CLICK INSIDE THE SCRCPY WINDOW NOW!")
proc = subprocess.Popen([SCRCPY_PATH, "--otg"])

for i in range(4, 0, -1):
    print(f"Starting in {i}...")
    time.sleep(1)


for _ in range(25):
    pydirectinput.moveRel(-60, 100, relative=True)

# 4. Move to
print("hold button now!")
time.sleep(4)
smooth_move(OFFSET_X, -(OFFSET_Y), steps=15, delay=0.005)
time.sleep(0.15)
pydirectinput.mouseDown()
time.sleep(0.2)
pydirectinput.mouseUp()
print("Done!")
