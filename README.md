# Mixed transitions in exceptional vacuum Bianchi VI₋₁/₉ cosmology

**L1nD1N and [OpenAI Codex](https://github.com/codex) (AI co-author)** · 31 December 2026

[Paper](paper/paper.pdf) · [LaTeX](paper/paper.tex) · [Lean statement](Proof/Bianchi32/Measure.lean) · [Verification](VERIFICATION.md) · [Contributors](CONTRIBUTORS.md)

## Category and volume give different answers

For the same normalized vacuum flow, the single-transition inclusion in [Lappicy and Uggla, Conjecture 3.2, version 3](https://arxiv.org/pdf/2410.10375v3#page=24) **holds on a set of full volume and fails on every residual set**. Both conclusions are proved in Lean 4.

For an initial datum $d$, let $\Omega(d)$ denote its past limit set. Let $\mathcal S$ be the union of the Kasner circle and the three single transitions. We ask whether there exists a generic family $G$ for which

```math
\overline{\bigcup_{d\in G}\Omega(d)} \subseteq \mathcal S.
```

| Meaning of generic | Answer | Where to check |
|---|---|---|
| Residual in the topology of the constrained states | **No.** Every residual family contains a datum with a mixed past limit outside the target. | [Theorem 1](paper/paper.tex) · [Source obstruction](Proof/Bianchi32/Statement.lean) |
| Full four-dimensional volume in the ratio chart | **Yes.** One measurable family of full volume works for all four limits and for the closed union. | [Corollary 5](paper/measure.tex) · [Measure proof](Proof/Bianchi32/Measure.lean) |

The two quantifiers appear together in `Bianchi32.category_measure_split`. We take $A>0$ and $R_1\ge0$ with time increasing toward the past singularity. Volume is Lebesgue measure in the coordinates $(\Sigma_3/A,R_3/A,N_-/A,R_1/A)$. The face $R_1=0$ has zero four-volume. No conclusion about its intrinsic three-dimensional measure is intended.

### A dense set of volume zero

On the open sector $M$ with $R_1>0$, write $\Phi_\tau$ for the flow. For each integer $N\ge0$ define

```math
\mathcal{U}_N = \lbrace d \in M \mid \exists \tau > N,\quad |R_1 N_-|(\Phi_\tau d) > 1/16,\quad e^{-N} > (A^2+R_3^2)(\Phi_\tau d) \rbrace.
```

Each set is open and dense. Their intersection is a dense $G_\delta$ of **volume zero**. Every datum in this intersection has a past limit point with $A=R_3=0$ and $|R_1N_-|\ge1/16$. For almost every initial datum the unique solution satisfies

```math
A \to 0,\qquad R_1 R_3 \to 0,\qquad R_1 N_- \to 0,\qquad R_3 N_- \to 0.
```

The measure proof bounds returns to pairs of logarithmic walls. Disjoint flow images give a summable estimate over dyadic ranges of the support function. A uniform speed bound transfers the conclusion from sampled times to continuous time. The almost-everywhere boundary theorem from [the earlier work on Conjecture 3.1](https://github.com/L1nD1N/bianchi-vi-attractor/tree/6087fc62bea159f9edbf8964e80244e7ca8a9672) excludes the remaining boundary configurations.

These results concern inclusion in the stated normalized vacuum model. They do not establish equality of attractors or settle strong cosmic censorship. The manuscript has not undergone independent peer review.

## Where to start checking

| Question | File |
|---|---|
| What types were proved, and where does the proof use the original equations? | [Statement checks](audit/Contract.lean), [elaborated conclusions](evidence/contract.log) and [formulation](Proof/BianchiAttractor/Formulation.lean) |
| Where is the almost-everywhere argument? | [Volume bound](Proof/Bianchi32/MeasureBands.lean), [dyadic estimates](Proof/Bianchi32/MeasureEvents.lean), [continuous time](Proof/Bianchi32/MeasureSeparation.lean) and [limit points](Proof/Bianchi32/MeasureLimits.lean) |
| How are the two analytic inputs for the topology proved? | [formal proof guide](paper/formal.tex) and [original reduction](Proof/Bianchi32/Selection.lean) |
| How does the proof handle a change of sign in the curvature passage? | [Section 4](paper/passage.tex), [OrbitWall.lean](Proof/Bianchi32/OrbitWall.lean) and [ReflectionError.lean](Proof/Bianchi32/ReflectionError.lean) |
| Where does the actual coupled flow reach both levels? | [Section 6](paper/aim.tex), [Bridge.lean](Proof/Bianchi32/Bridge.lean) and [Boundary.lean](Proof/Bianchi32/Boundary.lean) |
| What did the checkers accept? | [Verification and limits](VERIFICATION.md), [root table](evidence/roots.tsv) and [dependency paths](evidence/proof-paths.tsv) |

## Reproduce the checks

Use a fresh extraction. Run commands at its root unless a directory change is shown. Verification rewrites the logs in `evidence`, so keep the original archive as an immutable record.

1. Check the packaged files with Python 3.10 or later. This check uses only the standard library.

```sh
python scripts/check_bundle.py
```

2. Use Git and Elan with the [pinned Lean 4.36.0 toolchain](Proof/lean-toolchain), including `leanexport` and `nanoda_bin` for the external pass. Obtain the public dependencies pinned in the [Lake manifest](Proof/lake-manifest.json). The first run may require substantial disk space and network access. No proof cache is included. Do not run `lake update` as part of this reproduction.

```sh
cd Proof
lake exe cache get
cd ..
python scripts/roots.py
python scripts/build.py
python scripts/verify.py --external
python scripts/check_control.py
python scripts/graph.py
python scripts/proof_paths.py
```

The build script verifies the Git revisions and tracked worktrees of every package. The default is four Lean worker threads unless `LEAN_NUM_THREADS` is set. The verification script runs the audit with one thread. If the external binaries are absent, `python scripts/verify.py` alone checks the statement, prints axiom dependencies and runs kernel replay. The full audit requires the external pass. Both graph scripts are intended for the complete run.

3. The algebra and numerical checks are optional. The tested versions are in [requirements.txt](requirements.txt). They are independent of Lean verification. A fresh Python environment is recommended.

```sh
python -m pip install -r requirements.txt
python scripts/identities.py
python scripts/check_blocks.py
python scripts/check_variations.py
```

4. The figure is supplied as a vector PDF. Regenerate it with `python scripts/figure.py` if desired. Build the manuscript using Tectonic, with its normal package bundle available. The tested executable was 0.17.0.

```sh
cd paper
tectonic --keep-logs paper.tex
```

## Licensing and citation

Original code is available under the [MIT License](LICENSE). The manuscript, figure and original explanatory text are licensed under [CC BY 4.0](LICENSE-TEXT.md). See [contributions and upstream notices](CONTRIBUTORS.md) and [citation metadata](CITATION.cff).
