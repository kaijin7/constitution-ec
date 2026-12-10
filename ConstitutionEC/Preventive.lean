import ConstitutionEC.Art138Application

namespace ConstitutionEC.Preventive

/-- Only the numeric approval predicate changes. Denominator, available
votes, procedure, legal scope and exemptions must be established externally. -/
inductive Change where
  | unknown
  | unchanged
  | newlyAccepted
  | newlyRejected
  deriving DecidableEq, Repr

def effective (threshold available : Nat) : Nat :=
  min threshold (available + 1)

def difference (old new available : Nat) : Change :=
  if effective new available < effective old available then .newlyAccepted
  else if effective old available < effective new available then .newlyRejected
  else .unchanged

theorem gain_iff (old new cap : Nat) :
    difference old new cap = .newlyAccepted ↔
      ∃ v, v ≤ cap ∧ new ≤ v ∧ v < old := by
  unfold difference effective
  constructor
  · intro h
    split at h
    · rename_i hh
      exact ⟨new, by omega, by omega, by omega⟩
    · split at h <;> contradiction
  · rintro ⟨v, hv, hn, ho⟩
    have h : min new (cap + 1) < min old (cap + 1) := by omega
    simp [h]

theorem loss_iff (old new cap : Nat) :
    difference old new cap = .newlyRejected ↔
      ∃ v, v ≤ cap ∧ old ≤ v ∧ v < new := by
  unfold difference effective
  constructor
  · intro h
    split at h
    · contradiction
    · split at h
      · rename_i hh
        exact ⟨old, by omega, by omega, by omega⟩
      · contradiction
  · rintro ⟨v, hv, ho, hn⟩
    have h : min old (cap + 1) < min new (cap + 1) := by omega
    have h' : ¬ min new (cap + 1) < min old (cap + 1) := by omega
    simp [h, h']

theorem unchanged_iff (old new cap : Nat) :
    difference old new cap = .unchanged ↔
      ∀ v, v ≤ cap → (old ≤ v ↔ new ≤ v) := by
  unfold difference effective
  constructor
  · intro h
    split at h
    · contradiction
    · split at h
      · contradiction
      · rename_i h₁ h₂
        intro v hv
        omega
  · intro h
    split
    · rename_i h₁
      have hn : new ≤ cap := by omega
      have ho : new < old := by omega
      have hc := (h new hn).mpr (Nat.le_refl _)
      omega
    · split
      · rename_i h₁
        have ho : old ≤ cap := by omega
        have hn : old < new := by omega
        have hc := (h old ho).mp (Nat.le_refl _)
        omega
      · rfl

def audit (comparable : Bool) (old new available : Option Nat) : Change :=
  match comparable, old, new, available with
  | true, some o, some n, some a => difference o n a
  | _, _, _, _ => .unknown

theorem missing_unknown (c : Bool) (o a : Option Nat) :
    audit c o none a = .unknown := by
  cases c <;> cases o <;> cases a <;> rfl

theorem incomparable_unknown (o n a : Option Nat) :
    audit false o n a = .unknown := by
  cases o <;> cases n <;> cases a <;> rfl

/-- The art. 138 old and new thresholds are documentary observations.
Applying them to a common availability cap is a conditional comparison. -/
theorem observed_threshold_scenario :
    difference 92 70 137 = .newlyAccepted ∧
    difference 92 70 69 = .unchanged ∧
    difference 70 92 137 = .newlyRejected := by
  decide +kernel

theorem bounded_gain_137 (v : Nat) :
    v ≤ 137 ∧ 70 ≤ v ∧ v < 92 ↔ 70 ≤ v ∧ v ≤ 91 := by omega

/-- Exact inclusive interval of changed votes, when the upper threshold is positive. -/
theorem changed_band (lo hi cap v : Nat) (h : 0 < hi) :
    v ≤ cap ∧ lo ≤ v ∧ v < hi ↔
      lo ≤ v ∧ v ≤ min cap (hi - 1) := by omega

theorem zero_upper_no_gain (lo cap : Nat) :
    difference 0 lo cap ≠ .newlyAccepted := by
  simp [gain_iff]

end ConstitutionEC.Preventive
