#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source files.

Standard library only: the sources are read as text or as an AST, never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
compared = []


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check(label, expected, found):
    compared.append(label)
    if expected != found:
        errors.append(f"{label}: source gives {expected!r}, pages give {found!r}")


def rows(page, first_header):
    """Cells of the table whose first header cell is `first_header`, without backticks."""
    out, inside = [], False
    for line in read(page).splitlines():
        cells = [c.strip().replace("`", "") for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and not cells[0].startswith(":"):
            out.append(cells)
    return out


def blocks(page, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```", read(page), re.S | re.M)


def const(node):
    return node.value if isinstance(node, ast.Constant) else None


source = read("ovos_tts_plugin_espeakng/__init__.py")
tree = ast.parse(source)
funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]

# configuration keys and defaults
defaults = {const(c.args[0]): const(c.args[1]) for c in calls
            if ast.unparse(c.func) == "config.setdefault" and const(c.args[1]) is not None}
binary_keys = [const(c.args[0]) for c in calls
               if ast.unparse(c.func) == "self.config.get" and const(c.args[0]) is not None]
options = ast.literal_eval(next(n.iter for n in funcs["get_tts"].body if isinstance(n, ast.For)))
engine = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "EspeakNGTTS")
programs = [const(c.args[0]) for c in ast.walk(engine)
            if isinstance(c, ast.Call) and ast.unparse(c.func) == "find_executable"]
table = {r[0]: r[1] for r in rows("README.md", "Key")}
check("config keys", sorted([*defaults, *binary_keys, *dict(options)]), sorted(table))
effects = {r[0]: r[2] for r in rows("README.md", "Key")}
for key, flag in options:
    check(f"flag of {key}", True, f"({flag})" in effects.get(key, ""))
for key, value in defaults.items():
    check(f"default of {key}", value, table.get(key))
check("default programs", ", else ".join(programs), table.get("binary"))

# entry points
entry = tomllib.loads(read("pyproject.toml"))["project"]["entry-points"]
module = next(iter(entry["opm.tts"]))
for block in blocks("README.md", "json"):
    tts = json.loads(block)["tts"]
    check("module in the JSON block", module, tts["module"])
config_entry = next(iter(entry["opm.tts.config"]))
check("config entry point in voices.md", True,
      f"`{config_entry}`, in the group `opm.tts.config`" in read("docs/voices.md"))

# voice configurations
voices = []
for node in ast.walk(funcs["_get_voices"]):
    if isinstance(node, ast.Dict):
        data = {const(k): v for k, v in zip(node.keys, node.values)}
        if "voice" in data:
            meta = {const(k): const(v) for k, v in zip(data["meta"].keys, data["meta"].values)}
            suffix = const(data["meta"].values[0].right).strip()
            voices.append([const(data["voice"]), meta["gender"], suffix])
            check("priority and offline", True, meta["offline"] and
                  f"has the priority {meta['priority']} and is marked as offline" in read("docs/voices.md"))
check("voice table", voices,
      [[r[0], r[1], r[2].split('"')[1]] for r in rows("docs/voices.md", "voice")])

# SSML tags
keyword = next(k for c in calls for k in c.keywords if k.arg == "ssml_tags")
tags = [const(e) for e in keyword.value.elts]
line = next(ln for ln in read("docs/voices.md").splitlines() if ln.startswith("`speak`"))
check("SSML tags", tags, re.findall(r"`([^`]+)`", line))

# espeak-ng command
argv = next(c for c in ast.walk(funcs["get_tts"])
            if isinstance(c, ast.Call) and ast.unparse(c.func) == "subprocess.call").args[0]
flags = [const(e) for e in argv.elts if const(e)]
check("command flags", flags,
      [w for w in blocks("docs/voices.md", "text")[0].split() if w.startswith("-")])

# get_tts arguments and the error message
args = funcs["get_tts"].args
names = [a.arg for a in args.args[1:]]
values = ["required"] * (len(names) - len(args.defaults)) + [str(const(d)) for d in args.defaults]
check("get_tts arguments and defaults", [list(p) for p in zip(names, values)],
      [r[:2] for r in rows("docs/python.md", "Argument")])
message = next(const(n.exc.args[0]) for n in ast.walk(funcs["validate_connection"])
               if isinstance(n, ast.Raise))
check("validator error", f"RuntimeError: {message}", blocks("docs/python.md", "text")[0].strip())

# Python examples parse and use names that exist
classes = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
for page in ("README.md", "docs/python.md"):
    for block in blocks(page, "python"):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom):
                check(f"import in {page}", True, all(a.name in classes for a in node.names))

# server and container
docker = read("Dockerfile")
port = re.search(r"^EXPOSE (\d+)", docker, re.M).group(1)
server = read("docs/server.md")
check("ports in server.md", {port}, set(re.findall(r"(?:localhost:|port `|-p )(\d{4})", server)))
check("engine name", True, f"--engine {module}" in server and f'"{module}"' in docker)
check("dev tag in docker.yml and server.md", True,
      "value=dev" in read(".github/workflows/docker.yml") and f"{module}:dev" in server)
compose = read("docker-compose.yml")
service = re.search(r"^services:\n\s+(\S+):", compose, re.M).group(1)
interval = re.search(r"interval: (\d+)s", compose).group(1)
check("compose service and interval", True,
      f"`{service}`" in server and f"every {interval} seconds" in server)

print(f"compared {len(compared)} items: " + "; ".join(dict.fromkeys(compared)))
print("NOT_RUN: apt-get, uv pip install, docker, curl, ovos-tts-server, espeak-ng, "
      "Python examples (they need the program, the package or the network)")
for error in errors:
    print("FAIL " + error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
