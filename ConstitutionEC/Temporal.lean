import ConstitutionEC.Art138Application

namespace ConstitutionEC.Temporal

/-- A documented coverage interval, inclusive; absence of coverage is not repeal. -/
structure Coverage where
  first : Nat
  last : Nat

def covered (c : Coverage) (d : Nat) : Bool :=
  decide (c.first ≤ d ∧ d ≤ c.last)

def lookup (c : Coverage) (d : Nat) (rule : α) : Option α :=
  if covered c d then some rule else none

theorem lookup_iff (c : Coverage) (d : Nat) (r : α) :
    lookup c d r = some r ↔ c.first ≤ d ∧ d ≤ c.last := by
  unfold lookup covered
  split <;> simp_all

theorem outside_unknown (c : Coverage) (d : Nat) (r : α)
    (h : d < c.first ∨ c.last < d) : lookup c d r = none := by
  unfold lookup covered
  split
  · rename_i hc
    simp only [decide_eq_true_eq] at hc
    omega
  · rfl

/-- Publication and commencement are deliberately distinct. -/
structure Event where
  published : Nat
  starts : Option Nat

def commenced (e : Event) (d : Nat) : Option Bool :=
  e.starts.map (fun s => decide (s ≤ d))

theorem unknown_start (p d : Nat) :
    commenced ⟨p, none⟩ d = none := rfl

theorem delayed (p s d : Nat) (_hp : p ≤ d) (hs : d < s) :
    commenced ⟨p, some s⟩ d = some false := by
  simp [commenced, Nat.not_le_of_lt hs]

theorem commencement_boundary (p s : Nat) :
    commenced ⟨p, some s⟩ s = some true := by
  simp [commenced]

/-- Compare only simultaneously established thresholds. No legal priority is inferred. -/
inductive Comparison where
  | unknown
  | agrees
  | divergence
  deriving DecidableEq, Repr

def compareThresholds (a b : Option Nat) : Comparison :=
  match a, b with
  | some x, some y => if x = y then .agrees else .divergence
  | _, _ => .unknown

theorem divergence_iff (a b : Option Nat) :
    compareThresholds a b = .divergence ↔
      ∃ x y, a = some x ∧ b = some y ∧ x ≠ y := by
  cases a <;> cases b <;> simp [compareThresholds]

theorem missing_not_divergence (b : Option Nat) :
    compareThresholds none b = .unknown := by
  cases b <;> rfl

/-- Conditional mismatch of vote predicates, not a ruling of invalidity. -/
def gap (n v : Nat) : Prop :=
  Art138Application.roundedHalfPlusOne n ≤ v ∧
    v < Votes.minimum .twoThirds n

theorem gap_nonempty (n : Nat) (h : 10 ≤ n) :
    ∃ v, v ≤ n ∧ gap n v := by
  refine ⟨Art138Application.roundedHalfPlusOne n, ?_, ?_⟩
  · unfold Art138Application.roundedHalfPlusOne
    omega
  · simp only [gap, Art138Application.roundedHalfPlusOne, Votes.minimum]
    constructor <;> omega

theorem gap_137 (v : Nat) : gap 137 v ↔ 70 ≤ v ∧ v ≤ 91 := by
  simp only [gap, Art138Application.roundedHalfPlusOne, Votes.minimum]
  omega

theorem gap_151 (v : Nat) : gap 151 v ↔ 77 ≤ v ∧ v ≤ 100 := by
  simp only [gap, Art138Application.roundedHalfPlusOne, Votes.minimum]
  omega

theorem gap_coverage_guard :
    compareThresholds (some 70) none = .unknown ∧
    compareThresholds (some 70) (some 92) = .divergence := by
  decide +kernel

end ConstitutionEC.Temporal
