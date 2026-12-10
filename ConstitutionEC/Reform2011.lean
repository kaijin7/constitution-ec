import ConstitutionEC.Referendum
import ConstitutionEC.Votes
import ConstitutionEC.Preventive

namespace ConstitutionEC.Reform2011

/-- Published totals for the five referendum questions, not consultation questions. -/
structure Ballots where
  yes : Nat
  no : Nat
  blank : Nat
  invalid : Nat
  deriving DecidableEq, Repr

def ballots : List Ballots :=
  [⟨4357105,3356545,462867,457859⟩,
   ⟨4167893,3525832,449296,491355⟩,
   ⟨4074307,3616589,451226,492254⟩,
   ⟨3984723,3674727,478597,496329⟩,
   ⟨4029458,3622646,505490,476782⟩]

theorem all_accepted :
    ballots.map (fun b => Referendum.outcome b.yes b.no) =
      [.accepted,.accepted,.accepted,.accepted,.accepted] := by decide +kernel

theorem ballot_totals :
    ballots.all (fun b => decide (b.yes+b.no+b.blank+b.invalid = 8634376)) = true := by
  decide +kernel

/-- RO449 arts.179/181 and RO490 annex 5. Model only the stated
numeric rules; a later simple-majority denominator requires legal review. -/
inductive Era where
  | original | amended
  deriving DecidableEq

def members : Era → Nat
  | .original => 9
  | .amended => 5

def threshold (e : Era) (disciplinary : Bool) (denominator : Option Nat) : Option Nat :=
  match e with
  | .original => some (if disciplinary then 7 else 5)
  | .amended =>
    match denominator with
    | some n => if 0 < n ∧ n ≤ members .amended then some (Votes.minimum .strictMajority n) else none
    | none => none

theorem missing_denominator (d : Bool) :
    threshold .amended d none = none := rfl

theorem original_rule :
    threshold .original false none = some 5 ∧
    threshold .original true none = some 7 ∧
    members .original = 9 ∧ members .amended = 5 := by decide +kernel

theorem amended_scenarios :
    threshold .amended false (some 5) = some 3 ∧
    threshold .amended true (some 5) = some 3 ∧
    threshold .amended false (some 3) = some 2 ∧
    threshold .amended false (some 0) = none ∧
    threshold .amended false (some 9) = none := by decide +kernel

/-- Mixing the old disciplinary threshold with the new membership creates
a synthetic impossibility. It is not a contradiction in either instrument. -/
theorem mixed_version_artifact :
    (¬ ∃ v : Nat, v ≤ members .amended ∧ 7 ≤ v) ∧
      (∃ v : Nat, v ≤ members .original ∧ 7 ≤ v) ∧
      (∃ v : Nat, v ≤ members .amended ∧ 3 ≤ v) := by
  constructor
  · simp [members]; omega
  · exact ⟨⟨7, by decide, by decide⟩, ⟨3, by decide, by decide⟩⟩

/-- Common cap 5, conditional numeric comparison, not an actual vote. -/
theorem differential_common_capacity :
    Preventive.difference 7 3 5 = .newlyAccepted ∧
    Preventive.difference 5 3 5 = .newlyAccepted ∧
    (∀ v : Nat, v ≤ 5 ∧ 3 ≤ v ∧ v < 7 ↔ 3 ≤ v ∧ v ≤ 5) := by
  refine ⟨by decide +kernel, by decide +kernel, ?_⟩
  intro v; omega

end ConstitutionEC.Reform2011
