"""Control for the independent checker's silent exit on success.

Check a tiny export twice. The second run removes Classical.choice from
the allowed list while keeping the input identical and must be rejected.
No mathematical assumptions are added to the project.
"""
from pathlib import Path
import tempfile
import json
import subprocess
from verify import env, proof, exe, digest, log

with tempfile.TemporaryDirectory(prefix="bz-check-") as work:
    nd = Path(work) / "control.ndjson"
    cfg = Path(work) / "check.json"
    basic = """Nat.add Nat.sub Nat.mul Nat.pow Nat.gcd Nat.div Nat.mod Nat.beq Nat.ble
        Nat.land Nat.lor Nat.xor Nat.shiftLeft Nat.shiftRight String.ofList Char.ofNat
        List eagerReduce Nat String String.mk Char optParam autoParam semiOutParam outParam
        Quot Quot.mk Quot.ind Quot.lift propext Classical.choice Quot.sound""".split()
    with nd.open("wb") as file:
        subprocess.run([exe("leanexport"), "Bianchi32", "--", *basic],
                       cwd=proof, env=env, stdout=file, check=True)
    stats = {"export_bytes": nd.stat().st_size, "sha256": digest(nd)}
    for case, permitted in [("standard", ["propext", "Classical.choice", "Quot.sound"]),
                            ("without_choice", ["propext", "Quot.sound"])]:
        cfg.write_text(json.dumps(dict(use_stdin=False, export_file_path=str(nd), num_threads=1,
            permitted_axioms=permitted, unpermitted_axiom_hard_error=True,
            nat_extension=True, string_extension=True)), encoding="utf8")
        res = subprocess.run([exe("nanoda_bin"), str(cfg)], cwd=proof, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        output = res.stdout.decode("utf8", errors="replace")
        stats[case] = {"exit": res.returncode, "choice_in_output": "Classical.choice" in output}
        if (case == "standard") != (res.returncode == 0):
            raise RuntimeError("Unexpected control result " + output[:250])
        if case == "without_choice" and "Classical.choice" not in output:
            raise RuntimeError("Could not verify the reason for rejection " + output[:250])
    (log / "control.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf8", newline="\n")
    print("PASS: same input accepted with the standard list and rejected without Classical.choice.")
