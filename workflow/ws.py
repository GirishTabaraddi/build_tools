#!/usr/bin/env python3
"""ws - cross-platform workspace helper for C/C++ repos that use the build_tools submodule.

One implementation for Linux and Windows. Launch it through ws.sh / ws.cmd, which pick the
Python bundled in build_tools. Run "ws --help" for the commands.
"""
import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(os.path.abspath(__file__)).parent          # <repo>/build_tools/workflow
BUILD_TOOLS = HERE.parent                              # <repo>/build_tools
REPO = Path(os.environ.get("WS_REPO_ROOT") or BUILD_TOOLS.parent)

IS_WIN = os.name == "nt"
OS_TAG = "windows" if IS_WIN else "linux"
EXE = ".exe" if IS_WIN else ""

CONFIG_FILE = "ws.json"
DEFAULT_CONFIG = {"units_dir": "source_code", "c_standard": 11, "cxx_standard": 17, "default_lang": "cpp"}
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
# CMake reserves these as target names, so a unit may not use them.
RESERVED = {"all", "clean", "help", "install", "test", "package", "edit_cache", "rebuild_cache",
            "depend", "list_install_components", "package_source", "build", "bin"}
C_EXT = (".c",)
CXX_EXT = (".cpp", ".cc", ".cxx")


def die(msg):
    print("[ERROR] " + msg, file=sys.stderr)
    sys.exit(1)


# ----------------------------------------------------------------------------- config / tools
def load_config():
    cfg = dict(DEFAULT_CONFIG)
    path = REPO / CONFIG_FILE
    if path.exists():
        try:
            cfg.update(json.loads(path.read_text(encoding="utf-8")))
        except ValueError as exc:
            die("%s is not valid JSON: %s" % (path, exc))
    return cfg


def tool_dirs():
    if IS_WIN:
        return [BUILD_TOOLS / "MinGW" / "bin", BUILD_TOOLS / "CMake" / "bin", BUILD_TOOLS / "ninja-win"]
    return [BUILD_TOOLS / "CMake-linux" / "bin", BUILD_TOOLS / "ninja-linux"]


def tool_env():
    env = os.environ.copy()
    env["PATH"] = os.pathsep.join([str(d) for d in tool_dirs()] + [env.get("PATH", "")])
    return env


def find_tool(name, env):
    return shutil.which(name, path=env["PATH"])


def require_tools():
    """Return (env, cmake_path). Exits with a helpful message if something is missing."""
    env = tool_env()
    cmake = find_tool("cmake", env)
    if not cmake or not find_tool("ninja", env):
        die("cmake/ninja not found in %s.\n"
            "        Run: git submodule update --init build_tools   (git-lfs must be installed)" % BUILD_TOOLS)
    if not IS_WIN and not (find_tool("gcc", env) and find_tool("g++", env)):
        die("gcc/g++ not found. Install them with: sudo apt install build-essential\n"
            "        (build_tools only ships a Windows compiler.)")
    return env, cmake


def first_line(cmd, env):
    try:
        out = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             universal_newlines=True).stdout
        return out.splitlines()[0] if out else "?"
    except OSError:
        return "?"


def ensure_initialised():
    if not (REPO / "CMakePresets.json").exists() or not (REPO / "CMakeLists.txt").exists():
        die("This repo has no CMakeLists.txt / CMakePresets.json yet. Run: ws init")


# ----------------------------------------------------------------------------- units
def units_root(cfg):
    return REPO / cfg["units_dir"]


def unit_sources(unit_dir):
    src = unit_dir / "src"
    if not src.is_dir():
        return []
    return [p for p in src.rglob("*") if p.suffix.lower() in C_EXT + CXX_EXT]


def unit_langs(sources):
    langs = set()
    for p in sources:
        langs.add("c" if p.suffix.lower() in C_EXT else "cpp")
    return "+".join(sorted(langs)) if langs else "-"


def list_units(cfg):
    root = units_root(cfg)
    if not root.is_dir():
        return []
    return sorted(d for d in root.iterdir() if d.is_dir() and not d.name.startswith("."))


def resolve_unit(name, cfg):
    units = [d.name for d in list_units(cfg) if (d / "src").is_dir()]
    if name:
        if name not in units:
            die("unit '%s' not found in %s/. Available: %s" % (name, cfg["units_dir"], ", ".join(units) or "(none)"))
        return name
    if not units:
        die("No units in %s/. Create one with: ws new <name>" % cfg["units_dir"])
    if not sys.stdin.isatty():
        die("No unit given. Usage: ws build <unit>")
    print("Select a unit:")
    for i, u in enumerate(units, 1):
        print("  %d) %s" % (i, u))
    while True:
        choice = input("Number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(units):
            return units[int(choice) - 1]
        print("Invalid choice")


def preset_for(build_type):
    return "%s-%s" % (OS_TAG, build_type)


def exe_path(unit, preset):
    return REPO / "build" / preset / "bin" / unit / (unit + EXE)


# ----------------------------------------------------------------------------- commands
def cmd_new(args):
    cfg = load_config()
    name = args.name
    if not NAME_RE.match(name):
        die("'%s' is not a valid name (letters, digits, '_' and '-', must not start with '_' or '-')" % name)
    if name.lower() in RESERVED:
        die("'%s' is reserved (CMake target name). Choose another name." % name)
    lang = args.lang or cfg["default_lang"]
    template = HERE / "templates" / "unit" / ("main.c" if lang == "c" else "main.cpp")
    unit_dir = units_root(cfg) / name
    if unit_dir.exists():
        die("%s already exists" % unit_dir)
    (unit_dir / "inc").mkdir(parents=True)
    (unit_dir / "src").mkdir()
    (unit_dir / "inc" / ".gitkeep").touch()
    shutil.copyfile(str(template), str(unit_dir / "src" / template.name))
    print("Created %s (%s):" % (name, lang))
    print("  %s" % (unit_dir / "inc"))
    print("  %s" % (unit_dir / "src" / template.name))
    print("Build it with: ws build %s" % name)


def do_build(unit, build_type, build_all):
    ensure_initialised()
    env, cmake = require_tools()
    preset = preset_for(build_type)
    print("Configuring (%s)..." % preset)
    if subprocess.call([cmake, "--preset", preset], cwd=str(REPO), env=env) != 0:
        sys.exit(1)
    cmd = [cmake, "--build", "--preset", preset]
    if build_all:
        print("Building all units...")
    else:
        print("Building %s..." % unit)
        cmd += ["--target", unit]
    if subprocess.call(cmd, cwd=str(REPO), env=env) != 0:
        sys.exit(1)
    return preset


def cmd_build(args):
    cfg = load_config()
    unit = None if args.all else resolve_unit(args.unit, cfg)
    preset = do_build(unit, args.type, args.all)
    print()
    if unit:
        print("Build completed. Run it with:\n  %s" % exe_path(unit, preset))
    else:
        print("Build completed: %s" % (REPO / "build" / preset / "bin"))


def cmd_run(args):
    cfg = load_config()
    unit = resolve_unit(args.unit, cfg)
    preset = do_build(unit, args.type, False)
    exe = exe_path(unit, preset)
    print("\n--- running %s ---" % unit)
    sys.stdout.flush()
    sys.exit(subprocess.call([str(exe)] + args.extra))


def remove_tree(path):
    if path.is_symlink():
        path.unlink()
        return

    def fix_and_retry(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    try:
        if sys.version_info >= (3, 12):
            shutil.rmtree(str(path), onexc=fix_and_retry)
        else:
            shutil.rmtree(str(path), onerror=fix_and_retry)
    except OSError as exc:
        die("could not remove %s: %s (is a program from it still running?)" % (path, exc))


def cmd_clean(args):
    build_dir = REPO / "build"
    if args.type == "all":
        targets = [build_dir]
    else:
        targets = sorted(build_dir.glob("*-" + args.type)) if build_dir.is_dir() else []
    targets = [t for t in targets if t.exists() or t.is_symlink()]
    if not targets:
        print("Nothing to clean.")
        return
    for t in targets:
        # never delete anything outside <repo>/build
        if build_dir != t and build_dir not in t.parents:
            die("refusing to delete %s" % t)
        print("Removing %s" % t)
        remove_tree(t)
    print("Clean done.")


def cmd_list(_args):
    cfg = load_config()
    units = list_units(cfg)
    print("Units in %s/:" % cfg["units_dir"])
    if not units:
        print("  (none) - create one with: ws new <name>")
    for d in units:
        sources = unit_sources(d)
        info = "%d source file(s)" % len(sources) if sources else "no sources in src/ (skipped by CMake)"
        print("  %-28s %-6s %s" % (d.name, unit_langs(sources), info))


def cmd_info(_args):
    cfg = load_config()
    env = tool_env()
    version_file = HERE / "VERSION"
    version = version_file.read_text().strip() if version_file.exists() else "?"
    print("Repo        : %s" % REPO)
    print("build_tools : %s (workflow v%s)" % (BUILD_TOOLS, version))
    print("Units dir   : %s" % cfg["units_dir"])
    print("Standards   : C%s, C++%s (default language: %s)" % (cfg["c_standard"], cfg["cxx_standard"], cfg["default_lang"]))
    print("Presets     : %s-debug, %s-release" % (OS_TAG, OS_TAG))
    for tool in ("cmake", "ninja", "gcc", "g++", "gdb"):
        path = find_tool(tool, env)
        print("%-12s: %s" % (tool, ("%s  [%s]" % (first_line([path, "--version"], env), path)) if path else "NOT FOUND"))


def sanitize(name):
    return re.sub(r"[^A-Za-z0-9_]", "_", name) or "Workspace"


def cmd_init(args):
    name = sanitize(args.name or REPO.name)
    subs = {
        b"@PROJECT_NAME@": name.encode(),
        b"@UNITS_DIR@": args.units_dir.encode(),
        b"@C_STANDARD@": str(args.c_std).encode(),
        b"@CXX_STANDARD@": str(args.cxx_std).encode(),
        b"@DEFAULT_LANG@": args.lang.encode(),
    }
    tpl_root = HERE / "templates" / "repo"
    created, skipped = [], []
    for src in sorted(tpl_root.rglob("*")):
        if src.is_dir():
            continue
        rel = str(src.relative_to(tpl_root)).replace("@PROJECT_NAME@", name)
        dest = REPO / rel
        if dest.exists() and not args.force:
            skipped.append(rel)
            continue
        data = src.read_bytes()
        for key, value in subs.items():
            data = data.replace(key, value)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        if dest.suffix == ".sh":
            dest.chmod(dest.stat().st_mode | 0o111)
        created.append(rel)
    units = REPO / args.units_dir
    units.mkdir(parents=True, exist_ok=True)
    (units / ".gitkeep").touch()
    print("Initialised '%s' in %s" % (name, REPO))
    for rel in created:
        print("  created  %s" % rel)
    for rel in skipped:
        print("  skipped  %s (exists; use --force to overwrite)" % rel)
    print("\nNext steps:\n  ws new <name>        create a unit\n  ws build <name>      build it\n"
          "  git add -A && git commit -m \"Add build workflow\"")


# ----------------------------------------------------------------------------- CLI
def build_parser():
    p = argparse.ArgumentParser(prog="ws", description="Create, build, run and clean C/C++ units "
                                "(same commands on Linux and Windows).")
    sub = p.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    s = sub.add_parser("init", help="generate the per-repo files (CMake, presets, VS Code, README, ...)")
    s.add_argument("--name", help="project name (default: repo folder name)")
    s.add_argument("--units-dir", default="source_code", help="folder that holds the units (default: source_code)")
    s.add_argument("--c-std", type=int, default=11, choices=[90, 99, 11, 17, 23])
    s.add_argument("--cxx-std", type=int, default=17, choices=[98, 11, 14, 17, 20, 23])
    s.add_argument("--lang", choices=["c", "cpp"], default="cpp", help="default language for new units")
    s.add_argument("--force", action="store_true", help="overwrite existing files")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("new", help="create a unit: <units_dir>/<name>/{inc,src}")
    s.add_argument("name")
    s.add_argument("--lang", choices=["c", "cpp"], help="default: from ws.json")
    s.set_defaults(func=cmd_new)

    for cmd, func, text in (("build", cmd_build, "configure and build one unit"),
                            ("run", cmd_run, "build one unit and run it (arguments after '--')")):
        s = sub.add_parser(cmd, help=text)
        s.add_argument("unit", nargs="?", help="unit name (menu if omitted)")
        s.add_argument("-t", "--type", type=str.lower, choices=["debug", "release"], default="debug")
        if cmd == "build":
            s.add_argument("--all", action="store_true", help="build every unit")
        s.set_defaults(func=func)

    s = sub.add_parser("clean", help="delete build output (build/)")
    s.add_argument("-t", "--type", type=str.lower, choices=["all", "debug", "release"], default="all")
    s.set_defaults(func=cmd_clean)

    sub.add_parser("list", help="list units").set_defaults(func=cmd_list)
    sub.add_parser("info", help="show repo, configuration and tool versions").set_defaults(func=cmd_info)
    return p


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    args = build_parser().parse_args(argv)
    args.extra = extra
    args.func(args)


if __name__ == "__main__":
    main()
