# Authorship, contributions and source notices

**L1nD1N** set the research question and its priority, commissioned the work and controls its dissemination. **OpenAI Codex (AI co-author)** is credited alongside L1nD1N in the manuscript.

| Contributor | Role in this investigation |
|---|---|
| [OpenAI Codex](https://github.com/codex) (AI co-author) | Developed the signed-coordinate and weighted support estimates, selected regular finite windows, derived the reflection comparison and rational finite-level formula, constructed the aiming and synchronization argument, implemented the Lean and numerical work, developed the fixed-time comparison and finite-path formal proof, integrated the reviews and wrote the paper. For the measure result, developed the dyadic volume argument, proved the continuous-time separation and almost-everywhere inclusion in Lean, and integrated both formulations into the statement and dependency audits. |
| Claude Opus 5.6, Anthropic | Critically examined the drafts, identified the need for same-visit decay of both remaining amplitudes, and supplied a geometric check of the signed curvature map using a secant of a circle. Contributed the terminal comparison-sequence proof in QuantArc and reviewed the correspondence between the main statement and the manuscript. |
| Gemini Neon, Google | Explored an alternative mechanism and identified obstacles to unrestricted expansion. Reviewed volume, reflection counting, branch continuity, coframe transport, uniformity of the section maps and several formal-to-analytic quantifiers. Contributed Lean drafts for support growth, coframe identities, section and step estimates and angular orientation. Reviewed the deterministic construction of the sampling condition. |

The measure proof reuses the earlier support and volume estimates. The Claude and Gemini credits above refer to their work on those foundations and on the topological argument.

The AI bylines and disclosures describe assistance with the research and text. They do not imply a provider endorsement, independent human authorship responsibilities for a model, or a peer-review decision.

## Source notices

The twenty-four Lean source files under `Proof/BianchiZero`, `Proof/BianchiPast`, `Proof/BianchiAttractor` and `Proof/BianchiAttractor.lean` are unchanged from [L1nD1N and OpenAI Codex, *Generic past attraction to the type I and II boundary in vacuum Bianchi VI₋₁/₉*, revision 6087fc6](https://github.com/L1nD1N/bianchi-vi-attractor/tree/6087fc62bea159f9edbf8964e80244e7ca8a9672). See the [upstream MIT license](UPSTREAM-ATTRACTOR-LICENSE), [earlier notice](UPSTREAM-MIT.txt), [upstream contributor record](https://github.com/L1nD1N/bianchi-vi-attractor/blob/6087fc62bea159f9edbf8964e80244e7ca8a9672/CONTRIBUTORS.md) and [byte comparison](evidence/reproduction.json). The replay driver and some build, dependency and verification scripts adapt those tools.

Lean, Lake, Mathlib and the other packages in the [manifest](Proof/lake-manifest.json) retain their upstream terms. Tectonic, its font resources and the optional scientific Python libraries are external dependencies. The archive excludes third-party research papers, tool binaries, dependency source trees and compiled dependency caches. Rights in cited works remain with their respective holders.

Original code is licensed under MIT. The original paper, figure and explanatory text are licensed under CC BY 4.0. Third-party rights and notices remain in effect. AI credits identify contributions and do not assign ownership to a model or its provider.
