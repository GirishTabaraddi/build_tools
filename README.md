# build_tools

Portable, version-pinned build tools for **C and C++ projects on Linux and Windows**, meant to be used as a **git submodule**.

Add this repository to a project and anyone who clones the project gets the same CMake, Ninja, compiler (Windows) and Python,
without installing anything system-wide. It also contains [`workflow/`](workflow/README.md), a ready-made build workflow
(create / build / run / clean, CMake presets, VS Code configuration) so a new project is ready to build in a few commands.

> **Short version**
> ```sh
> git lfs install                                         # once per machine, BEFORE cloning
> git submodule add https://github.com/GirishTabaraddi/build_tools.git build_tools
> build_tools/workflow/ws.sh init                         # Windows: build_tools\workflow\ws.cmd init
> ```
> Details for each step are below. If you only want the workflow, read [`workflow/README.md`](workflow/README.md).

---

## 1. What is inside

| Folder | Contents | OS | Used by `workflow/`? |
|---|---|---|---|
| `workflow/` | Cross-platform build helper (`ws`), shared CMake module and presets, templates for new repos | both | this *is* the workflow |
| `CMake-linux/` | CMake 4.5.0 (official Linux x86_64 release) | Linux | yes |
| `ninja-linux/` | Ninja 1.12.1 | Linux | yes |
| `Python312-linux/python/` | Relocatable Python 3.12 (python-build-standalone) | Linux | yes (runs `ws.py`) |
| `CMake/` | CMake 4.0.x for Windows | Windows | yes |
| `ninja-win/` | `ninja.exe` | Windows | yes |
| `MinGW/` | MinGW GCC **6.3.0** (`gcc`, `g++`, `gdb`, binutils), 32-bit target `mingw32` | Windows | yes |
| `Python312/` | Embeddable Python 3.12 for Windows, with pip | Windows | yes (runs `ws.py`) |
| `Python/` | Full Windows Python 3.13 distribution (stdlib, Tcl/Tk, docs) | Windows | no |
| `tricore-gcc11/` | GCC 11.3.1 cross-compilers `tricore-elf-*` and `mcs-elf-*` (TriCore, e.g. Infineon AURIX) | Windows | no |
| `zephyr/` | Setup scripts (`*.ps1`) and the pinned Zephyr SDK version (`sdk-config/sdk-version.txt`, 0.17.4) for a Zephyr course repo that keeps this repo at `tools/build_tools` | Windows | no |
| `install_*.sh` | Maintainer scripts that (re)download the Linux CMake, Ninja and Python into this repo | Linux | no (see section 8) |
| `LICENSE` | MIT license for the content of this repository (see section 9 for the bundled tools) | | |

Things worth knowing about the contents:

- **There is no Linux C/C++ compiler here.** On Linux the system `gcc`/`g++` is used (`sudo apt install build-essential`). The folders `MinGW/` and `tricore-gcc11/` contain Windows executables only.
- **The Windows compiler is old and 32-bit.** MinGW GCC 6.3.0 targets `mingw32` (32-bit executables). It supports C11 and C++14 fully, but C++17 only partially: the language mode exists, but much of the C++17 library (for example `std::optional`, `std::string_view`, `std::filesystem`) is missing. If a project must build on both systems, choose C++14 or lower (see `--cxx-std` in the workflow README).
- **CMake versions differ per OS** (4.5.0 on Linux, 4.0.x on Windows). Write CMake code and presets that work on both; the workflow uses `cmake_minimum_required(VERSION 3.21)` and preset version 6.
- **There is no `mingw32-make`.** Use the Ninja generator (the workflow does).
- **`zephyr/` assumes a different location.** Its scripts expect this repo at `tools/build_tools` inside the Zephyr course repo. The `workflow/` expects it at `<repo>/build_tools` (see section 2).

---

## 2. Rules for using this repo as a submodule

1. **Install Git LFS first.** All `*.exe`, `*.dll`, `*.so`, `*.a`, `*.lib` and `*.bin` files are stored with Git LFS. Without it you get tiny text "pointer" files instead of the real programs and nothing works.
   ```sh
   sudo apt install git-lfs     # Linux.   Windows: included in recent "Git for Windows" installers
   git lfs install              # once per machine / user account
   ```
2. **Put the submodule at `<your repo>/build_tools`.** The workflow and its CMake presets use exactly this path. Any other path means you must edit the presets and launchers yourself.
3. **Use the HTTPS URL** (`https://github.com/GirishTabaraddi/build_tools.git`). It works on every machine without SSH keys; the URL is stored in your project's `.gitmodules`.
4. **The submodule is pinned to one commit.** Your project records which commit of `build_tools` it uses. Nothing changes in your project until you deliberately move that pointer (section 6). A new version of `build_tools` never breaks an old project.
5. **Treat it as read-only inside your project.** A submodule checkout is a *detached HEAD*; do not edit files in `build_tools/` there. Change `build_tools` in its own repository (section 7) and then update the pointer.
6. **It is big.** The non-LFS part alone is about 600 MB, and the LFS files come on top. Every project that includes it has its own copy on disk. See section 5 for ways to reduce this.

---

## 3. Add it to a project

```sh
cd MyProject
git submodule add https://github.com/GirishTabaraddi/build_tools.git build_tools
git commit -m "Add build_tools submodule"
```

This creates `.gitmodules` (the URL) and records the current commit of `build_tools`. Commit both.

Then set up the build workflow (optional but recommended):

```sh
build_tools/workflow/ws.sh init          # Linux
build_tools\workflow\ws.cmd init         # Windows (Command Prompt)
```

See [`workflow/README.md`](workflow/README.md) for what this generates and how to use it.

## 4. Clone a project that already uses it

```sh
git lfs install                                       # once
git clone --recurse-submodules <project URL>
```

Already cloned without `--recurse-submodules`:

```sh
git submodule update --init build_tools
```

After a `git pull` in the project that moved the `build_tools` pointer, bring the submodule along:

```sh
git submodule update --init
# or once: git config --global submodule.recurse true   (pull/checkout then update submodules automatically)
```

### Check that the checkout is complete

| System | Check | Healthy result |
|---|---|---|
| Linux | `build_tools/CMake-linux/bin/cmake --version` | prints `cmake version 4.5.0` |
| Linux | `build_tools/ninja-linux/ninja --version` | prints `1.12.1` |
| Windows | `dir build_tools\MinGW\bin\gcc.exe` | file size of several hundred KB or more |

A Windows `.exe` of about 130 bytes is an LFS pointer. Fix it with `git lfs install` and then `git lfs pull` inside `build_tools`.

## 5. Reduce the size

- **Shallow clone of the submodule** (no history): `git submodule update --init --depth 1 build_tools`
- **Sparse checkout** keeps only the folders you need on disk, for example on Linux:
  ```sh
  git -C build_tools sparse-checkout set workflow CMake-linux ninja-linux Python312-linux
  ```
  (Windows: `workflow CMake ninja-win MinGW Python312`.) This frees working-tree space, but files that Git LFS has already downloaded stay in the repository's LFS cache.

## 6. Update to a newer `build_tools`

```sh
git submodule update --remote build_tools       # moves build_tools to the latest master
git add build_tools
git commit -m "Update build_tools"
```

To go back to the version recorded in the project: `git submodule update --init build_tools`.
Check the log first if you want to know what changed: `git -C build_tools log --oneline <old>..<new>`.

## 7. Using the tools without the workflow

Everything is a normal executable; put the right folders on `PATH` for the current terminal.

| | Linux | Windows (Command Prompt) |
|---|---|---|
| Convenience script | `source build_tools/workflow/env.sh` | `build_tools\workflow\env.cmd` |
| By hand | `export PATH="$PWD/build_tools/CMake-linux/bin:$PWD/build_tools/ninja-linux:$PATH"` | `set PATH=%CD%\build_tools\MinGW\bin;%CD%\build_tools\CMake\bin;%CD%\build_tools\ninja-win;%PATH%` |
| Compiler | system `g++`, `gcc`, `gdb` | `g++`, `gcc`, `gdb` from `MinGW\bin` |

Example, a one-off configure and build with Ninja:

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```

On Windows, if other compilers (for example Visual Studio) are installed, also pass
`-DCMAKE_C_COMPILER=build_tools/MinGW/bin/gcc.exe -DCMAKE_CXX_COMPILER=build_tools/MinGW/bin/g++.exe`
so CMake does not pick another one. The workflow's presets already do this.

Python from this repo: `build_tools/Python312-linux/python/bin/python3.12` (Linux) or `build_tools\Python312\python.exe` (Windows).

---

## 8. Maintaining this repository

### Change `build_tools` itself

Work in a normal clone of this repo (not inside another project's submodule checkout):

```sh
git clone https://github.com/GirishTabaraddi/build_tools.git && cd build_tools
git checkout -b my-change
# ...edit, add, commit...
git push -u origin my-change     # open a pull request and merge to master
```

Then, in each project that should get the change: `git submodule update --remote build_tools`, commit the new pointer (section 6).

If you did edit inside a project's `build_tools/` folder: `cd build_tools && git checkout -b my-change`, commit, push, merge, and only then update the pointer in the project. Otherwise the commit exists only on your machine and other clones cannot fetch it.

### Rules for adding or replacing tools

- **Git LFS rules** are in `.gitattributes`: `*.exe *.dll *.so *.a *.lib *.bin`. Before adding a new binary type, add its pattern **and commit it before the files** (`git lfs track "*.ext"`).
- **Linux programs without an extension** (`cmake`, `ninja`, `gdb`, ...) are *not* matched by those rules, so they are stored as ordinary Git objects. Replacing `CMake-linux/` adds roughly 150 MB to the history permanently, so change bundled tools rarely and deliberately. Consider an LFS rule for `CMake-linux/bin/*` if this becomes a problem.
- GitHub rejects ordinary files over 100 MB; use LFS for anything near that size.
- Keep the **folder names** (`CMake-linux`, `ninja-linux`, `Python312-linux/python`, `CMake`, `ninja-win`, `MinGW`, `Python312`). The workflow's `ws.py`, presets and templates refer to them; if you rename one, update those too (see `workflow/README.md`, section "For maintainers").

### The `install_*.sh` scripts (Linux)

Run from anywhere; they `cd` into this folder, replace the target folder and print the installed version.

| Script | Result | Override |
|---|---|---|
| `install_cmake_linux.sh` | `CMake-linux/` from the official Kitware release (x86_64 only) | `CMAKE_VER=4.5.0` |
| `install_ninja_linux.sh` | `ninja-linux/ninja` | `NINJA_VER=1.12.1` |
| `install_python312_linux.sh` | `Python312-linux/python/` (latest 3.12.x via `uv`; `uv` is installed into a temporary virtual environment if missing) | |

Needs `wget`, `unzip`, `tar` (and `python3` with `venv` for the Python script). After running one: check it, then `git add` and commit. There are no install scripts for the Windows tools (CMake, MinGW, `ninja.exe`, Python); the only related script is `zephyr/scripts/setup_python312.ps1`, which creates `Python312/`. Add or replace those by hand and commit them.

### Releases

Tag commits that change `workflow/` behaviour (for example `workflow-v2`, and bump `workflow/VERSION`). Projects keep using the commit they point to, so tags only help you find versions.

---

## 9. Licenses

The scripts and workflow in this repository are MIT licensed (see `LICENSE`). The bundled tools are third-party software that stays under its own license
(CMake: BSD 3-Clause, Ninja: Apache 2.0, MinGW/GCC/GDB: GPL with runtime exceptions, Python: PSF). Their license files are kept inside their folders where upstream provides them.
If you redistribute a project that includes this submodule, you redistribute those tools too.

## 10. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `build_tools` folder is empty after cloning | Submodules were not fetched: `git submodule update --init build_tools`. |
| `cannot execute binary file`, or a program file is about 130 bytes | Git LFS was not installed when the files were fetched. `git lfs install`, then `git lfs pull` inside `build_tools`. |
| `git: 'lfs' is not a git command` | Install git-lfs (`sudo apt install git-lfs`, or reinstall Git for Windows with LFS). |
| `Permission denied` running a Linux tool | The executable bit was lost (for example the repo was copied via a Windows file system). `chmod +x` the file or re-clone on Linux. |
| `$'\r': command not found` | A `.sh` or `.py` file was checked out with CRLF line endings. `workflow/.gitattributes` prevents this in this repo; for your own scripts add `*.sh text eol=lf`. |
| Project builds on Linux but not on Windows with C++17 code | MinGW GCC 6.3.0 lacks much of the C++17 library. Use C++14 or lower for code that must build on both. |
| Clone or update is very slow | The repo is large. Use `--depth 1` (section 5) and a good connection; the first fetch of LFS files is the slowest part. |
| `fatal: Unable to find current revision in submodule path` or the pointer commit is unknown | The commit was never pushed to `build_tools`. Whoever moved the pointer must push the `build_tools` commit first (section 8). |
