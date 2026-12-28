import os, subprocess, sys, time
import pyautogui as pg
import win32con, win32gui

os.makedirs("out", exist_ok=True)
pg.FAILSAFE = False
print(pg.size())
start = 0
marks = open("out/marks.txt", "w")


def mark(name):
    marks.write(f"{time.time() - start:.2f} {name}\n")
    marks.flush()
    pg.screenshot(f"out/{name}.png")


def windows():
    found = []
    win32gui.EnumWindows(lambda h, _: found.append(h) if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h) else None, None)
    return found


def wait(old, seconds=20):
    end = time.time() + seconds
    while time.time() < end:
        new = [h for h in windows() if h not in old]
        if new:
            time.sleep(1)
            print(win32gui.GetClassName(new[0]), win32gui.GetWindowText(new[0]))
            return new[0]
        time.sleep(.2)
    pg.screenshot("out/failed.png")
    sys.exit("no window")


def place(h, x, y, w, hh):
    win32gui.ShowWindow(h, win32con.SW_RESTORE)
    win32gui.MoveWindow(h, x, y, w, hh, True)


def front(h):
    pg.press("alt")
    win32gui.SetForegroundWindow(h)
    time.sleep(.5)


def build():
    pg.write("dotnet build", interval=.09)
    time.sleep(.6)
    pg.press("enter")


for h in windows():
    print("open:", win32gui.GetClassName(h), win32gui.GetWindowText(h))
    if win32gui.GetClassName(h) not in ("Progman", "Shell_TrayWnd", "WorkerW"):
        if win32gui.GetClassName(h) == "#32770":
            win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
        else:
            win32gui.ShowWindow(h, win32con.SW_MINIMIZE)

old = windows()
os.startfile("C:\\clone")
folder = wait(old)
place(folder, 0, 0, 1280, 672)
pg.moveTo(900, 520)
time.sleep(2)
rec = subprocess.Popen("ffmpeg -y -v error -f gdigrab -framerate 30 -i desktop -c:v libx264 -crf 12 -preset veryfast -pix_fmt yuv420p out/screen.mp4", stdin=subprocess.PIPE)
start = time.time()
time.sleep(4)
mark("1-folder")
pg.moveTo(640, 62, 1.2, pg.easeInOutQuad)
time.sleep(.5)
mark("2-address")
pg.hotkey("ctrl", "l")
time.sleep(1.2)
pg.write("cmd", interval=.25)
time.sleep(1.5)
mark("3-cmd")
old = windows()
pg.press("enter")
console = wait(old)
place(console, 60, 90, 1160, 560)
front(console)
time.sleep(2.5)
mark("4-black")
build()
time.sleep(30)
mark("5-built")
old = windows()
subprocess.Popen(["notepad", "C:\\clone\\clone.cs"])
note = wait(old)
place(note, 0, 0, 1280, 672)
front(note)
time.sleep(3)
mark("6-notepad")
for _ in range(5):
    pg.press("down")
    time.sleep(.12)
pg.press("end")
time.sleep(1)
for _ in range(2):
    pg.press("backspace")
    time.sleep(.25)
pg.write("50", interval=.3)
time.sleep(1)
pg.hotkey("ctrl", "s")
time.sleep(1.5)
mark("7-edited")
front(console)
pg.write("cls\n")
time.sleep(1)
build()
time.sleep(12)
mark("8-failed")
front(note)
time.sleep(1.5)
pg.write(";")
time.sleep(1)
pg.hotkey("ctrl", "s")
time.sleep(1.5)
mark("9-fixed")
front(console)
pg.write("cls\n")
time.sleep(1)
build()
time.sleep(12)
mark("10-works")
rec.communicate(b"q")
plugins = os.path.expandvars(r"%LocalAppData%\OpenKogama\OpenKogama Launcher\server\plugins")
print(os.listdir(plugins))
