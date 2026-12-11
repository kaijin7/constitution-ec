import ConstitutionEC.ApportionmentConservation

namespace ConstitutionEC.PopulationBoundaries

/-- Counts the literal predicates of art. 156 of the 2009 electoral code.
No priority convention is presumed. -/
def municipalCount (p : Nat) : Nat :=
  (if 400001 < p then 1 else 0) +
  (if 300001 < p then 1 else 0) +
  (if 200001 < p then 1 else 0) +
  (if 100001 < p then 1 else 0) +
  (if 50001 < p then 1 else 0) +
  (if p < 50000 then 1 else 0)

theorem municipal_gap (p : Nat) :
    municipalCount p = 0 ↔ p = 50000 ∨ p = 50001 := by
  unfold municipalCount
  split <;> split <;> split <;> split <;> split <;> split <;> omega

theorem municipal_overlap (p : Nat) :
    1 < municipalCount p ↔ 100001 < p := by
  unfold municipalCount
  split <;> split <;> split <;> split <;> split <;> split <;> omega

def regionalCount (p : Nat) : Nat :=
  (if p < 1000000 then 1 else 0) +
  (if 1000000 < p then 1 else 0) +
  (if 2000000 < p then 1 else 0) +
  (if 3000000 < p then 1 else 0)

theorem regional_gap (p : Nat) :
    regionalCount p = 0 ↔ p = 1000000 := by
  unfold regionalCount
  split <;> split <;> split <;> split <;> omega

theorem regional_overlap (p : Nat) :
    1 < regionalCount p ↔ 2000000 < p := by
  unfold regionalCount
  split <;> split <;> split <;> split <;> omega

/-- Express subdivision rules only. None is not a prohibition on subdivision. -/
def explicitSplit (n : Nat) : Option Nat :=
  if 8 ≤ n ∧ n ≤ 12 then some 2
  else if 13 < n ∧ n ≤ 18 then some 3
  else if 18 < n then some 4
  else none

theorem split_unlisted (n : Nat) :
    explicitSplit n = none ↔ n < 8 ∨ n = 13 := by
  unfold explicitSplit
  split
  · simp_all <;> omega
  · split
    · simp_all <;> omega
    · split <;> simp_all <;> omega

/-- Art. 158 is a negative control: its default and exception partition the domain. -/
def parish (p : Nat) : Nat := if 50000 < p then 7 else 5

theorem parish_boundary : parish 50000 = 5 ∧ parish 50001 = 7 := by decide

theorem borbon_control :
    municipalCount 34160 = 1 ∧
    (∀ b c : Bool, Apportionment2009.independent 5 9079 25081 b c = (1,4)) := by
  decide +kernel

end ConstitutionEC.PopulationBoundaries
