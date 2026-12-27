# workflow

A ready-made build workflow for **C and C++ repositories**, for **Linux and Windows**, delivered through the
`build_tools` submodule. You add the submodule, run one command, and the repository can create, build, run and
clean programs, with VS Code (CMake Tools, tasks, debugging) configured for both operating systems.

---

## 1. Why use it

Without it, every new C/C++ repo (exercises, Codility tasks, algorithms, experiments) needs the same boilerplate again:
a `CMakeLists.txt`, presets, build scripts for bash *and* cmd, VS Code tasks, debug configuration, line-ending rules, a README,
and a decision about which compiler and CMake to use on each machine. With the workflow:

| You want to | You do | Without the workflow |
|---|---|---|
| Start a new repo | 3 commands (section 3) | write and test CMake, scripts and VS Code files again |
| Add a program | `ws new two_sum` | create folders, edit `CMakeLists.txt` |
| Build / run it | `ws run two_sum` | remember the cmake, generator, compiler and path options |
| Work on Linux *and* Windows | same commands, same files | maintain two sets of scripts |
| Get the same compiler and CMake everywhere | comes from `build_tools` | install and version them per machine |
| Keep many repos consistent | all share this one folder | copies drift apart |

Design in one sentence: **logic lives here (shared, versioned); each repo only holds a few thin generated files.**
A fix or improvement made here reaches every repo when you move its submodule pointer, and a repo that you do not update keeps working unchanged.

## 2. Requirements and things to know *before* you start

| | Linux | Windows |
|---|---|---|
| Git and **Git LFS** | `sudo apt install git git-lfs`, then `git lfs install` | Git for Windows (recent installers include LFS), then `git lfs install` |
| C/C++ compiler | **install it**: `sudo apt install build-essential` | nothing: MinGW GCC 6.3.0 is in `build_tools` |
| Debugger | **install it**: `sudo apt install gdb` | nothing: `gdb.exe` is in `build_tools\MinGW\bin` |
| CMake, Ninja, Python | nothing: bundled | nothing: bundled |
| Terminal | any (bash) | **Command Prompt**. In PowerShell write `.\ws.cmd`. Git Bash cannot run `ws.sh` for Windows builds |
| VS Code (optional) | extensions **C/C++** and **CMake Tools** | same |

Read these before running `init`:

1. **Git LFS must be installed before the submodule is fetched**, otherwise program files are tiny text pointers and nothing runs. (Check: `build_tools/CMake-linux/bin/cmake --version`, or on Windows that `build_tools\MinGW\bin\gcc.exe` is not ~130 bytes.)
2. **The submodule must be at `<repo>/build_tools`.** Presets, launchers and VS Code settings assume it.
3. **The Windows compiler is MinGW GCC 6.3.0, 32-bit.** It supports C11 and C++14 completely, C++17 only partially (no `std::optional`, `std::string_view`, `std::filesystem`, ...). The default standard written by `init` is C++17, which is fine on Linux but can fail on Windows. **If the repo must build on both, run `init` with `--cxx-std 14`** (or edit `ws.json`).
4. **Linux uses the system `gcc`/`g++`**, so Linux and Windows compile with different compiler versions. Warnings are enabled (`-Wall -Wextra -Wpedantic`) on both; fix code until it is clean on both.
5. **The submodule is large** (about 600 MB without LFS content) and every repo has its own copy. See the root README of `build_tools` for `--depth 1`.
6. **`init` writes files but does not run git.** You commit them. Make sure the launcher `ws.sh` is committed as executable (section 3, step 5).

## 3. Start a new repository (step by step)

```sh
# 1. new repo
git init MyRepo && cd MyRepo

# 2. add the tools + workflow as a submodule; the path must be build_tools
git submodule add https://github.com/GirishTabaraddi/build_tools.git build_tools

# 3. generate the per-repo files (Windows Command Prompt: build_tools\workflow\ws.cmd init ...)
build_tools/workflow/ws.sh init --cxx-std 14

# 4. try it
./ws.sh new hello            # Windows: ws.cmd new hello
./ws.sh run hello

# 5. commit everything, including the executable bit of the Linux launchers
git add -A
git update-index --chmod=+x ws.sh        # needed if you ran init on Windows; harmless on Linux
git commit -m "Add build_tools and build workflow"
```

What each step does:

1. Creates an empty repository.
2. Downloads `build_tools` and records the exact commit in the repo. It creates `.gitmodules`; commit it (step 5).
3. `init` copies the files from `workflow/templates/repo/` into your repo (table in section 6). It never overwrites an existing file unless you pass `--force`, so it is safe to run in a repo that already has some of them. It also creates the units folder (`source_code/` by default).
4. `new` creates `source_code/hello/{inc,src}` with a starter `main.cpp`; `run` configures, builds and runs it. The first run takes a little longer (CMake configure).
5. Commit. Do **not** commit `build/` (the generated `.gitignore` already excludes it).

`init` options (all optional):

| Option | Default | Meaning |
|---|---|---|
| `--name NAME` | repo folder name | project name used in `CMakeLists.txt`, the workspace files and the README |
| `--units-dir DIR` | `source_code` | folder that holds your programs. Choose any name, for example `tasks`, `problems`, `exercises` |
| `--c-std {90,99,11,17,23}` | `11` | C standard |
| `--cxx-std {98,11,14,17,20,23}` | `17` | C++ standard (see requirement 3: use `14` for Windows compatibility) |
| `--lang {c,cpp}` | `cpp` | language of new units when `ws new` gets no `--lang` |
| `--force` | off | overwrite existing files |

## 4. Join a repo that already uses it

```sh
git lfs install                               # once per machine
git clone --recurse-submodules <repo URL>
cd <repo>
./ws.sh list                                  # Windows: ws.cmd list
```

If you forgot `--recurse-submodules`: `git submodule update --init build_tools`. Install the compiler and debugger on Linux (section 2). Nothing else is needed.

## 5. Everyday use

Run from the repo root. Linux: `./ws.sh <command>`. Windows (Command Prompt): `ws.cmd <command>`. In the examples below `ws` stands for either one.

| Command | What it does |
|---|---|
| `ws new <name> [--lang c\|cpp]` | Creates `<units_dir>/<name>/inc/` and `src/main.c` or `src/main.cpp` |
| `ws build [<name>] [-t debug\|release] [--all]` | Configures and builds one unit (a numbered menu appears if `<name>` is omitted); `--all` builds every unit |
| `ws run [<name>] [-t debug\|release] [-- args...]` | Builds the unit, then runs it. Arguments after `--` go to your program; the program's exit code is returned |
| `ws clean [-t all\|debug\|release]` | Deletes build output: all of `build/` (default), or only the debug or release folders |
| `ws list` | Lists the units with their language and number of source files |
| `ws info` | Shows repo path, configuration, workflow version and the versions of cmake, ninja, gcc, g++ and gdb that will be used |
| `ws init [options]` | Generates the per-repo files (section 3) |

Examples:

```sh
ws new two_sum                       # C++ unit
ws new bubble_sort --lang c          # C unit
ws run two_sum -t release
ws run parser -- input.txt --verbose
ws build --all
ws clean -t debug
```

### What a unit is

```
<units_dir>/<name>/
├── inc/     headers (.h, .hpp); this folder is on the include path:  #include "my_header.h"
└── src/     sources: .c  -> compiled as C,  .cpp / .cc / .cxx -> compiled as C++ (mixing is allowed); subfolders are fine
```

- Each folder with a `src/` becomes **one executable** named after the folder, so it needs exactly one `main()`.
- Names: letters, digits, `_` and `-` (for example `two_sum`, `Exercise_03`, `lesson3_perm_missing_elem`). Reserved CMake target names (`all`, `clean`, `build`, `test`, ...) are rejected.
- New or deleted source files are picked up automatically at the next build; no CMake edit is ever needed.
- A folder without sources is skipped (`ws list` shows it).
- Code using `<math.h>` links with `-lm` automatically on Linux.
- Output: `build/<preset>/bin/<name>/<name>` (`.exe` on Windows), where `<preset>` is `linux-debug`, `linux-release`, `windows-debug` or `windows-release`.
- A unit that fails to compile breaks only itself when built by name; `--all` stops at the first failure.

### VS Code

1. Open the workspace file for your OS: `<project>_linux.code-workspace` or `<project>_windows.code-workspace`. They differ because VS Code cannot switch some settings per OS; they point CMake Tools at the right bundled CMake and set the terminal `PATH`.
2. Accept the recommended extensions.
3. Choose a configure preset in the status bar (`linux-debug`, `linux-release`, `windows-debug`, `windows-release`).
4. **Terminal > Run Task**: *New unit*, *Build unit* (also `Ctrl+Shift+B`), *Run unit*, *Clean build*. They call `ws` and ask for the name and the build type.
5. Debug: pick the unit as launch target in the CMake Tools status bar and press F5 (**Debug selected CMake target**). Linux uses the system `gdb`, Windows uses `build_tools\MinGW\bin\gdb.exe`. Debug builds only (`-t debug`, the default); release builds have no debug symbols.

## 6. What `init` generates

| File | Purpose | Edit it? |
|---|---|---|
| `CMakeLists.txt` | `project()` + `ws_add_units()` from the shared module | rarely; add repo-specific CMake after `ws_add_units()` |
| `CMakePresets.json` | includes the shared presets from `build_tools` | add your own presets next to the `include` if needed |
| `ws.json` | per-repo settings (section 7) | yes, this is the place to change them |
| `ws.sh`, `ws.cmd` | short launchers for `build_tools/workflow/ws.sh` and `ws.cmd` | no |
| `.vscode/` | `settings.json`, `tasks.json`, `launch.json`, `extensions.json` | as you like |
| `<project>_linux.code-workspace`, `<project>_windows.code-workspace` | VS Code workspaces for each OS | as you like |
| `.gitattributes` | LF for `.sh`/`.py`, CRLF for `.cmd`, normal text handling for the rest | keep |
| `.gitignore` | ignores `build/`, `.cache/`, `compile_commands.json`, `CMakeUserPresets.json` | add your own lines |
| `README.md` | repo documentation: structure, commands per OS, troubleshooting | yes; it is yours after generation |
| `<units_dir>/.gitkeep` | keeps the empty folder in git | delete once there are units |

After generation these files belong to your repo. Only what lives inside `build_tools/` is shared.

## 7. Configuration: `ws.json`

```json
{
    "units_dir": "source_code",
    "c_standard": 11,
    "cxx_standard": 14,
    "default_lang": "cpp"
}
```

| Key | Meaning |
|---|---|
| `units_dir` | folder (relative to the repo root) with the units |
| `c_standard` | `90`, `99`, `11`, `17` or `23` |
| `cxx_standard` | `98`, `11`, `14`, `17`, `20` or `23` |
| `default_lang` | `c` or `cpp`, used by `ws new` without `--lang` |

Both `ws` and CMake read this file, so they always agree. Changing it triggers a reconfigure at the next build; if something looks stale, run `ws clean`.

## 8. How it works

1. `ws.sh` / `ws.cmd` finds the Python bundled in `build_tools` (`Python312-linux` / `Python312`) and runs `ws.py`. No Python needs to be installed.
2. `ws.py` puts the bundled CMake, Ninja (and MinGW on Windows) first on `PATH`, then calls `cmake --preset <os>-<type>` in the repo root and `cmake --build --preset <os>-<type> --target <unit>`.
3. `CMakePresets.json` includes `build_tools/workflow/cmake/presets.json`, which defines the four presets: Ninja generator, output folder `build/<preset>`, build type, and on Windows the MinGW compilers. VS Code uses the very same presets.
4. `CMakeLists.txt` includes `build_tools/workflow/cmake/Workspace.cmake`; `ws_add_units()` reads `ws.json`, scans the units folder and creates one executable per unit.

The repo root is the parent folder of `build_tools`. To point `ws` at a different repo root, set the environment variable `WS_REPO_ROOT` (the presets still expect `build_tools` inside the CMake source directory).

## 9. Update the workflow in a repo

```sh
git submodule update --remote build_tools     # newest build_tools master
./ws.sh info                                  # shows the workflow version
git add build_tools && git commit -m "Update build_tools"
```

Shared logic (`ws.py`, the CMake module, presets) updates immediately. The generated per-repo files do **not** change; re-running `init` skips existing files. To adopt a new template file or a changed one, run `init` in a scratch folder (or with `--force` after committing your work) and merge the differences by hand. Changes are meant to stay backward compatible; check `workflow/VERSION` and the git log of `build_tools/workflow`.

## 10. Limits

- One executable per unit; no shared libraries between units, no unit tests, no install step. Add such things to your repo's `CMakeLists.txt` after `ws_add_units()`.
- Windows builds are 32-bit with an old GCC (see section 2); Linux builds use whatever GCC the system has.
- Only the Ninja generator is supported (there is no `mingw32-make` in `build_tools`).
- x86_64 Linux and 64-bit Windows only.
- `ws.sh` is for Linux. On Windows always use `ws.cmd`, even inside Git Bash or WSL builds of a Windows checkout.

## 11. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `cmake/ninja not found in .../build_tools` | Submodule not fetched or LFS missing: `git lfs install`, `git submodule update --init build_tools`. |
| `gcc/g++ not found` (Linux) | `sudo apt install build-essential`. |
| `build_tools/workflow/cmake/Workspace.cmake ... missing` / `build_tools submodule is missing` | The submodule is not initialised or is not at `<repo>/build_tools`. |
| `No Python found` / `...\Python312\python.exe not found` | Same: submodule incomplete. |
| `unit '...' not found` | The name must match the folder exactly; `ws list` shows the units. |
| `No unit given` | `build`/`run` without a name only show a menu in an interactive terminal; give the name. |
| `'<name>' is reserved` | Pick another name; it clashes with a CMake target. |
| `ws.cmd` is not recognised in PowerShell | Use `.\ws.cmd`, or use Command Prompt. |
| `ws.sh: Permission denied` | `chmod +x ws.sh build_tools/workflow/ws.sh`, then commit with `git update-index --chmod=+x ws.sh`. |
| `$'\r': command not found` | CRLF in a `.sh` file. `.gitattributes` prevents it; fix with `git add --renormalize .` and re-checkout. |
| Windows build fails on `std::optional`, `std::filesystem`, ... | MinGW GCC 6.3.0 does not have them. Use C++14 (`ws.json`) and avoid them, or build that repo on Linux only. |
| Debugger does not start | Linux: `sudo apt install gdb`. Check `ws info`. Windows: `build_tools\MinGW\bin\gdb.exe` must exist. |
| Build behaves oddly after changing tools or `ws.json` | `ws clean`, then build again. |
| CMake Tools in VS Code finds no presets or the wrong CMake | Open the `.code-workspace` file of your OS, not just the folder. |

---

## 12. For maintainers of the workflow

| Path | Purpose |
|---|---|
| `ws.py` | The tool (`init new build run clean list info`). Standard library only; works on Python 3.8+. |
| `ws.sh`, `ws.cmd` | Launchers: find the bundled Python, set `WS_REPO_ROOT`, run `ws.py`. |
| `env.sh`, `env.cmd` | Optional: put cmake/ninja (and MinGW) on the `PATH` of your terminal. |
| `cmake/Workspace.cmake` | `ws_add_units()`; reads `ws.json`. |
| `cmake/presets.json` | `linux-debug/release`, `windows-debug/release`; included by each repo. |
| `templates/repo/` | Files copied by `init`. `@PROJECT_NAME@`, `@UNITS_DIR@`, `@C_STANDARD@`, `@CXX_STANDARD@`, `@DEFAULT_LANG@` are replaced, also in file names. |
| `templates/unit/` | `main.c` / `main.cpp` copied by `ws new`. |
| `VERSION` | Workflow version, shown by `ws info`. |

Conventions the workflow relies on:

- `build_tools` is at `<repo>/build_tools`; the repo root holds `CMakeLists.txt`, `CMakePresets.json` and `ws.json`.
- A unit is `<units_dir>/<name>/{inc,src}`; the folder name is the executable name.
- Tool folders: Linux `CMake-linux`, `ninja-linux`, `Python312-linux/python`; Windows `CMake`, `ninja-win`, `MinGW`, `Python312`. If you rename one, update `tool_dirs()` in `ws.py`, `cmake/presets.json`, `ws.sh` / `ws.cmd`, `env.sh` / `env.cmd` and the workspace templates.

Changing it:

- Put logic in `ws.py`, `Workspace.cmake` and `presets.json` (shared); keep generated files thin so a change reaches every repo through the submodule pointer.
- Keep changes backward compatible, or bump `VERSION` and tag the commit (for example `workflow-v2`). Repos keep using the commit they point to.
- `.cmd` files must keep CRLF line endings and `.sh` / `.py` LF; `workflow/.gitattributes` enforces it. Keep `.cmd` files free of non-ASCII text.
- Test every change on Linux with a scratch repo (`init`, `new`, `build`, `run`, `clean`) and on Windows with `ws.cmd`; the Windows launchers are the least tested part.
