"""Compare the documentation tables and examples with the source files.

Standard library only. The package is read as text and as an AST, never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["README.md"] + sorted(f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md"))
TEXT = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
CODE = (ROOT / "ovos_wikipedia" / "__init__.py").read_text(encoding="utf-8")
TREE = ast.parse(CODE)
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
DOCKERFILE = (ROOT / "Dockerfile").read_text(encoding="utf-8")
TESTS = (ROOT / "test" / "unittests" / "test_wikipedia_solver.py").read_text(encoding="utf-8")

errors = []
checked = []


def same(what, documented, source):
    checked.append(what)
    if documented != source:
        errors.append(f"{what}\n  documented: {documented}\n  source:     {source}")


def table(page, first_header):
    """Rows of the table of `page` whose first header cell is `first_header`."""
    lines = TEXT[page].splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"| {first_header} |"):
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([c.strip() for c in row.strip("|").split("|")])
            return rows
    errors.append(f"{page}: no table with the header '{first_header}'")
    return []


def bare(cell):
    return cell.replace("`", "")


def blocks(page, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```$", TEXT[page], re.S | re.M)


classes = {n.name: n for n in TREE.body if isinstance(n, ast.ClassDef)}


def method(cls, name):
    return next(n for n in classes[cls].body if isinstance(n, ast.FunctionDef) and n.name == name)


def signature(cls, name):
    args = method(cls, name).args
    names = [a.arg for a in args.args[1:]]
    defaults = [None] * (len(names) - len(args.defaults)) + list(args.defaults)
    parts = [n if d is None else f"{n}={ast.unparse(d)}" for n, d in zip(names, defaults)]
    return f"{name}({', '.join(parts)})"


def fields(cls):
    out = []
    for node in classes[cls].body:
        if isinstance(node, ast.AnnAssign):
            default = "required" if node.value is None else ast.unparse(node.value)
            out.append((node.target.id, ast.unparse(node.annotation), default))
    return out


def calls(attr):
    """Method names that the engine calls on `self.<attr>`."""
    return sorted({n.func.attr for n in ast.walk(TREE)
                   if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and ast.unparse(n.func.value) == f"self.{attr}"})


config_reads = [n for n in ast.walk(TREE)
                if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.config.get"]
# `lang` is read by AbstractAgentEngine in ovos-plugin-manager, not by this file
config_keys = sorted({n.args[0].value for n in config_reads} | {"lang"})

entry_points = sorted((group, name, target.split(":")[1])
                      for group, items in PROJECT["entry-points"].items()
                      for name, target in items.items())
same("README.md entry points",
     sorted(tuple(map(bare, row)) for row in table("README.md", "Group")), entry_points)
plugin_name = next(n for g, n, _ in entry_points if g == "opm.agents.retrieval")
toolbox_name = next(n for g, n, _ in entry_points if g == "opm.agents.toolbox")

rows = table("README.md", "Key")
same("README.md config keys", sorted(bare(r[0]) for r in rows), config_keys)
same("README.md keys with no default", sorted(bare(r[0]) for r in rows if r[1] == "not set"),
     sorted(n.args[0].value for n in config_reads if len(n.args) == 1))

toolbox_id = next(ast.literal_eval(n.value) for n in classes["WikipediaToolbox"].body
                  if isinstance(n, ast.Assign) and n.targets[0].id == "toolbox_id")
same("toolbox_id and the entry point name", toolbox_id, toolbox_name)

same("docs/search.md methods", [bare(r[0]) for r in table("docs/search.md", "Method")],
     [signature("WikipediaRetrievalEngine", m) for m in ("search", "query")])
same("docs/search.md result fields",
     [tuple(map(bare, r[:3])) for r in table("docs/search.md", "Field")], fields("WikipediaResult"))

attrs = {"extractive_qa": "_extractive_qa", "reranker": "_reranker",
         "keyword_extractor": "_kword_extractor"}
same("docs/search.md sub-plugin calls",
     sorted((bare(r[0]), bare(r[2])) for r in table("docs/search.md", "Key")),
     sorted((key, ",".join(calls(attr))) for key, attr in attrs.items()))

timeouts = set(re.findall(r"timeout=(\d+)", CODE))
same("docs/search.md timeout", set(re.findall(r"timeout of (\d+) seconds", TEXT["docs/search.md"])),
     timeouts)
same("docs/search.md parallel requests",
     re.findall(r"at most (\d+) requests", TEXT["docs/search.md"]),
     re.findall(r"max_workers=(\d+)", CODE))
same("docs/search.md position factor",
     re.findall(r"`1 - ([\d.]+) × position`", TEXT["docs/search.md"]),
     re.findall(r"page_mod = 1 - \(idx \* ([\d.]+)\)", CODE))
markers = next(ast.literal_eval(n.value) for n in ast.walk(TREE)
               if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "disambiguation_indicators")
same("docs/search.md disambiguation markers",
     [m for m in markers if f"`{m}`" in TEXT["docs/search.md"]], markers)

(tool, arguments, result), = table("docs/toolbox.md", "Tool")
tool_names = [ast.literal_eval(k.value) for n in ast.walk(TREE)
              if isinstance(n, ast.Call) and ast.unparse(n.func) == "AgentTool"
              for k in n.keywords if k.arg == "name"]
same("docs/toolbox.md tool name", [bare(tool)], tool_names)
same("docs/toolbox.md arguments", re.findall(r"`(\w+)` \(`(\w+)`\)", arguments),
     [(n, t) for n, t, _ in fields("SearchWikipediaArgs")])
same("docs/toolbox.md result field", re.findall(r"`(\w+)`", result)[:1],
     [n for n, _, _ in fields("SearchWikipediaOutput")])

top_k = signature("WikipediaRetrievalEngine", "search").split("top_k=")[1].rstrip(")")
same("docs/toolbox.md maximum pairs",
     re.findall(r"maximum of (\d+) pairs", TEXT["docs/toolbox.md"]), [top_k])

for row in table("docs/toolbox.md", "Message"):
    topic = bare(row[0])
    in_test = topic.replace(f".{toolbox_id}.", ".{tb.toolbox_id}.")
    same(f"docs/toolbox.md topic {topic} is in the unit tests", in_test in TESTS, True)

image = re.search(r"^FROM (\S+)", DOCKERFILE, re.M).group(1)
same("docs/docker.md base image", re.findall(r"starts from `([^`]+)`", TEXT["docs/docker.md"]), [image])
same("docs/docker.md packages", re.findall(r"^- `([^`]+)`$", TEXT["docs/docker.md"], re.M),
     re.findall(r'pip install --no-cache-dir "?([^"\s]+)', DOCKERFILE))
expose = re.search(r"^EXPOSE (\d+)", DOCKERFILE, re.M).group(1)
same("docs/docker.md port", re.findall(r'8390:(\d+)', TEXT["docs/docker.md"]), [expose, expose])
persona_lines = re.findall(r"^\s+'(.*)' \\?", DOCKERFILE, re.M)
same("docs/docker.md persona file", json.loads(blocks("docs/docker.md", "json")[0]),
     json.loads("".join(persona_lines).split("' >")[0]))

for page in PAGES:
    for block in blocks(page, "json"):
        persona = json.loads(block)
        for name, cfg in persona.items():
            if name == plugin_name:
                same(f"{page} persona config keys", sorted(set(cfg) - set(config_keys)), [])
        ours = [h for h in persona["handlers"] if "wikipedia" in h]
        same(f"{page} persona handler name", ours, [plugin_name] * len(ours))
    for block in blocks(page, "python"):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_wikipedia":
                same(f"{page} imported names",
                     [a.name for a in node.names if a.name not in classes], [])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and node.func.attr in ("search", "query"):
                known = [a.arg for a in method("WikipediaRetrievalEngine", node.func.attr).args.args]
                same(f"{page} arguments of {node.func.attr}()",
                     [k.arg for k in node.keywords if k.arg not in known], [])

for what in checked:
    print(f"compared: {what}")
print("not run: the install, docker and curl commands and the Python examples (network)")
for error in errors:
    print(f"DIFF {error}")
print(f"comparisons: {len(checked)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
