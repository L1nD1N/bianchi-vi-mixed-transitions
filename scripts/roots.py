"""Enumerate the public lemma and theorem roots, including dotted names."""
from pathlib import Path
import re
base = Path(__file__).resolve().parents[1]
names = []
for f in sorted((base/'Proof'/'Bianchi32').glob('*.lean')):
    stack = []
    for line in f.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('namespace '):
            stack.append(line.split()[1])
        elif line.startswith('end '):
            assert stack.pop() == line.split()[1]
        elif m := re.match(r"^(?:@\[.*\] )?(?:lemma|theorem) ([\w'.]+)",line):
            names.append('.'.join([*stack, m[1]]))
    assert not stack, f
for required in ("main", "measure_equations", "measure_inclusion", "source_measure", "mixed_null",
                 "late_intersection_null", "repeats_null", "category_measure_split",
                 "source_witness", "source_refutation", "baire_refutation", "mixed_for_equations", "residual_mixed", "Transport.main_of_estimates",
                 "Transport.continuation", "Transport.sampling", "Transport.direct_arcs"):
    assert "Bianchi32." + required in names, required
names += ['BianchiAttractor.equations_match','BianchiAttractor.ratio_chart','BianchiAttractor.lu_chart']
assert len(set(names)) == len(names) and 'Bianchi32.conclusion_of_access' in names
def write(name, lines):
    (base/'audit'/name).write_text(''.join(f'{s}\n' for s in lines),encoding='utf-8',newline='\n')
write('roots.txt', names)
write('Axioms.lean', ['import Bianchi32', ''] + ['#print axioms '+n for n in names])
print(f'{len(names)} audit roots')
