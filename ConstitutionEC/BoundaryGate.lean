import ConstitutionEC.ReferenceTime

namespace ConstitutionEC.BoundaryGate

inductive Grade where
  | declared | corroborated | reviewed
  deriving DecidableEq, Repr

structure Boundary where
  version : Nat
  day : Nat
  known : Nat
  grade : Grade
  isStart : Bool
  deriving DecidableEq, Repr

/-- The caller must distinguish the exact wording/version from a generic
article reference. A documentary date never becomes a legal premise alone. -/
def admitted (b : Boundary) (version asOf : Nat) (exact : Bool) : Bool :=
  exact && decide (b.version = version ∧ b.known ≤ asOf ∧ b.grade = .reviewed)

def audit (b : Boundary) (version asOf date : Nat) (exact : Bool)
    (coverage : Temporal.Coverage) (review : ReferenceTime.Review) (before : Bool) :
    ReferenceTime.Result :=
  if b.isStart != before then .unknown
  else ReferenceTime.check (admitted b version asOf exact) coverage date (some b.day) review before

theorem admitted_iff (b : Boundary) (v k : Nat) (e : Bool) :
    admitted b v k e = true ↔ e = true ∧ b.version = v ∧
      b.known ≤ k ∧ b.grade = .reviewed := by simp [admitted]

theorem generic_unknown (b : Boundary) (v k d : Nat) (c : Temporal.Coverage)
    (r : ReferenceTime.Review) (before : Bool) :
    audit b v k d false c r before = .unknown := by
  cases b.isStart <;> cases before <;> simp [audit,admitted,ReferenceTime.check]

theorem documentary_unknown (b : Boundary) (v k d : Nat) (e : Bool)
    (c : Temporal.Coverage) (r : ReferenceTime.Review) (before : Bool)
    (h : b.grade ≠ .reviewed) :
    audit b v k d e c r before = .unknown := by
  cases b.isStart <;> cases before <;> simp [audit,admitted,h,ReferenceTime.check]

theorem candidate_requires_review (b : Boundary) (v k d : Nat) (e : Bool)
    (c : Temporal.Coverage) (r : ReferenceTime.Review) (before : Bool)
    (h : audit b v k d e c r before = .candidate) :
    e = true ∧ b.version = v ∧ b.known ≤ k ∧ b.grade = .reviewed := by
  by_cases hk : b.isStart = before
  · cases ha : admitted b v k e
    · simp [audit,hk,ha,ReferenceTime.check] at h
    · exact (admitted_iff b v k e).mp ha
  · simp [audit,hk] at h

theorem before_candidate (b : Boundary) (v k d : Nat) (e : Bool)
    (c : Temporal.Coverage) (r : ReferenceTime.Review) (h : b.isStart = true) :
    audit b v k d e c r true = .candidate ↔
    admitted b v k e = true ∧ Temporal.covered c d = true ∧
      d < b.day ∧ r = .exceptionsExcluded := by
  simpa [audit,h,ReferenceTime.f03] using
    (ReferenceTime.f03_candidate_iff (admitted b v k e) c d (some b.day) r)

theorem after_candidate (b : Boundary) (v k d : Nat) (e : Bool)
    (c : Temporal.Coverage) (r : ReferenceTime.Review) (h : b.isStart = false) :
    audit b v k d e c r false = .candidate ↔
    admitted b v k e = true ∧ Temporal.covered c d = true ∧
      b.day ≤ d ∧ r = .exceptionsExcluded := by
  simpa [audit,h,ReferenceTime.f02] using
    (ReferenceTime.f02_candidate_iff (admitted b v k e) c d (some b.day) r)

theorem wrong_direction (b : Boundary) (v k d : Nat) (e : Bool)
    (c : Temporal.Coverage) (r : ReferenceTime.Review) (before : Bool)
    (h : b.isStart ≠ before) :
    audit b v k d e c r before = .unknown := by simp [audit,h]

end ConstitutionEC.BoundaryGate
