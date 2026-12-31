"""Verify the frozen inspection package using only Python's standard library.

This checks local file integrity and consistency of recorded evidence. It
does not run Lean and it cannot authenticate the origin of the manifest.
"""
from pathlib import Path, PurePosixPath
import csv, hashlib, json, re

base = Path(__file__).resolve().parents[1]
def require(test, detail):
    if not test:
        raise ValueError(detail)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_record(name):
    return json.loads((base/"evidence"/(name+".json")).read_bytes())

def check():
    entries = {}
    for line in (base/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
        checksum, name = line.split("  ", 1)
        p = PurePosixPath(name)
        require(not p.is_absolute() and ".." not in p.parts and ":" not in name
                and "\\" not in name and p.as_posix()==name, "path "+name)
        require(name not in entries and re.fullmatch("[0-9a-f]{64}", checksum), name)
        file = base / name
        require(file.resolve().is_relative_to(base) and file.is_file(), name)
        require(digest(file)==checksum, "changed file "+name)
        entries[name] = checksum
    for name in ("README.md","paper/paper.pdf","CITATION.cff","LICENSE","LICENSE-TEXT.md","paper/paper.tex",
                 "audit/roots.txt","audit/Contract.lean","Proof/Bianchi32/Selection.lean",
                 "Proof/Bianchi32/Sampling.lean","Proof/Bianchi32/Continuation.lean","Proof/Bianchi32/Main.lean"):
        require(name in entries, "missing "+name)
    for name in entries:
        if name.endswith(".md"):
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", (base/name).read_text(encoding="utf-8")):
                if not target.startswith(("https://","http://","#")):
                    require(target.split("#")[0] in entries, "broken local link "+target)
    a = read_record("verification")
    b = read_record("clean-verification")
    comp = read_record("reproduction")
    for key in ("roots","sources","export"):
        require(a[key]==b[key], "difference in "+key)
    for section in ("sources",):
        for name, checkval in a[section].items():
            require(entries.get(name)==checkval, "checked input "+name)
    for name, checkval in comp["byte_identical_upstream_inputs"].items():
        require(entries.get(name)==checkval, "upstream "+name)
    for name, checkval in comp["same_output_files"].items():
        require(entries["evidence/"+name]==checkval, "build output "+name)
    for kind in ("version","contract","replay","axioms","nanoda"):
        for run in (a,b):
            require(run[kind]["exit"] == 0 and run[kind]["sha256"] == entries["evidence/"+kind+".log"],
                    "recorded result "+kind)
    require(a["export"] == comp["identical_export"], "export")
    require(comp["builds"][1]["project_build_initially_absent"] and
            all(r["exit"]==0 for r in comp["builds"]), "build record")
    require(entries["evidence/clean-build.log"]==comp["clean_build_log_sha256"], "clean build log")
    control=read_record("control")
    require(control["standard"]["exit"]==0 and control["without_choice"]["exit"]!=0
            and control["without_choice"]["choice_in_output"], "external negative control")
    roots=(base/"audit/roots.txt").read_text(encoding="utf-8").split()
    require(roots==a["roots"] and len(set(roots))==len(roots), "roots")
    with (base/"evidence/roots.tsv").open(encoding="utf-8",newline="") as fp:
        rows=list(csv.DictReader(fp,delimiter="\t"))
    require([r["root"] for r in rows]==roots, "root table")
    allowed={"propext","Classical.choice","Quot.sound"}
    require(all(set(filter(None,r["axioms"].split(", ")))<=allowed for r in rows), "axiom report")
    require(a["export"]["theorem_records_verified"] == len(roots), "missing export records")
    for result in ("main","Transport.sampling","Transport.continuation","baire_refutation",
                   "mixed_for_equations","source_refutation","source_witness","singles_closed",
                   "solution_iff","singles_exact","Transport.main_of_estimates","Transport.direct_arcs",
                   "Curvature.finite_passage", "measure_equations", "source_measure",
                   "measure_inclusion", "category_measure_split", "mixed_null",
                   "late_intersection_null", "repeats_null"):
        require("Bianchi32."+result in roots, result)
    with (base/"evidence/proof-paths.tsv").open(encoding="utf-8",newline="") as fp:
        records = list(csv.DictReader(fp,delimiter="\t"))
        paths = {r["audited_root"]:r["path_from_main"] for r in records}
        split = {r["audited_root"]:r["path_from_category_measure_split"] for r in records}
    for result in ("Bianchi32.source_measure", "Bianchi32.source_refutation"):
        require(split.get(result)=="Bianchi32.category_measure_split -> "+result,
                "missing branch "+result)
    for result in ("Bianchi32.Occ.band_events", "Bianchi32.Occ.separated_ae",
                   "Bianchi32.Occ.no_pair_limit", "Bianchi32.Occ.single_limits"):
        record = next(r for r in records if r["audited_root"]==result)
        for anchor in ("source_measure","measure_equations"):
            require(record["path_from_"+anchor].endswith(" -> "+result), "missing path "+result)
    require(list(paths)==roots, "path coverage")
    for key in ("sampling","continuation","main_of_estimates"):
        target="Bianchi32.Transport."+key
        require(paths[target]=="Bianchi32.main -> "+target, "missing direct path "+target)
    require({k for k in entries if k.startswith(("Proof/","audit/"))}==set(a["sources"]),
            "unaudited source")
    require(all(run["dependency_pins_verified"] for run in (a,b)), "package pins")
    require(set(entries).issuperset({"paper/formal.tex","evidence/contract.log",
           "Proof/Bianchi32/Statement.lean","Proof/Bianchi32/Measure.lean","paper/measure.tex"}), "scope files")
    print("Snapshot OK.",len(entries),"files,",len(roots),"audited roots, two consistent records.")
    print("Both branches of category_measure_split and the analytic proof paths are present.")
    return entries

if __name__=="__main__":
    check()
