import ConstitutionEC.Temporal

namespace ConstitutionEC.ReferenceTime

/-- The review is an explicit legal-evidence premise, not a conclusion of the arithmetic.
For F02 it covers transitional rules, static/dynamic remissions, ultraactivity,
substitution and relevant decisions. For F03 it covers authorized prospective effects. -/
inductive Review where
  | unresolved
  | exceptionApplies
  | exceptionsExcluded
  deriving DecidableEq, Repr

inductive Result where
  | unknown
  | noTemporalFlag
  | exceptionProtected
  | candidate
  deriving DecidableEq, Repr

/-- Dates are ordered normalized labels. The caller must establish identity,
the legally relevant date, coverage and that the boundary has the stated meaning. -/
def check (resolved : Bool) (coverage : Temporal.Coverage) (t : Nat)
    (boundary : Option Nat) (review : Review) (before : Bool) : Result :=
  if !resolved || !(Temporal.covered coverage t) then .unknown
  else match boundary with
    | none => .unknown
    | some b =>
      if (if before then decide (t < b) else decide (b ≤ t)) then
        match review with
        | .unresolved => .unknown
        | .exceptionApplies => .exceptionProtected
        | .exceptionsExcluded => .candidate
      else .noTemporalFlag

def f02 (resolved : Bool) (coverage : Temporal.Coverage) (t : Nat)
    (cessation : Option Nat) (review : Review) : Result :=
  check resolved coverage t cessation review false

def f03 (resolved : Bool) (coverage : Temporal.Coverage) (t : Nat)
    (inception : Option Nat) (review : Review) : Result :=
  check resolved coverage t inception review true

theorem f02_candidate_iff (r : Bool) (c : Temporal.Coverage) (t : Nat)
    (b : Option Nat) (e : Review) :
    f02 r c t b e = .candidate ↔
      r = true ∧ Temporal.covered c t = true ∧
      ∃ d, b = some d ∧ d ≤ t ∧ e = .exceptionsExcluded := by
  cases r <;> cases b <;> cases e <;> simp [f02, check]
  all_goals split <;> simp_all
  all_goals split <;> simp_all

theorem f03_candidate_iff (r : Bool) (c : Temporal.Coverage) (t : Nat)
    (b : Option Nat) (e : Review) :
    f03 r c t b e = .candidate ↔
      r = true ∧ Temporal.covered c t = true ∧
      ∃ d, b = some d ∧ t < d ∧ e = .exceptionsExcluded := by
  cases r <;> cases b <;> cases e <;> simp [f03, check]
  all_goals split <;> simp_all
  all_goals split <;> simp_all

theorem uncovered_unknown (r : Bool) (c : Temporal.Coverage) (t : Nat)
    (b : Option Nat) (e : Review) (before : Bool)
    (h : Temporal.covered c t = false) : check r c t b e before = .unknown := by
  simp [check, h]

theorem unresolved_identity (c : Temporal.Coverage) (t : Nat)
    (b : Option Nat) (e : Review) (before : Bool) :
    check false c t b e before = .unknown := by
  simp [check]

theorem unresolved_exception_no_candidate (r : Bool) (c : Temporal.Coverage)
    (t : Nat) (b : Option Nat) (before : Bool) :
    check r c t b .unresolved before ≠ .candidate := by
  cases r <;> cases b <;> cases before <;> simp [check]
  all_goals split <;> simp_all
  all_goals split <;> simp_all

/-- Synthetic cases only: a boundary is not an actual legal conclusion. -/
theorem boundaries :
    f02 true ⟨1,100⟩ 30 (some 30) .exceptionsExcluded = .candidate ∧
    f02 true ⟨1,100⟩ 30 (some 30) .exceptionApplies = .exceptionProtected ∧
    f02 true ⟨1,100⟩ 30 (some 30) .unresolved = .unknown ∧
    f03 true ⟨1,100⟩ 29 (some 30) .exceptionsExcluded = .candidate ∧
    f03 true ⟨1,100⟩ 30 (some 30) .exceptionsExcluded = .noTemporalFlag ∧
    f02 true ⟨1,100⟩ 101 (some 30) .exceptionsExcluded = .unknown := by
  decide +kernel

end ConstitutionEC.ReferenceTime
