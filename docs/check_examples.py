#!/usr/bin/env python3
"""Compare the docs with the source. Reads files only; imports no package."""
import ast
import builtins
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_ocp_news_plugin"
errors = []


def check(what, documented, actual):
    if documented != actual:
        errors.append(f"{what}: docs say {documented!r}, source says {actual!r}")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


tree = ast.parse((PACKAGE / "extractors.py").read_text(encoding="utf-8"))
constants, functions, mappings = {}, {}, {}


def text(node):
    """The value of a string, a name or an f-string of names; else None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return constants.get(node.id)
    if isinstance(node, ast.JoinedStr):
        parts = [text(v.value if isinstance(v, ast.FormattedValue) else v) for v in node.values]
        return None if None in parts else "".join(parts)
    return None


for node in tree.body:
    if isinstance(node, ast.FunctionDef):
        functions[node.name] = node
    elif isinstance(node, ast.Assign) and node.targets[0].id == "URL_MAPPINGS":
        mappings = {text(k): v.id for k, v in zip(node.value.keys, node.value.values)}
    elif isinstance(node, ast.Assign):
        constants[node.targets[0].id] = text(node.value)


def calls(name):
    return {n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", "")
            for n in ast.walk(functions[name]) if isinstance(n, ast.Call)}


def delegate(name):
    """The source function that *name* returns the result of, or *name*."""
    other = calls(name) & set(functions)
    return other.pop() if other else name


def dict_keys(name):
    return {text(k): text(v) for n in ast.walk(functions[name]) if isinstance(n, ast.Dict)
            for k, v in zip(n.keys, n.values)}


def result_keys(name):
    """The keys of each dictionary with a uri that *name* builds."""
    return sorted({text(k) for n in ast.walk(functions[name]) if isinstance(n, ast.Dict)
                   and "uri" in [text(k) for k in n.keys] for k in n.keys})


def title(name):
    return dict_keys(delegate(name)).get("title") or "from the feed"


def addresses(name):
    found = set()
    for n in ast.walk(functions[delegate(name)]):
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("url", "json_path", "url_temp"):
            value = text(n.value)
            if value and n.targets[0].id == "url_temp":
                value = value.split("{")[0]
            found.add(value)
        elif isinstance(n, ast.Call) and n.args and getattr(n.func, "attr", getattr(n.func, "id", "")) in ("get", "urlopen"):
            found.add(text(n.args[0]))
    return {a for a in found if a and a.startswith("http")}


rows = re.findall(r"^\| `(http[^`]+)` \| `(\w+)` \| ([^|]+?) \| `([^`]+)` \|$",
                  read("docs/providers.md"), re.M)
check("prefix count in the table", len(rows), len(mappings))
check("prefixes", sorted(r[0] for r in rows), sorted(mappings))
for prefix, function, documented_title, address in rows:
    if mappings.get(prefix) != function:
        check(f"function of {prefix}", function, mappings.get(prefix))
        continue
    check(f"title of {function}", documented_title, title(function))
    if address not in addresses(function):
        check(f"address of {function}", address, sorted(addresses(function)))

for page in ("README.md", "docs/index.md"):
    counts = re.findall(r"(\d+) (?:news )?URL prefixes", read(page))
    check(f"prefix count in {page}", counts, [str(len(mappings))])

extraction = read("docs/extraction.md")
# rows of the "Result keys" table: the second cell holds only key names
key_rows = {source: sorted(re.findall(r"`(\w+)`", keys)) for source, keys in
            re.findall(r"^\| ([^|`]+?) \| ((?:`\w+`(?:, )?)+) \|$", extraction, re.M)}

rss = {n for n in set(mappings.values()) if "get_rss_first_stream" in calls(n)} - {"georgia_today"}
for name in sorted(rss):
    check(f"{name} adds an image", True, "image" in dict_keys(name))
    check(f"{name} removes the query string", True, "split" in calls(name))
    check(f"{name} result keys", key_rows.get("NPR News Now and the public radio stations"),
          result_keys(name))
# the exceptions that the page names, against the functions that keep the query string
unchanged = sorted(n for n in set(mappings.values())
                   if "get_rss_first_stream" in calls(delegate(n)) and "split" not in calls(delegate(n)))
exceptions = re.findall(r"^Each RSS function, except (.+?), removes the query string",
                        read("docs/providers.md"), re.M)
check("RSS functions that keep the query string",
      sorted(re.findall(r"`(\w+)`", "".join(exceptions))), unchanged)
for name in ("tsf", "gr1", "ft", "abc"):
    check(f"{name} result keys", key_rows.get("TSF, Rai GR1, Financial Times, ABC News Australia"),
          result_keys(name))

project = tomllib.loads(read("pyproject.toml"))["project"]
group = "opm.ocp.extractor"
entry_name, target = next(iter(project["entry-points"][group].items()))
readme = read("README.md")
for value in (group, entry_name):
    check(f"README names {value}", True, f"`{value}`" in readme)
check("class of the entry point", target.split(":")[1], "OCPNewsExtractor")

init = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
seis = next(ast.literal_eval(n.body[-1].value) for n in ast.walk(init)
            if isinstance(n, ast.FunctionDef) and n.name == "supported_seis")
check("supported_seis", re.findall(r"`supported_seis` \| The list `(\[[^`]*\])`", extraction),
      [str(seis).replace("'", '"')])

classes = {c.name: sorted(f.name for f in c.body if isinstance(f, ast.FunctionDef) and f.name != "__init__")
           for c in init.body if isinstance(c, ast.ClassDef)}
members = re.findall(r"^\| `(\w+)(?:\([^`]*\))?` \|", extraction, re.M)
check("members in the class table", sorted(members), classes.get("OCPNewsExtractor"))


def check_python(page, block):
    """Each imported package class exists, and each called name is defined."""
    nodes = list(ast.walk(ast.parse(block, page)))
    known = set(dir(builtins))
    for node in nodes:
        if isinstance(node, ast.ImportFrom):
            known.update(alias.asname or alias.name for alias in node.names)
            if node.module == "ovos_ocp_news_plugin":
                for alias in node.names:
                    check(f"{page}: class {alias.name} exists", True, alias.name in classes)
    for node in nodes:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            check(f"{page}: {node.func.id} is defined", True, node.func.id in known)


examples = 0
for page in ["README.md", *sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "docs").glob("*.md"))]:
    for address in re.findall(r"""news//(https?://[^"'`\s]+)""", read(page)):
        examples += 1
        check(f"{page}: {address} has a listed prefix", True,
              any(address.startswith(p) for p in mappings))
    for block in re.findall(r"```python\n(.*?)```", read(page), re.S):
        check_python(page, block)

print(f"compared {len(rows)} table rows with {len(mappings)} URL_MAPPINGS entries, "
      f"{len(rss)} RSS functions, {len(key_rows)} result key rows, {len(members)} class members, "
      f"the entry point, supported_seis and {examples} example addresses")
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
