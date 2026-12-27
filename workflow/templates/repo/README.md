# @PROJECT_NAME@

C/C++ code built with CMake on **Linux** and **Windows**. The compilers and build tools come from the
`build_tools` git submodule, and all build logic lives in `build_tools/workflow`, so every repo that
uses it behaves the same way.

---

## 1. Folder structure

```
@PROJECT_NAME@/
├── build_tools/                  git submodule (separate repo, large, uses git-lfs)
│   ├── CMake-linux/ ninja-linux/ Python312-linux/    used on Linux
│   ├── CMake/ MinGW/ ninja-win/ Python312/           used on Windows
│   └── workflow/                 the shared build workflow (see below)
├── @UNITS_DIR@/                  your code: one folder per unit (exercise, task, problem, ...)
│   └── <unit_name>/
│       ├── inc/                  headers (.h, .hpp)
│       └── src/                  sources (.c, .cpp, .cc, .cxx), exactly one main()
├── build/                        GENERATED, ignored by git: build/<preset>/bin/<unit>/<unit>
├── CMakeLists.txt                3 lines of real content: registers every unit as an executable
├── CMakePresets.json             includes the shared presets from build_tools
├── ws.json                       this repo's settings (units folder, C/C++ standard, default language)
├── ws.sh / ws.cmd                short launchers for the workflow tool (Linux / Windows)
├── .vscode/                      tasks (new / build / run / clean), debug config, extension list
├── @PROJECT_NAME@_linux.code-workspace      open this in VS Code on Linux
├── @PROJECT_NAME@_windows.code-workspace    open this in VS Code on Windows
├── .gitattributes  .gitignore    line-ending rules; keeps build/ out of git
└── .gitmodules                   declares the build_tools submodule
```

`build_tools/workflow/` (shared by all your repos, updated by moving the submodule pointer):

```
workflow/
├── ws.py                         the tool: init | new | build | run | clean | list | info (one implementation for both OSes)
├── ws.sh / ws.cmd                launchers: find the Python bundled in build_tools and run ws.py
├── env.sh / env.cmd              optional: put cmake/ninja on PATH of your own terminal
├── cmake/Workspace.cmake         ws_add_units(): one executable per unit folder
├── cmake/presets.json            shared presets: compiler, PATH, Ninja, Debug/Release, output folder
├── templates/                    files that "ws init" copies into a new repo, and the main.c/main.cpp starters
└── VERSION
```

### Why each piece exists

| File / folder | Why it is needed |
|---|---|
| `build_tools/` | CMake, Ninja, MinGW and Python at fixed versions, so builds do not depend on what is installed on the machine. One repo shared by all your projects. |
| `build_tools/workflow/` | The scripts and CMake logic. Kept next to the tools it uses, so they are always in sync, and shared by every repo instead of being copied around. |
| `@UNITS_DIR@/<unit>/` | A *unit* is one program. Any folder here with a `src/` becomes an executable named after the folder, so adding a unit never needs a CMake edit. |
| `CMakeLists.txt` | Defines the project and calls `ws_add_units()` from the shared module. Almost nothing to maintain. |
| `CMakePresets.json` | A preset is a named, saved `cmake` command line. This file only *includes* the shared presets (`linux-debug`, `linux-release`, `windows-debug`, `windows-release`), which pick the compiler, put the right `build_tools` folders on `PATH`, choose Ninja and the build type. VS Code (CMake Tools) and `ws` both use them, so there is one definition. |
| `ws.json` | The few things that differ per repo. Read by both `ws.py` and CMake, so they never disagree. |
| `ws.sh`, `ws.cmd` | Short names for `build_tools/workflow/ws.sh` and `ws.cmd`. |
| `.vscode/tasks.json`, `launch.json` | VS Code natively supports per-OS blocks (`"windows": {...}`) in these files, so one file serves both systems. |
| `*_linux.code-workspace`, `*_windows.code-workspace` | Settings that cannot be shared between OSes: which `cmake` binary to use, the terminal `PATH` and default terminal. VS Code has no per-OS blocks for them, hence two files. |
| `.gitattributes` | Shell scripts must keep LF line endings (bash fails with `$'\r': command not found` otherwise) and `.cmd` files CRLF, whatever OS committed them. |
| `build/` | Created by CMake. Safe to delete (`ws clean`). Every preset has its own subfolder, so Debug and Release never overwrite each other. |

---

## 2. Commands (identical on Linux and Windows)

Run from the repo root. Linux: `./ws.sh ...`  Windows (Command Prompt): `ws.cmd ...`

| Task | Command |
|---|---|
| Create a unit | `ws new <name> [--lang c\|cpp]` |
| Build a unit | `ws build <name> [-t debug\|release]` (omit the name for a menu, `--all` builds everything) |
| Build and run | `ws run <name> [-t release] [-- arguments for the program]` |
| Clean build output | `ws clean [-t all\|debug\|release]` |
| List units | `ws list` |
| Show config and tool versions | `ws info` |

Rules for units:

- A unit name uses letters, digits, `_` and `-` (for example `two_sum`, `Exercise_03`, `lesson3_perm_missing_elem`).
- Put sources in `<unit>/src/` (`.c` files compile as C, `.cpp`/`.cc`/`.cxx` as C++; mixing is allowed) and headers in `<unit>/inc/`, included as `#include "my_header.h"`.
- Exactly one `main()` per unit. The executable is named after the folder (`<name>.exe` on Windows).
- A folder without sources in `src/` is skipped. New files are picked up automatically on the next build.
- Output: `build/<preset>/bin/<unit>/`, where `<preset>` is `linux-debug`, `linux-release`, `windows-debug` or `windows-release`.
- Warnings are on (`-Wall -Wextra -Wpedantic`); standards come from `ws.json` (currently C@C_STANDARD@ and C++@CXX_STANDARD@).
- **Windows uses MinGW GCC 6.3.0 (32-bit):** C++14 is complete, C++17 only partial (no `std::optional`, `std::string_view`, `std::filesystem`, ...). If this repo must build on Windows, keep `cxx_standard` in `ws.json` at 14 or lower.

---

## 3. Linux

### One-time setup

```sh
sudo apt install git git-lfs build-essential gdb     # gcc/g++ and gdb come from the system
git lfs install
git clone --recurse-submodules <this repo's URL>
cd @PROJECT_NAME@
```

Already cloned without `--recurse-submodules`: `git submodule update --init build_tools`.
`build_tools` is large (roughly 600 MB plus LFS files, because it holds toolchains for other projects too); `--depth 1` reduces the download.
`build_tools` only contains a Windows C/C++ compiler, so Linux uses the system `gcc`/`g++`.

### Workflow

```sh
./ws.sh new two_sum --lang cpp       # creates @UNITS_DIR@/two_sum with src/main.cpp
./ws.sh build two_sum                # configure + build (Debug)
./ws.sh run two_sum -t release       # build + run
./ws.sh clean                        # delete build/
```

### VS Code

1. Install the recommended extensions (offered on opening): **C/C++** and **CMake Tools**.
2. Open `@PROJECT_NAME@_linux.code-workspace`. It points CMake Tools at `build_tools/CMake-linux/bin/cmake`.
3. Pick the configure preset `linux-debug` or `linux-release` in the status bar.
4. **Terminal > Run Task**: *New unit*, *Build unit* (also `Ctrl+Shift+B`), *Run unit*, *Clean build*.
5. Debug: select the unit as launch target in the CMake Tools status bar, then F5 (**Debug selected CMake target**, uses system `gdb`).

---

## 4. Windows

### One-time setup

Install **Git for Windows** and **Git LFS** (recent Git for Windows installers include it; check with `git lfs version`) and **Visual Studio Code**.
No compiler or CMake installation is needed: `build_tools` provides MinGW (with gdb), CMake, Ninja and Python.

```bat
git lfs install
git clone --recurse-submodules <this repo's URL>
cd @PROJECT_NAME@
```

Already cloned without `--recurse-submodules`: `git submodule update --init build_tools`.
Check that LFS files arrived: `build_tools\CMake\bin\cmake.exe` must be several MB. If it is a tiny text file, run `git lfs pull` inside `build_tools`.

### Workflow (Command Prompt)

```bat
ws.cmd new two_sum --lang cpp
ws.cmd build two_sum
ws.cmd run two_sum -t release
ws.cmd clean
```

Use **Command Prompt**, not PowerShell, for the `.cmd` launchers (the Windows workspace file makes it VS Code's default terminal).

### VS Code

1. Install the recommended extensions: **C/C++** and **CMake Tools**.
2. Open `@PROJECT_NAME@_windows.code-workspace`. It points CMake Tools at `build_tools\CMake\bin\cmake.exe`.
3. Pick the configure preset `windows-debug` or `windows-release` in the status bar.
4. **Terminal > Run Task**: *New unit*, *Build unit* (also `Ctrl+Shift+B`), *Run unit*, *Clean build*.
5. Debug: select the unit as launch target, then F5. This uses `build_tools\MinGW\bin\gdb.exe`.

---

## 5. How a build works

1. `ws build <unit>` puts the `build_tools` folders on `PATH` and runs `cmake --preset <os>-<type>` in the repo root.
2. CMake reads `CMakePresets.json` (which includes the shared presets), then `CMakeLists.txt`, which reads `ws.json` and registers every folder of `@UNITS_DIR@/` as a target.
3. `cmake --build --preset <os>-<type> --target <unit>` compiles only the selected unit, so a half-finished unit never breaks another one.

## 6. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `cmake/ninja not found` or `build_tools` folder empty | `git submodule update --init build_tools` (git-lfs must be installed first). |
| A tool such as `cmake.exe` is a tiny text file | LFS files not downloaded. `git lfs install`, then `git lfs pull` inside `build_tools`. |
| Linux: `gcc/g++ not found` | `sudo apt install build-essential`. |
| Linux: `$'\r': command not found` | A script has CRLF endings. `git add --renormalize .` and re-checkout. |
| `unit '...' not found` | The name must match the folder exactly. `ws list` shows what exists. |
| VS Code: CMake Tools finds no presets / wrong cmake | Open the `.code-workspace` file of your OS, not just the folder. |
| Strange build errors after changing tools or settings | `ws clean` and build again. |

## 7. Using this in a new repo

```sh
git init MyNewRepo && cd MyNewRepo
git submodule add https://github.com/GirishTabaraddi/build_tools.git build_tools
build_tools/workflow/ws.sh init          # Windows: build_tools\workflow\ws.cmd init
```

`ws init` generates all the files above (never overwriting existing ones unless `--force`). Options:
`--name`, `--units-dir`, `--c-std`, `--cxx-std`, `--lang`. Edit `ws.json` afterwards to change them.

## 8. Updating build_tools

`build_tools` is a separate repository. Change and merge it there, then record the new version here:

```sh
git submodule update --remote build_tools
git add build_tools && git commit -m "Update build_tools"
```

Repos keep using the commit they point to, so updating one repo never affects another.
