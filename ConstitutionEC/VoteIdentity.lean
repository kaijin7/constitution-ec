import ConstitutionEC.Mandate2018

namespace ConstitutionEC.VoteIdentity

open ReformProcedure

/-- A nonempty list of distinct positive identifiers. Identifiers are
local to one reviewed proposal, not inferred from article numbers alone. -/
def validIds (xs : List Nat) : Bool :=
  !xs.isEmpty && xs.all (fun n => decide (0 < n ∧ xs.count n = 1))

def validTrace (expected : List Nat) (groups : List (List Nat)) : Bool :=
  validIds expected && groups.all validIds &&
    groups.flatten.all (fun n => decide (n ∈ expected ∧ groups.flatten.count n = 1))

def fullCoverage (expected : List Nat) (groups : List (List Nat)) : Bool :=
  expected.all (fun n => decide (n ∈ groups.flatten))

/-- Only reviewed final votes, excluding procedural motions and retries.
Invalid identifiers or duplicated final decisions are evidence issues,
not proof of a block vote. -/
def audit (applicable reliable complete : Bool) (expected : List Nat)
    (groups : List (List Nat)) : Gate :=
  if !applicable || !reliable || !validTrace expected groups then .unknown
  else Mandate2018.grouping true true (complete && fullCoverage expected groups)
      (groups.map List.length)

theorem invalid_trace_unknown (a r c : Bool) (xs : List Nat) (gs : List (List Nat))
    (h : validTrace xs gs = false) : audit a r c xs gs = .unknown := by
  cases a <;> cases r <;> simp [audit,h]

theorem missing_coverage_no_pass (a r c : Bool) (xs : List Nat) (gs : List (List Nat))
    (h : fullCoverage xs gs = false) : audit a r c xs gs ≠ .passed := by
  cases a <;> cases r <;> simp [audit,h]
  split <;> simp_all [Mandate2018.incomplete_no_pass]

theorem controls :
    audit true true true [1,2] [[1],[2]] = .passed ∧
    audit true true true [1,2] [[1],[1]] = .unknown ∧
    audit true true true [1,2] [[1]] = .unknown ∧
    audit true true true [1,2] [[1],[3]] = .unknown ∧
    audit true true false [1,2,3] [[1,2]] = .failed ∧
    audit true true true [1,2] [[1,1]] = .unknown ∧
    audit true true true [1,2] [[1],[]] = .unknown ∧
    audit false true true [1,2] [[1,2]] = .unknown := by decide +kernel

end ConstitutionEC.VoteIdentity
