"""Write the project import graph and a root-by-root audit table."""
from pathlib import Path
import hashlib
import re
import json

root = Path(__file__).resolve().parents[1]
proof = root / "Proof"
ev = root / "evidence"
checked = json.loads((ev / "verification.json").read_bytes())
for relative, expected in checked["sources"].items():
    if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
        raise ValueError(f"{relative} has changed since the audit")
for name in ("axioms", "contract", "version", "replay", "nanoda"):
    if hashlib.sha256((ev / (name + ".log")).read_bytes()).hexdigest() != checked[name]["sha256"]:
        raise ValueError(f"{name} log mismatch")
    if checked[name]["exit"] != 0:
        raise ValueError(name)
edges = {}
for path in [*sorted(proof.glob('*.lean')), *sorted(proof.glob('Bianchi*/*.lean'))]:
    module = ".".join(path.relative_to(proof).with_suffix("").parts)
    edges[module] = re.findall(r"^public import (Bianchi(?:Zero|Past|Attractor|32)(?:\.\w+)?)$",
                               path.read_text(encoding="utf8"), flags=re.M)
seen = set()
stack = set()


def walk(name):
    if name in stack:
        raise ValueError(f"cycle at {name}")
    if name not in seen:
        stack.add(name)
        for dep in edges[name]:
            walk(dep)
        stack.remove(name)
        seen.add(name)


walk("Bianchi32")
if seen != set(edges):
    raise ValueError("unreachable project files")
graph = ['digraph project {', '  rankdir=LR',
         '  node [fontname="Helvetica", shape=box, style=rounded]']
for mod, deps in edges.items():
    label = mod.split(".")[-1]
    graph.append(f'  "{mod}" [label="{label}"]')
    graph.extend(f'  "{mod}" -> "{d}"' for d in deps)
graph.append("}")
(ev / "modules.dot").write_text("\n".join(graph) + "\n", encoding="utf8", newline="\n")

axioms = dict(re.findall(r"'([^\n]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",
                        (ev / "axioms.log").read_text(encoding="utf8")))
if set(axioms) != set(checked["roots"]):
    raise ValueError("missing roots")
direct = {}
for line in (ev / "direct-uses.tsv").read_text(encoding="utf8").splitlines():
    name, dep = line.split("\t")
    direct.setdefault(name, set()).add(dep)
lines = ["root\taxioms\tdirect_project_dependencies"]
for name in checked["roots"]:
    deps = sorted(d for d in direct[name] if d.startswith(("BianchiZero.", "BianchiPast.", "BianchiAttractor.", "Bianchi32.", "_private.Bianchi")))
    lines.append("\t".join([name, axioms[name], ", ".join(deps)]))
(ev / "roots.tsv").write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")
print("Project modules",len(edges),"direct imports",sum(map(len, edges.values())))
print("Reachable declarations with project prefix and outgoing edges",len(direct))
print("Direct uses from those declarations",sum(map(len,direct.values())))
print("Roots",len(axioms),"axiom lists",set(axioms.values()))
