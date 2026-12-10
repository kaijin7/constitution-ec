namespace ConstitutionEC.Deadlines

/-- Inclusive bounds on one normalized, discrete time axis.
A comparable pair must already share action, subject, trigger, units and legal context. -/
structure Window where
  lower : Nat
  upper : Nat
  deriving DecidableEq, Repr

def feasible (a b : Window) : Prop :=
  ∃ t : Nat, a.lower ≤ t ∧ t ≤ a.upper ∧ b.lower ≤ t ∧ t ≤ b.upper

def incompatible (a b : Window) : Bool :=
  decide (min a.upper b.upper < max a.lower b.lower)

theorem feasible_iff (a b : Window) :
    feasible a b ↔ max a.lower b.lower ≤ min a.upper b.upper := by
  constructor
  · rintro ⟨t, al, au, bl, bu⟩
    omega
  · intro h
    exact ⟨max a.lower b.lower, by omega, by omega, by omega, by omega⟩

theorem incompatible_iff (a b : Window) :
    incompatible a b = true ↔ ¬ feasible a b := by
  rw [feasible_iff]
  simp [incompatible]

theorem incompatible_comm (a b : Window) :
    incompatible a b = incompatible b a := by
  simp [incompatible, Nat.min_comm, Nat.max_comm]

inductive Result where
  | unknown
  | compatible
  | conflict
  deriving DecidableEq, Repr

def classify (comparable : Bool) (a b : Option Window) : Result :=
  match comparable, a, b with
  | true, some x, some y => if incompatible x y then .conflict else .compatible
  | _, _, _ => .unknown

theorem conflict_iff (c : Bool) (a b : Option Window) :
    classify c a b = .conflict ↔
      c = true ∧ ∃ x y, a = some x ∧ b = some y ∧ ¬ feasible x y := by
  cases c <;> cases a <;> cases b <;> simp [classify, ← incompatible_iff]

theorem incomparable_unknown (a b : Option Window) :
    classify false a b = .unknown := by
  cases a <;> cases b <;> rfl

theorem missing_unknown (c : Bool) (b : Option Window) :
    classify c none b = .unknown := by
  cases c <;> cases b <;> rfl

theorem endpoint_shared (a b : Window) (h : a.upper = b.lower)
    (ha : a.lower ≤ a.upper) (hb : b.lower ≤ b.upper) :
    feasible a b := by
  exact ⟨a.upper, ha, by omega, by omega, by omega⟩

theorem monotone_conflict (a b a' b' : Window)
    (al : a.lower ≤ a'.lower) (au : a'.upper ≤ a.upper)
    (bl : b.lower ≤ b'.lower) (bu : b'.upper ≤ b.upper)
    (h : incompatible a b = true) : incompatible a' b' = true := by
  rw [incompatible_iff] at h ⊢
  intro hf
  obtain ⟨t, x, y, z, w⟩ := hf
  exact h ⟨t, by omega, by omega, by omega, by omega⟩

/-- Deliberately synthetic: units and common trigger are premises. -/
theorem synthetic :
    classify true (some ⟨0,30⟩) (some ⟨31,60⟩) = .conflict ∧
    classify true (some ⟨0,30⟩) (some ⟨30,60⟩) = .compatible ∧
    classify false (some ⟨0,30⟩) (some ⟨31,60⟩) = .unknown := by
  decide +kernel

end ConstitutionEC.Deadlines
