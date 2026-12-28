import os, subprocess, sys, time, traceback
import pyautogui as pg
import win32con, win32gui
from pywinauto import Desktop

os.makedirs("out", exist_ok=True)
pg.FAILSAFE = False
n = 0


def shot(name):
    global n
    n += 1
    pg.screenshot(f"out/{n:02d}-{name}.png")


def tree(name):
    with open(f"out/tree-{name}.txt", "w", encoding="utf-8") as f:
        for w in Desktop(backend="uia").windows():
            f.write(f"## {w.window_text()} {w.class_name()} {w.rectangle()}\n")
            if w.class_name() in ("Progman", "Shell_TrayWnd"): continue
            try:
                for d in w.descendants():
                    f.write(f"  {d.element_info.control_type} | {d.window_text()!r} | {d.rectangle()}\n")
            except Exception as e: f.write(str(e))


def find(text, kinds=None, seconds=15):
    end = time.time() + seconds
    while time.time() < end:
        for w in Desktop(backend="uia").windows():
            if w.class_name() in ("Progman", "Shell_TrayWnd"): continue
            try:
                for d in w.descendants():
                    if d.window_text().strip() == text and (not kinds or d.element_info.control_type in kinds):
                        r = d.rectangle()
                        if r.width() > 0: return r
            except Exception: pass
        time.sleep(.4)
    shot("missing"); tree("missing"); raise Exception("missing " + text)


def go(r, click=1, t=.8):
    pg.moveTo((r.left + r.right) // 2, (r.top + r.bottom) // 2, t, pg.easeInOutQuad)
    time.sleep(.35)
    if click: pg.click(clicks=click, interval=.12)


def visible():
    found = []
    win32gui.EnumWindows(lambda h, _: found.append(h) if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h) else None, None)
    return found


try:
    for h in visible():
        c = win32gui.GetClassName(h)
        if c == "#32770": win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
        elif c not in ("Progman", "Shell_TrayWnd", "WorkerW"): win32gui.ShowWindow(h, win32con.SW_MINIMIZE)
    base = os.path.expandvars(r"%LocalAppData%\OpenKogamaLauncher\current")
    print(os.listdir(base))
    exe = [f for f in os.listdir(base) if f.lower().endswith(".exe") and "launcher" in f.lower()][0]
    old = visible()
    subprocess.Popen([os.path.join(base, exe)], cwd=base)
    time.sleep(15)
    shot("start"); tree("start")
    for h in visible():
        if h not in old: print(win32gui.GetWindowText(h), win32gui.GetClassName(h), win32gui.GetWindowRect(h))
    main = [h for h in visible() if win32gui.GetWindowText(h) == "OpenKogama"][0]
    win32gui.ShowWindow(main, win32con.SW_MAXIMIZE)
    pg.moveTo(640, 500)
    time.sleep(2)
    rec = subprocess.Popen("ffmpeg -y -v error -f gdigrab -framerate 30 -i desktop -c:v libx264 -crf 12 -preset veryfast -pix_fmt yuv420p out/screen.mp4", stdin=subprocess.PIPE)
    time.sleep(3)
    try:
        go(find("File", ("MenuItem",)))
        time.sleep(1.5); shot("menu"); tree("menu")
        go(find("Server and plugins...", ("MenuItem",)))
        time.sleep(2.5); shot("server"); tree("server")
        go(find("Plugins", ("TabItem", "Button", "ListItem", "RadioButton", "CheckBox")))
        time.sleep(2.5); shot("plugins"); tree("plugins")
        go(find("Add plugin...", ("Button",)))
        time.sleep(3); shot("dialog"); tree("dialog")
        pg.hotkey("alt", "d"); time.sleep(.4); pg.write("Downloads\n", interval=.03); time.sleep(2); shot("downloads"); tree("downloads")
        go(find("kogablocks.zip", ("ListItem", "Edit", "DataItem")), 2)
        time.sleep(5); shot("added"); tree("added")
        time.sleep(3)
    finally:
        rec.communicate(b"q")
except Exception:
    traceback.print_exc(); shot("error"); tree("error")
