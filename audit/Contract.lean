import Bianchi32
noncomputable section

/-! Independent statement checks. These examples use definitional equality
without simplifying tactics or any new assumptions. The audit is never
imported by the proof library. -/
open Bianchi32 BianchiZero BianchiPast BianchiAttractor Filter Set
open scoped Topology

abbrev Initial := {y : Fin 4 → ℝ // 0 < y 3}

def visit (N : ℕ) := {y : Initial | ∃ t : ℝ, (N:ℝ) < t ∧
  1/16 < |orbit y.val t 2 * orbit y.val t 4| ∧
  (orbit y.val t 3)^2 + (orbit y.val t 5)^2 < Real.exp (-(N:ℝ))}

example : ∀ N : ℕ, IsOpen (visit N) ∧ Dense (visit N) := Bianchi32.main.1
example : IsGδ (⋂ N, visit N) := Bianchi32.main.2.1
example : Dense (⋂ N, visit N) := Bianchi32.main.2.2.1

example : ∀ y ∈ ⋂ N, visit N, ∃ q : Fin 6 → ℝ, MapClusterPt q atTop (orbit y.val) ∧
    ((q ∈ space ∧ q 5 = 0 ∧ q 3 = 0 ∧ q 4 ≠ 0) ∧ 0 < q 2) ∧
      1/16 ≤ |q 2 * q 4| := Bianchi32.main.2.2.2.1

example : ∀ S : Set Initial,
    (∀ y ∈ S, {q | MapClusterPt q atTop (orbit y.val)} ⊆
      kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN) → IsMeagre S :=
  Bianchi32.main.2.2.2.2.2.1

example : ¬∃ S : Set Initial, S ∈ residual Initial ∧
    ∀ y ∈ S, {q | MapClusterPt q atTop (orbit y.val)} ⊆
      kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN := Bianchi32.baire_refutation

example : {y : Initial | (∃! g : ℝ → State, g 0 = stateOf y.val ∧ LUOrbit g) ∧
    ∀ g : ℝ → State, g 0 = stateOf y.val → LUOrbit g →
      ∃ q : State, MapClusterPt q atTop g ∧
        ((q ∈ space ∧ q 5 = 0 ∧ q 3 = 0 ∧ q 4 ≠ 0) ∧ 0 < q 2) ∧
          1/16 ≤ |q 2 * q 4|} ∈ residual Initial := Bianchi32.mixed_for_equations

#check Bianchi32.Transport.sampling
#check Bianchi32.Transport.continuation
#check Bianchi32.main
#check Bianchi32.baire_refutation
#check Bianchi32.mixed_for_equations

abbrev Physical := {q : Fin 6 → ℝ // allowed q ∧ 0 < q 5 ∧ 0 ≤ q 2}

example : ¬∃ G : Set Physical, G ∈ residual Physical ∧
    closure {p | ∃ d ∈ G, ∃ g : ℝ → Fin 6 → ℝ,
      g 0 = d.val ∧ LUOrbit g ∧ MapClusterPt p atTop g} ⊆
        kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN := Bianchi32.source_refutation

#check Bianchi32.source_witness
#check Bianchi32.source_refutation

def lateVisit (N : ℕ) := {y : Initial | ∃ t : ℝ, (N:ℝ) < t ∧
  1/16 < |orbit y.val t 2 * orbit y.val t 4|}

example : IsGδ (⋂ N, lateVisit N) := Bianchi32.main.2.2.2.2.1.1
example : Dense (⋂ N, lateVisit N) := Bianchi32.main.2.2.2.2.1.2

example : Initial ≃ₜ {q : Fin 6 → ℝ // allowed q ∧ 0 < q 5 ∧ 0 < q 2} :=
  Bianchi32.positiveChart
example (d : Initial) : (Bianchi32.positiveChart d).val = stateOf d.val := rfl
example (y : Fin 4 → ℝ) (g : ℝ → Fin 6 → ℝ) :
    (g 0 = stateOf y ∧ LUOrbit g) ↔ g = orbit y := Bianchi32.solution_iff y g
example : kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN =
    {q : State | q ∈ space ∧ 0 ≤ q 2 ∧ q 5 = 0 ∧ q 2*q 3 = 0 ∧
      q 2*q 4 = 0 ∧ q 3*q 4 = 0} := Bianchi32.singles_exact
example : IsClosed (kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN) :=
  Bianchi32.singles_closed

#check Bianchi32.positiveChart
#check Bianchi32.solution_iff
#check Bianchi32.singles_exact
#check Bianchi32.singles_closed

/- Measure statements use Lebesgue volume in the four ratio coordinates.
   The right-hand sides expand the sign convention and all four limits. -/
open MeasureTheory

def fourLimits (g : ℝ → Fin 6 → ℝ) : Prop :=
  Tendsto (fun t => g t 5) atTop (𝓝 0) ∧
  Tendsto (fun t => g t 2 * g t 3) atTop (𝓝 0) ∧
  Tendsto (fun t => g t 2 * g t 4) atTop (𝓝 0) ∧
  Tendsto (fun t => g t 3 * g t 4) atTop (𝓝 0)

example : ∀ᵐ y : Fin 4 → ℝ ∂volume, 0 ≤ y 3 →
    (∃! g : ℝ → State, g 0 = stateOf y ∧ LUOrbit g) ∧
    ∀ g : ℝ → State, g 0 = stateOf y → LUOrbit g →
      fourLimits g ∧ {q | MapClusterPt q atTop g} ⊆
        kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN := Bianchi32.measure_equations

example : ∃ G : Set (Fin 4 → ℝ), MeasurableSet G ∧ G ⊆ {y | 0 < y 3} ∧
    volume ({y | 0 ≤ y 3} \ G) = 0 ∧ (∀ y ∈ G, fourLimits (orbit y)) ∧
    closure (⋃ y ∈ G, {q | MapClusterPt q atTop (orbit y)}) ⊆
      kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN := Bianchi32.measure_inclusion

example : ∃ G : Set Physical,
    volume {y : Fin 4 → ℝ | 0 ≤ y 3 ∧ stateOf y ∉ Subtype.val '' G} = 0 ∧
    closure {p | ∃ d ∈ G, ∃ g : ℝ → Fin 6 → ℝ,
      g 0 = d.val ∧ LUOrbit g ∧ MapClusterPt p atTop g} ⊆
        kasnerCircle ∪ frameR1 ∪ frameR3 ∪ curvatureN := Bianchi32.source_measure

example : volume (Subtype.val '' (⋂ N, visit N)) = 0 :=
  Bianchi32.late_intersection_null

example {ε : ℝ} (h : 0 < ε) : volume (Subtype.val '' (⋂ N : ℕ,
    {y : Initial | ∃ t : ℝ, (N:ℝ) < t ∧ ε < |orbit y.val t 2 * orbit y.val t 4|})) = 0 :=
  Bianchi32.repeats_null h

#check Bianchi32.measure_equations
#check Bianchi32.measure_inclusion
#check Bianchi32.source_measure
#check Bianchi32.category_measure_split
#check Bianchi32.mixed_null
#check Bianchi32.late_intersection_null
#check Bianchi32.repeats_null
