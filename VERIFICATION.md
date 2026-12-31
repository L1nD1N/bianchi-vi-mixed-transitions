# Verification record

31 December 2026 · Verification report · Lean 4.36.0

## What the proof checker establishes

The [paired theorem](Proof/Bianchi32/Measure.lean), `Bianchi32.category_measure_split`, compares residual families with families of full four-dimensional volume on the same constrained initial-state space. Both branches use the closed union of past limit sets and the same target. Volume is measured by pulling back to the four ratios with $R_1/A\ge0$. This gives no intrinsic volume statement on the boundary face.

The [topological theorem](Proof/Bianchi32/Main.lean) applies the [reduction](Proof/Bianchi32/Selection.lean) to the proved sampling and continuation theorems. The volume argument uses the earlier type I and II boundary result, whose proof is included in the audited dependency closure. The declarations below use the namespace `Bianchi32`.

| Declaration | What it establishes |
|---|---|
| [measure_equations](Proof/Bianchi32/Measure.lean) | For almost every ratio datum in the half-space, the original equations have a unique solution. Along it, $A$, $R_1R_3$, $R_1N_-$ and $R_3N_-$ tend to zero, and every past limit lies in the single-transition target. |
| [measure_inclusion](Proof/Bianchi32/Measure.lean) | A single measurable family in the positive sector has full four-volume in the half-space. It satisfies all four limits and the closed-union inclusion. |
| [source_measure, category_measure_split](Proof/Bianchi32/Measure.lean) | In the original state space, a family of full volume satisfies the inclusion and no residual family satisfies it. |
| [late_intersection_null, repeats_null, mixed_null](Proof/Bianchi32/Measure.lean) | The simultaneous-visit intersection, repeated product exceedances for any fixed positive threshold, and the specified mixed-limit event at strength at least $1/16$ each have volume zero. |
| [Transport.sampling](Proof/Bianchi32/Sampling.lean) | For every nonempty open set and every countable excluded angle set, the finite-window condition holds. The proof first obtains actual arcs with common positive bounds. |
| [Transport.continuation](Proof/Bianchi32/Continuation.lean) | A single countable exceptional set suffices to continue any admissible pencil to exact incoming states before the corner. |
| [main](Proof/Bianchi32/Main.lean) | Open dense simultaneous visits at every time cutoff, a dense $G_\delta$ intersection, a mixed limit with absolute product at least $1/16$ for every member, a dense $G_\delta$ of repeated strong visits, meagreness of every family with pointwise inclusion and failure of the residual inclusion. |
| [mixed_for_equations](Proof/Bianchi32/Main.lean) | On a residual set of positive data, the original equations have a unique solution and every such solution has the specified mixed limit. |
| [positiveChart, solution_iff](Proof/Bianchi32/Statement.lean) | A homeomorphism from the positive ratio chart to the physical sector and the exact solution equivalence for all real ratio inputs. |
| [singles_exact, singles_closed](Proof/Bianchi32/Statement.lean) | The named target is exactly the product-zero set on the constrained states with nonnegative $R_1$. It is closed. |
| [source_witness, source_refutation](Proof/Bianchi32/Statement.lean) | The union over every residual family of original states with $A>0$, $R_1\ge0$ contains an excluded mixed limit. Taking the closure cannot restore inclusion. |

The [statement audit](audit/Contract.lean) checks 20 separately written types by definitional equality or direct theorem application. These expand the visit conditions, the solution quantifiers, the product-zero test, the four limits, the full-volume condition, the closed union and the nullity of repeated visits for every positive threshold. The [elaborated conclusions](evidence/contract.log) record the named entry points.

[Section 7](paper/formal.tex) describes the formal proofs. For Theorem 1 the manuscript treats moving return sections, while Lean uses common elapsed times in the interactions and controls genuine solution families. For [Corollary 5](paper/measure.tex), Lean bounds the [volume of each band](Proof/Bianchi32/MeasureBands.lean), [sums over shells](Proof/Bianchi32/MeasureEvents.lean), [passes to continuous time](Proof/Bianchi32/MeasureSeparation.lean) and [excludes the remaining mixed limits](Proof/Bianchi32/MeasureLimits.lean). The checker verifies the conclusions via these proofs. It does not check the typeset derivations line by line.

## Build and independent checks

* [Toolchain](evidence/version.log) and [package revisions](evidence/pins.json). Lean 4.36.0 on Windows x86-64, release commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`. Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. All nine Git revisions matched the manifest, with no tracked dependency changes or additional nonignored Lean sources reported.
* [Build](evidence/build.log) and [clean project rebuild](evidence/clean-build.log). Both targets completed. The separate rebuild began without project object files. The dependency caches, toolchain and machine were shared. [Reproduction comparison](evidence/reproduction.json) includes the build flags, upstream file identities and matching evidence. [Run 1](evidence/verification.json) and [run 2](evidence/clean-verification.json) record the checked source hashes, roots, times and exit codes.
* [Root inventory](audit/roots.txt), [axiom results](evidence/axioms.log) and [root table](evidence/roots.tsv). The 1,619 roots comprise 1,616 public lemmas and theorems under Bianchi32 and three inherited source-correspondence results. Of these, 1,616 use all three standard axioms `propext`, `Classical.choice` and `Quot.sound`. Two use proper nonempty subsets and one uses none. The two analytic theorems and all principal conclusions use exactly the standard three. The 43 private lemmas in `Proof/Bianchi32` are outside the public inventory. Dependencies used from them are traversed in the replay. The project-source scan rejects placeholders and several trust-bypassing keywords.
* [Empty-environment replay](evidence/replay.log). The [driver](audit/Replay.lean) traverses the used constants, adds mutual inductives and required quotient declarations, then replays the closure into a new kernel environment. Each recovered declaration is compared with the loaded declaration. **53,724** declarations matched, including Lean, Mathlib and support definitions. The driver rejected unlisted axioms, unsafe and partial dependencies by construction.
* **Independent checker.** [The verification script](scripts/verify.py) computed 77 export entry points by following project references to stay below the Windows command length limit. It parsed the resulting version 3.1 NDJSON and found the actual theorem record with a proof body for **each of the 1,619 names**. The export, including the explicit list of primitives, contained 446,616,776 bytes. Its SHA-256 was `b4876830165ee14fb76d0c84d37876bba0440f92beedc006aca80df9a6f31cb3`. Nanoda accepted the export with hard rejection of unlisted axioms enabled. Successful runs have exit code zero and an empty log. The export is temporary and can be recreated. The [negative control](evidence/control.json) uses the same smaller export twice. Removing Classical.choice from the allowed list changes acceptance to rejection and the checker names that axiom.
* **Graphs.** The [module graph](evidence/modules.dot) contains 219 project modules and 301 direct project imports. The [reference table](evidence/direct-uses.tsv) contains 286,439 references from 3,391 declarations with outgoing edges, including project-private names. The [paths](evidence/proof-paths.tsv) reach 1,463 audited roots from `main`, 1,470 from `source_refutation`, 225 from `source_measure`, 221 from `measure_equations` and 1,489 from `category_measure_split` along project references. The path checker follows both branches of the paired theorem. It checks the topological route through selection, continuation and synchronization, and both measure routes through the dyadic bound, continuous-time separation and the type I and II boundary theorem. A blank path does not prove independence. Counts measure audit coverage, never mathematical progress.

## Supplementary diagnostics

The three diagnostic scripts were rerun in a separate directory. All six result files (the three logs, two CSV tables and the corner sample) matched the retained records byte for byte. These comparisons are local checks and are independent of the proof terms.

The [exact algebra log](evidence/identities.log) contains 51 SymPy checks, including propagation of both constraints, the signed change of variables, the support identity, the reflection maps, and the finite-level factorization. The [block runs](evidence/block-checks.csv) contain five regular itineraries at scales 128, 512 and 2048. The [variational runs](evidence/variation-checks.csv) integrate three tangent columns, adjust for the terminal hitting time, and compare the entire differential to the diagonal prediction of Section 3. The largest observed determinant discrepancy relative to the flux prediction was below $3\cdot10^{-11}$. Row-sum errors decreased on these three scales for each selected word.

In a [finite synchronization test](evidence/corner-check.json), a root search in the initial difference of two logarithms gave a simultaneous amplitude of approximately 0.10849. The ordinate exceeds $1/16=0.0625$ in that test. There is no interval certification of this floating-point computation. These are diagnostics for formulas, normalization and sign choices. They do not prove recurrence, density or a uniform error bound.

## Reproduction and integrity

Follow the [commands in the README](README.md) on a fresh extraction. After reproducing the audit in two independent copies, with the second starting from no project build, [comparison.py](scripts/comparison.py) can compare the first against the second and a checkout containing the earlier fixed commit. Invoke it from the first copy as follows.

```sh
python scripts/comparison.py PATH_TO_SECOND_COPY PATH_TO_BIANCHI_VI_ATTRACTOR_GIT
```

The two-build comparison is strict about byte equality. Platform, compiler, newline conventions, or a nondeterministic dependency export can change hashes. The manifest checks integrity against this local snapshot. It is not a trusted signature or a public timestamp.
