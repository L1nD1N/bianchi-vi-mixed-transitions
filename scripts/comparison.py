"""Compare two audited builds and the Bianchi 3.1 source snapshot.

Usage: python scripts/comparison.py SECOND_COPY BIANCHI_ATTRACTOR_GIT
The second copy must have started with no project .lake/build directory.
No command writes into either of the two supplied directories.
"""
from pathlib import Path
import argparse, hashlib, subprocess, json

base = Path(__file__).resolve().parents[1]
ev = base / "evidence"
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("second_copy", type=Path)
p.add_argument("bianchi_attractor_git", type=Path)
args = p.parse_args()
other = args.second_copy.resolve()
old = args.bianchi_attractor_git.resolve()
ref = "6087fc62bea159f9edbf8964e80244e7ca8a9672"

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def read(folder, name):
    return json.loads((folder/"evidence"/(name+".json")).read_bytes())

def git(*args):
    return subprocess.check_output(["git", "-C", str(old), *args])

def require(t, msg):
    if not t:
        raise ValueError(msg)

require(other != base, "supply an independent build directory")
require(git("rev-parse", ref).decode().strip() == ref, "upstream commit")
upstream = git("ls-tree", "-r", "--name-only", ref, "Proof").decode().splitlines()
upstream = [s for s in upstream if s.endswith(".lean") or s.endswith("/lean-toolchain")]
mapping = {x:x for x in upstream}
mapping.update({"UPSTREAM-MIT.txt":"UPSTREAM-MIT.txt", "UPSTREAM-ATTRACTOR-LICENSE":"LICENSE"})
matches = {}
for path,src in mapping.items():
    expected = git("show", ref+":"+src)
    require(expected == (base/path).read_bytes(), "upstream mismatch "+path)
    matches[path] = sha(expected)

a,b = [read(where,"verification") for where in (base,other)]
for key in ("sources","roots","export","dependency_pins_verified"):
    require(a[key] == b[key], "audit differs "+key)
require(a["dependency_pins_verified"], "dependency audit")
for name,checksum in a["sources"].items():
    for folder in (base,other):
        require(sha((folder/name).read_bytes()) == checksum, "changed input "+name)
for key in ("version","contract","axioms","replay","nanoda"):
    for folder,info in [(base,a),(other,b)]:
        require(info[key]["exit"] == 0, "failed "+key)
        require(sha((folder/"evidence"/(key+".log")).read_bytes()) == info[key]["sha256"], key+" hash")
checks = {}
for s in ("axioms.log","contract.log","version.log","nanoda.log","replay.log","roots.tsv","proof-paths.tsv",
          "direct-uses.tsv","modules.dot","control.json","pins.json"):
    blob = (ev/s).read_bytes()
    require(blob == (other/"evidence"/s).read_bytes(), "output differs "+s)
    checks[s] = sha(blob)
for name in ("build","verify","roots","check_control","proof_paths","graph"):
    file = "scripts/"+name+".py"
    require((base/file).read_bytes()==(other/file).read_bytes(), "script differs "+name)
builds = [read(f, "build") for f in (base,other)]
require(all(v["exit"]==0 for v in builds), "build failure")
require(builds[1]["project_build_initially_absent"], "second directory was not clean")
clean = (other/"evidence"/"build.log").read_bytes()
require(b"Build completed successfully" in clean, "clean build log")
(ev/"clean-build.log").write_bytes(clean)
(ev/"clean-verification.json").write_bytes((other/"evidence"/"verification.json").read_bytes())
data = dict(builds=builds, same_checked_source_files=len(a["sources"]),
            same_audited_roots=len(a["roots"]), identical_export=a["export"],
            same_output_files=checks, clean_build_log_sha256=sha(clean),
            dependency_cache_shared=True, upstream_revision=ref,
            byte_identical_upstream_inputs=matches)
(ev/"reproduction.json").write_bytes((json.dumps(data,indent=2)+"\n").encode())
print("Identical checked inputs, audit roots and Lean export:",len(a["sources"]),len(a["roots"]),a["export"])
print("Other identical outputs:",len(checks))
print("Unchanged upstream Lean files:",sum(f.endswith(".lean") for f in matches))
