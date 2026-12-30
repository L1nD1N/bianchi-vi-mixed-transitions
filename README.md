# Mixed transitions in exceptional vacuum Bianchi VI₋₁/₉ cosmology

**Research manuscript and Lean 4 proof** · 30 December 2026  
L1nD1N and OpenAI Codex (AI co-author) · [Contributions and provenance](CONTRIBUTORS.md)

[Read the paper](paper/paper.pdf) · [LaTeX source](paper/paper.tex) · [Verification](VERIFICATION.md)

## Main result

We study the **Baire** reading of [Lappicy and Uggla, Conjecture 3.2, version 3](https://arxiv.org/pdf/2410.10375v3#page=24). Let $M$ be the open four-dimensional data manifold of normalized expanding vacuum solutions with $A>0$, $R_1>0$. Equip $M$ with its usual topology. Time increases toward the past singularity. For each integer $N\ge0$, let

```math
\mathcal{U}_N = \left\lbrace d \in M \mid \exists \tau > N,\quad
|R_1 N_-|(\Phi_\tau d)>1/16,\quad
(A^2+R_3^2)(\Phi_\tau d)<e^{-N} \right\rbrace.
```

**Theorem 1 is proved in Lean.** Every $\mathcal U_N$ is open and dense. On their dense $G_\delta$ intersection the same datum visits all the prescribed neighborhoods. Each such datum has a past limit point with $A=R_3=0$ and $|R_1N_-|\ge1/16$. This is a mixed curvature and frame transition. Any set on which all the past limit sets satisfy the single-transition inclusion is meagre.

[Main.lean](Proof/Bianchi32/Main.lean) combines the original reduction with [sampling](Proof/Bianchi32/Sampling.lean) and [continuation](Proof/Bianchi32/Continuation.lean). Both are theorems with their exact original types. The proof has no outstanding analytic premise. [Statement.lean](Proof/Bianchi32/Statement.lean) also rules out inclusion of the **closed union** of past limit sets over any residual family in the physical state space with $A>0$, $R_1\ge0$. This formulation quantifies over solutions of the original equations.

The result concerns Baire genericity in this normalized vacuum model. It does not characterize the full attractor or settle strong cosmic censorship. The manuscript has not undergone independent peer review.

## Where to start checking

| Question | File |
|---|---|
| What types were proved, and where does the proof use the original equations? | [Statement checks](audit/Contract.lean), [elaborated conclusions](evidence/contract.log) and [formulation](Proof/BianchiAttractor/Formulation.lean) |
| How are the two analytic inputs proved? | [formal proof guide](paper/formal.tex) and [original reduction](Proof/Bianchi32/Selection.lean) |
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
