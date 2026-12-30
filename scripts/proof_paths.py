"""Trace selected claims through the audited direct uses, without loading Lean.

Paths follow references in types and proof terms. Only project-prefixed
sources occur in direct-uses.tsv. A missing path in this display does not
assert logical independence. All named roots have their own axiom audit.
"""
from pathlib import Path
from collections import defaultdict, deque

base = Path(__file__).resolve().parents[1]
ev = base / "evidence"
roots = (base / "audit/roots.txt").read_text(encoding="utf-8").split()
edges = defaultdict(set)
for line in (ev / "direct-uses.tsv").read_text(encoding="utf-8").splitlines():
    source, target = line.split("\t")
    if target.startswith(("Bianchi32.", "BianchiAttractor.", "BianchiPast.", "BianchiZero.", "_private.Bianchi")):
        edges[source].add(target)

def trace(entry):
    paths = {entry: [entry]}
    queue = deque(paths)
    while queue:
        head = queue.popleft()
        for target in sorted(edges.get(head, ())):
            if target not in paths:
                paths[target] = paths[head] + [target]
                queue.append(target)
    return paths

paths = trace("Bianchi32.main")
source_paths = trace("Bianchi32.source_refutation")
for dep in ("source_witness", "initial_continuous", "initial_open", "mixed_for_equations",
            "Transport.sampling", "Transport.continuation", "Transport.direct_arcs",
            "Chamber.aiming", "Occ.select", "Flight.approximable", "synchronize"):
    if "Bianchi32."+dep not in source_paths:
        raise RuntimeError(f"Unreached from source_refutation: {dep}")
expected = {"Bianchi32."+i for i in (
    "Transport.main_of_estimates", "Transport.sampling", "Transport.continuation",
    "Transport.direct_arcs", "Quant.run_series", "Quant.one_block", "Quant.follow_chain",
    "Quant.Guard.step", "Quant.arc_of_abs", "Quant.arc_of_direct", "Quant.scatter_jet",
    "Quant.free_step", "Quant.terminal_family", "Occ.select", "Occ.exists_window",
    "Occ.badHits_bound", "Occ.terminal_centers", "Occ.has_budget", "Flight.approximable",
    "Chamber.aiming",
    "synchronize", "cutTime_cont", "cut_simultaneous",
    "Lane.stays_negative", "Lane.potential_nondecreasing", "approach_growth",
    "limit_near", "dense_near_of_access","residual_of_shots","refutation_of_shots",
    "Aim.target", "Aim.opposite","Aim.access_of_legs", "Transport.pencil_of_windows",
    "Transport.draw", "Transport.taper","Transport.limit_pencil", "Transport.flattening",
    "Transport.expansion","Transport.covers", "Transport.stop_estimate")}
missing = expected.difference(paths)
if missing:
    raise RuntimeError(f"Unreached project references: {missing}")
rows = ["audited_root\tproject_edges_from_main\tpath_from_main"
        "\tproject_edges_from_source_refutation\tpath_from_source_refutation"]
for root in roots:
    row = [root]
    for visits in (paths,source_paths):
        if root in visits:
            path = visits[root]
            row += [str(len(path)-1)," -> ".join(path)]
        else:
            row += ["",""]
    rows.append("\t".join(row))
(ev / "proof-paths.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
print("Audited roots reached from Bianchi32.main along project references:",
      len(set(roots).intersection(paths)), "of", len(roots))
print("Audited roots reached from Bianchi32.source_refutation along project references:",
      len(set(roots).intersection(source_paths)), "of", len(roots))
