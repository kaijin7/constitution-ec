import ConstitutionEC.BoundaryGate
import ConstitutionEC.Mandate2018

namespace ConstitutionEC.ElectoralTransition

/-- Documentary trigger model for a law whose final clause expressly requires
an event after publication. The two possible events remain distinct. -/
structure Events where
  publication : Nat
  proclamation : Option Nat
  completion : Option Nat
  deriving DecidableEq, Repr

def triggered (publication : Nat) (event : Option Nat) : Option Nat :=
  match event with
  | none => none
  | some d => if publication ≤ d then some d else none

def generalStart (e : Events) : Option Nat := triggered e.publication e.proclamation

def retainedEnd (e : Events) : Option Nat := triggered e.publication e.completion

theorem trigger_iff (p d : Nat) (e : Option Nat) :
    triggered p e = some d ↔ e = some d ∧ p ≤ d := by
  cases e <;> simp [triggered, and_comm] <;> omega

theorem missing_event (p : Nat) : triggered p none = none := rfl

theorem separate_boundaries (p d : Nat) (h : p ≤ d) :
    generalStart ⟨p,some d,none⟩ = some d ∧
      retainedEnd ⟨p,some d,none⟩ = none := by
  simp [generalStart,retainedEnd,triggered,h]

/-- Date corroboration alone is not proof of exact version/applicability. -/
theorem observed_start :
    generalStart ⟨20090427,some 20090701,none⟩ = some 20090701 ∧
    retainedEnd ⟨20090427,some 20090701,none⟩ = none ∧
    BoundaryGate.audit ⟨1,20090701,20261210,.corroborated,false⟩
      1 20261210 20090702 true ⟨20090427,20091231⟩ .unresolved false = .unknown := by
  decide +kernel

/-- Purely linear coefficients in cents, with all other parameters excluded. -/
def linear (cents electors : Nat) : Nat := cents * electors

/-- Units: hundredths of one cent before any monetary rounding. -/
def scaledCouncil (mayorCents pct electors : Nat) : Nat :=
  pct * linear mayorCents electors

theorem council_linear_equal (n : Nat) :
    scaledCouncil 30 30 n = scaledCouncil 15 60 n := by
  unfold scaledCouncil linear
  omega

theorem presidential_reduction (n : Nat) :
    linear 30 n = 2 * linear 15 n := by
  unfold linear
  omega

theorem andean_increase (n : Nat) :
    linear 2 n ≤ linear 5 n := by simp [linear]; omega

/-- A shared positive floor is a synthetic sensitivity control, not an
interpretation of the overlapping statutory floor clauses. -/
def scaledWithFloor (mayorCents pct electors floorCents : Nat) : Nat :=
  pct * max (linear mayorCents electors) floorCents

theorem floor_counterexample :
    scaledWithFloor 30 30 1000 1000000 ≠
      scaledWithFloor 15 60 1000 1000000 := by decide +kernel

theorem floor_council_when_inactive (n f : Nat) (h : f ≤ linear 15 n) :
    scaledWithFloor 30 30 n f = scaledWithFloor 15 60 n f := by
  have h2 : f ≤ linear 30 n := by
    rw [presidential_reduction]; omega
  unfold scaledWithFloor
  rw [Nat.max_eq_left h2, Nat.max_eq_left h]
  exact council_linear_equal n

end ConstitutionEC.ElectoralTransition
