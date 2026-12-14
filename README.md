# Sparkle Keys ✨ Typing Tutor

A friendly, installed-on-your-computer typing tutor for kids, in the spirit of the
classic DOS-era *Mavis Beacon Teaches Typing* and today's typing.com. It's designed to
appeal to elementary-school kids (especially girls): unicorns, mermaids, kittens, fairy
gardens, starry skies, cute animal buddies, stickers and confetti.

![Typing lesson with helper hands](docs/typing_mid.png)

## Features

- **Helper hands on screen.** Two cartoon hands sit under the keyboard. The finger you
  need lights up and stretches toward its key, and each fingernail is painted the same
  colour as the keys that finger presses. For capitals, the opposite pinky lights up on Shift.
- **Colour-coded keyboard.** The next key is highlighted, a wrong key flashes red, and
  F and J have their little bumps.
- **36 lessons in 7 units:** Home Row Hearts → Top Row Rainbows → Bottom Row Butterflies →
  Capital Sparkles (Shift) → Punctuation Party → Number Fun → Story Time (10 short stories
  about unicorns, mermaids, a kitty bakery, a space explorer, soccer, ballet, a science fair…).
  Drills are regenerated on each try and only use keys you've already learned.
- **Stars and unlocking.** You pass a lesson with 80% accuracy. You get 2 stars at 90%,
  and 3 stars at 96% accuracy plus the lesson's speed goal. Passing a lesson unlocks the next one.
- **Tricky Keys practice.** The app tracks accuracy for every key and builds custom
  drills for the keys you miss most.
- **20 collectible stickers** for milestones (first lesson, 100% accuracy, 3-day streak, speed goals…).
- **Two games:** *Bubble Pop* (type the letters in the bubbles before they float away)
  and *Rainbow Race* (race three animal buddies by typing words).
- **Progress page** with a speed chart, a keyboard "heat map" of each key's accuracy,
  and a sticker book.
- **Multiple players on one install.** Each player has their own name, animal buddy,
  theme, settings and saved progress. Progress saves automatically after every lesson and game.
- **Five themes:** Unicorn Rainbow, Mermaid Lagoon, Kitty Cafe, Fairy Garden and Starry Night.
- **Settings for each player:** show or hide the hands and keyboard, finger colours,
  a beep on mistakes, helper-hand skin tone, and "unlock all lessons" for grown-ups.
- Long pauses (over 4 seconds) don't count against speed, so taking a break is fine.

| | |
|---|---|
| ![Make a player](docs/create.png) | ![Players](docs/profiles_two.png) |
| ![Fairy theme](docs/typing_fairy.png) | ![Sticker book](docs/progress_stickers.png) |
| ![Bubble Pop](docs/bubble.png) | ![Rainbow Race](docs/race.png) |

## Installing

Sparkle Keys needs only **Python 3.8+**. It uses the built-in Tkinter toolkit and has no
other dependencies, art files or internet access.

### Windows
1. Install Python 3 from <https://www.python.org/downloads/>. The standard installer includes Tkinter.
2. Download or clone this folder and double-click **`Sparkle Keys (Windows).bat`**.

### macOS
1. Install Python 3 from <https://www.python.org/downloads/>. The python.org installer includes Tkinter.
2. Double-click **`Sparkle Keys (Mac).command`**. The first time, you may need to right-click it and choose *Open*.

### Linux
```bash
sudo apt install python3-tk
```
```bash
./sparklekeys-linux.sh
```

### Optional: install it as a command
```bash
pip install .
```
```bash
sparklekeys
```

## Visual Studio (run, debug and build the .exe)

The repository includes **`SparkleKeys.sln`**, a Visual Studio solution with a Python project.

**One-time setup**
1. Install Visual Studio 2022 (Community is free). In the Visual Studio Installer, tick the
   **Python development** workload.
2. Install Python 3 from <https://www.python.org/downloads/> (3.10 or newer is recommended).
   Keep "tcl/tk and IDLE" ticked, because the app needs Tkinter. It's simplest to also tick
   "Add python.exe to PATH".
3. Open `SparkleKeys.sln`. In **Solution Explorer → Python Environments**, make sure a Python 3 environment is selected.

**Run / debug:** press **F5** (or Ctrl+F5 to run without debugging). Breakpoints work in any
`.py` file. A console window opens alongside the app so that error messages are visible.
`run_sparklekeys.py` is the startup file.

**Build `SparkleKeys.exe`**, using either of these:
- Set the configuration dropdown to **Release** and choose **Build → Build Solution**
  (Ctrl+Shift+B). The build runs `build_exe.bat`, which uses the `py`/`python` on your PATH.
- Or right-click the **SparkleKeys** project → **Python → Build SparkleKeys.exe**. This uses
  the environment selected in Visual Studio, and Visual Studio offers to install PyInstaller if it's missing.

The result is **`dist\SparkleKeys.exe`**: a single file of about 12 MB, with the app icon
and no console window. It runs on any 64-bit Windows 10/11 PC without Python installed, so
you can copy it to a USB stick, a desktop or another computer. PyInstaller is installed
automatically the first time you build. Each child's saved progress stays in
`%APPDATA%\SparkleKeys\`, so replacing the .exe with a newer build keeps everyone's progress.

**Without Visual Studio:** double-click `build_exe.bat`, or run `python build_exe.py`.

**Tests:** open **Test → Test Explorer** to run the unit tests in `tests/`.

> Antivirus tools sometimes flag new, unsigned PyInstaller .exe files. If that happens,
> add an exception for the file or code-sign it.

## Where progress is saved

All players live in one `profiles.json` file (a `.bak` copy of the previous save is kept too):

| System  | Location |
|---------|----------|
| Windows | `%APPDATA%\SparkleKeys\` |
| macOS   | `~/Library/Application Support/SparkleKeys/` |
| Linux   | `~/.local/share/SparkleKeys/` |

To use a different folder (for example, a USB stick), run `sparklekeys --data-dir PATH` or set
the `SPARKLEKEYS_HOME` environment variable. If the save file is ever damaged, the app
keeps the damaged copy and starts fresh instead of crashing.

## Keyboard shortcuts

- **Enter** on the home screen starts the next lesson. On the results screen it starts the next lesson (or tries again).
- **Esc** leaves a lesson or game.
- **Space** starts a game.

## Development

```bash
python -m unittest discover -s tests
```
```bash
python tests/gui_smoke.py /tmp/shots
```
The second command drives every screen and saves screenshots. It needs a display and ImageMagick.

Project layout:

```
sparklekeys/
  app.py            main window, screen switching
  lessons.py        curriculum, word bank, drill generator
  fingers.py        QWERTY layout and finger map
  stats.py          speed / accuracy / stars
  storage.py        multi-player save file
  rewards.py        stickers
  themes.py         colour themes
  art.py            vector drawings (avatars, stickers, decorations)
  keyboard_view.py  on-screen keyboard and helper hands
  ui.py             canvas buttons, cards, base Scene
  scenes/           profiles, home, lesson map, typing, results, progress, settings, games
  assets/           app icon (regenerate with tools/make_icon.py)
SparkleKeys.sln / SparkleKeys.pyproj   Visual Studio solution and project
SparkleKeys.spec / build_exe.py / build_exe.bat   PyInstaller .exe build
```

The layout is US QWERTY.
