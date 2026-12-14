"""Drives every screen of the app and saves screenshots.

Usage (needs a display and ImageMagick's `import`):  python tests/gui_smoke.py OUTPUT_DIR
"""
import os, sys, subprocess, tempfile, random, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tkinter as tk
from sparklekeys.app import App
from sparklekeys.storage import ProfileStore
from sparklekeys import lessons as L

OUT = sys.argv[1]
data = tempfile.mkdtemp()
root = tk.Tk()
store = ProfileStore(data)
app = App(root, store)
errors = []
root.report_callback_exception = lambda *a: (errors.append(a), __import__('traceback').print_exception(*a))

def pump(ms=150):
    end = time.time() + ms/1000
    while time.time() < end:
        root.update()
        time.sleep(0.01)

def shot(name):
    pump(250)
    subprocess.run(["import", "-window", "root", "-crop", "1180x820+0+0", f"{OUT}/{name}.png"], check=True)

class Ev:
    def __init__(self, char, keysym=None, state=0):
        self.char = char; self.keysym = keysym or char; self.state = state

root.geometry("1180x820+0+0")
app.show("profiles"); shot("01_profiles_empty")
app.scene._start_create(); pump()
app.scene.name_var.set("Emma"); app.scene._set_avatar("unicorn"); shot("02_create")
app.scene._create_player(); shot("03_home")
uid = app.user_id
u2 = store.add_user("Lily", "bunny", "mermaid")
app.show("lessons"); shot("04_lessons")
lesson = L.ALL_LESSONS[0]
app.show("typing", lesson=lesson); shot("05_typing_start")
sc = app.scene
for i, ch in enumerate(sc.text[:12]):
    sc.on_key(Ev(ch)); pump(20)
sc.on_key(Ev("x")); pump(30)
shot("06_typing_mid")
for ch in sc.text[sc.session.pos:]:
    sc.on_key(Ev(ch))
pump(1200)
shot("07_results")
assert app.scene.__class__.__name__ == "ResultsScene", app.scene
# capitals lesson typing screen in another theme
store.update_settings(uid, theme="space")
app.show("typing", lesson=L.LESSON_BY_ID["shift3"]); shot("08_typing_shift_space")
store.update_settings(uid, theme="fairy", skin="#a8714a")
app.show("typing", lesson=L.LESSON_BY_ID["top1"]); 
for ch in app.scene.text[:3]: app.scene.on_key(Ev(ch))
shot("09_typing_fairy")
# fake some history
for i in range(12):
    l = L.ALL_LESSONS[i]
    store.record_lesson(uid, l.id, 5+i*1.3, 88+i, 60, 150, 1+(i%3), {"a":20,"s":15,"e":10}, {"e":3,"s":1})
store.update_settings(uid, theme="kitty")
app.show("home"); shot("10_home_progress")
app.show("lessons"); shot("11_lessons_progress")
app.show("progress"); shot("12_progress_speed")
app.scene._set_tab("keys"); shot("13_progress_keys")
app.scene._set_tab("stickers"); shot("14_progress_stickers")
app.show("settings"); shot("15_settings")
app.show("games"); shot("16_games")
app.show("bubble"); app.scene.start(); pump(3000)
b = app.scene.bubbles
if b: app.scene.on_key(Ev(b[0]["letter"]))
shot("17_bubble")
app.scene.lives = 0; pump(300); shot("18_bubble_over")
app.show("race"); app.scene.countdown(); pump(3000)
sc = app.scene
for ch in sc.text[:20]: sc.on_key(Ev(ch)); pump(30)
shot("19_race")
for ch in sc.text[sc.session.pos:]: sc.on_key(Ev(ch))
pump(300); shot("20_race_over")
store.update_settings(uid, theme="mermaid")
app.logout(); shot("21_profiles_two")
# window resize small
root.geometry("980x720"); pump(300)
app.login(uid); app.show("typing", lesson=L.LESSON_BY_ID["story1"]); shot("22_small_typing")
# reload store from disk
s2 = ProfileStore(data)
print("users:", [u["name"] for u in s2.users()], "stickers:", s2.get(uid)["stickers"])
print("ERRORS:", len(errors))
root.destroy()
sys.exit(1 if errors else 0)
