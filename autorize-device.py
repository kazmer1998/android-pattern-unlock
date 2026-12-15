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
