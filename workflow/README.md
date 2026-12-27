# workflow

Shared build workflow for every repo that uses the `build_tools` submodule (C and C++, Linux and Windows).
It lives here, next to the tools it uses, so both are always versioned together.

## Use it in a new repo

```sh
git init MyRepo && cd MyRepo
git submodule add https://github.com/GirishTabaraddi/build_tools.git build_tools
build_tools/workflow/ws.sh init        # Windows: build_tools\workflow\ws.cmd init
./ws.sh new two_sum                    # Windows: ws.cmd new two_sum
./ws.sh run two_sum
```

`init` generates a README in the new repo that documents everything (folder structure, commands per OS, VS Code,
troubleshooting). This file is about maintaining the workflow itself.

## Contents

| Path | Purpose |
|---|---|
| `ws.py` | The tool (`init new build run clean list info`). Standard library only, works on Python 3.8+; launched with the Python bundled in this repo. |
| `ws.sh`, `ws.cmd` | Launchers. Find the bundled Python and run `ws.py` with `WS_REPO_ROOT` set to the repo that contains this submodule. |
| `env.sh`, `env.cmd` | Optional: put cmake/ninja (and MinGW on Windows) on the PATH of your own terminal. |
| `cmake/Workspace.cmake` | `ws_add_units()`: one executable per folder in the units directory; reads `ws.json`. |
| `cmake/presets.json` | `linux-debug/release`, `windows-debug/release`. Included by each repo's `CMakePresets.json`. |
| `templates/repo/` | Files copied by `ws init`. `@PROJECT_NAME@`, `@UNITS_DIR@`, `@C_STANDARD@`, `@CXX_STANDARD@`, `@DEFAULT_LANG@` are replaced (also in file names). |
| `templates/unit/` | Starter `main.c` / `main.cpp` copied by `ws new`. |
| `VERSION` | Workflow version, shown by `ws info`. |

## Conventions the workflow relies on

- `build_tools` sits at `<repo>/build_tools`; the repo root holds `CMakeLists.txt`, `CMakePresets.json` and `ws.json`.
- A unit is `<units_dir>/<name>/{inc,src}`; the folder name is the executable name.
- Tool folders inside `build_tools`: Linux `CMake-linux`, `ninja-linux`, `Python312-linux/python`; Windows `CMake`, `ninja-win`, `MinGW`, `Python312`.
  If you rename one, update `tool_dirs()` in `ws.py`, `cmake/presets.json`, `ws.sh`/`ws.cmd` and the workspace templates.

## Changing the workflow

- Per-repo files are generated **once**; after that they belong to the repo. Put logic in `ws.py`, `Workspace.cmake` and
  `presets.json` (shared), and keep the generated files thin, so a change here reaches every repo by moving the submodule pointer.
- Keep changes backward compatible, or bump `VERSION` and tag the commit (for example `workflow-v2`). Repos keep using the commit they point to.
- Files with `.cmd` must keep CRLF line endings and `.sh`/`.py` LF; `workflow/.gitattributes` enforces it.
