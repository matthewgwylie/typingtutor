# Sparkle Keys ✨ Typing Tutor

A friendly, installed-on-your-computer typing tutor for kids, in the spirit of the
classic DOS-era *Mavis Beacon Teaches Typing* and today's typing.com. It's designed to
appeal to elementary-school kids (especially girls): unicorns, mermaids, kittens, fairy
gardens, starry skies, cute animal buddies, stickers and confetti.

![Typing lesson with the hands on the keys](docs/typing_mid.png)

## Features

- **Hands right on the keys.** In the lessons, see-through cartoon hands rest on the
  home row. The finger you need moves onto the key you have to press and glows, and the
  thumbs rest on the space bar. Each fingernail is painted the same colour as the keys
  that finger presses. For capitals, the opposite pinky reaches for Shift. (Settings can
  switch back to the older "hands under the keyboard" view, or hide the hands.)
- **Colour-coded keyboard.** The next key is highlighted, a wrong key flashes red, and
  F and J have their little bumps.
- **Beginner Course: 36 lessons in 7 units.** Home Row Hearts → Top Row Rainbows → Bottom Row
  Butterflies → Capital Sparkles (Shift) → Punctuation Party → Number Fun → Story Time (10 short
  stories about unicorns, mermaids, a kitty bakery, a space explorer, soccer, ballet, a science fair…).
  Drills are regenerated on each try and only use keys you've already learned.
- **Advanced Course: 25 lessons in 6 units** for older or more experienced typists:
  Speed Builders (the 200 most common words, letter pairs, tongue twisters), Punctuation Pro
  (quotes, dialogue, hyphens), Numbers & Symbols, Code Club (Python, HTML and JavaScript
  snippets), Great Passages (Alice in Wonderland, Little Women, The Secret Garden, The Wizard
  of Oz, plus non-fiction about the ocean, space, inventors and animals) and Accuracy Lab.
  It opens when you finish the bottom row, or right away for players who choose
  "I can already type" (or turn on "Advanced typist" in Settings).
- **Test out of any unit.** Every unit has a **Test out** button. It gives you a test passage
  made from that unit. Pass it (92% accuracy and the unit's top speed goal) and the whole unit is
  marked complete with 2 stars, and the next unit unlocks.
- **Stars and unlocking.** You pass a lesson with 80% accuracy. You get 2 stars at 90%,
  and 3 stars at 96% accuracy plus the lesson's speed goal. Passing a lesson unlocks the next one.
- **Backspace mode.** Typing works the way a real keyboard does: mistakes show in red and must
  be erased with Backspace. This is on by default for advanced players and is an option for everyone.
- **Tricky Keys practice.** The app tracks accuracy for every key and builds custom
  drills for the keys you miss most.
- **29 collectible stickers** for milestones (first lesson, 100% accuracy, 3-day streak, speed goals,
  testing out, reaching #1 on a leaderboard…).
- **Just-for-fun games:** *Bubble Pop* (type the letters in the bubbles before they float away)
  and *Rainbow Race* (race three animal buddies by typing words).
- **Challenges with leaderboards:**
  - *Pro Race*: Sprint (about 110 characters), Classic (one passage) or Marathon (650+ characters).
    You race your own best-run ghost, the top players on the leaderboard, and speed bots.
  - *Speed Test*: 1-minute or 3-minute tests on common words.
  - *Word Storm*: words fall from the sky. Type them before they land; it speeds up as you go.
- **Leaderboards** for each race length, both speed tests and Word Storm. They are shared by every
  player on the same computer and keep each player's best run. Scores below 90% accuracy don't
  count, so racing must be careful as well as fast.
- **Progress page** with a speed chart, a keyboard "heat map" of each key's accuracy,
  and a sticker book.
- **Multiple players on one install.** Each player has their own name, animal buddy,
  level, theme, settings and saved progress. Progress saves automatically after every lesson and game.
- **Seven themes:** Unicorn Rainbow, Mermaid Lagoon, Kitty Cafe, Fairy Garden, Starry Night,
  plus the more grown-up Neon Arcade and Calm Slate.
- **Settings for each player:** show or hide the hands and keyboard, hands on the keys, finger
  colours, Backspace mode, a beep on mistakes, helper-hand skin tone, advanced typist, and
  "unlock all lessons" for grown-ups.
- Long pauses (over 4 seconds) don't count against speed, so taking a break is fine.

| | |
|---|---|
| ![Make a player](docs/create.png) | ![Players](docs/profiles_two.png) |
| ![Fairy theme](docs/typing_fairy.png) | ![Sticker book](docs/progress_stickers.png) |
| ![Bubble Pop](docs/bubble.png) | ![Rainbow Race](docs/race.png) |
| ![Test out of a unit](docs/lessons_testout.png) | ![Advanced Course](docs/lessons_advanced.png) |
| ![Pro Race](docs/prorace.png) | ![Leaderboard](docs/leaderboard.png) |
| ![Games and challenges](docs/games.png) | ![Neon theme](docs/typing_neon.png) |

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
  lessons.py        both courses, word bank, drill / test / race text
  advanced_content.py  advanced word lists, code snippets, passages
  fingers.py        QWERTY layout and finger map
  stats.py          speed / accuracy / stars
  storage.py        multi-player save file, test-outs, leaderboards
  rewards.py        stickers
  themes.py         colour themes
  art.py            vector drawings (avatars, stickers, decorations)
  keyboard_view.py  on-screen keyboard and helper hands
  ui.py             canvas buttons, cards, base Scene
  scenes/           profiles, home, lesson map, typing, results, progress, settings, games,
                    challenges (Pro Race, Speed Test, Word Storm), leaderboard
  assets/           app icon (regenerate with tools/make_icon.py)
SparkleKeys.sln / SparkleKeys.pyproj   Visual Studio solution and project
SparkleKeys.spec / build_exe.py / build_exe.bat   PyInstaller .exe build
```

The layout is US QWERTY.
