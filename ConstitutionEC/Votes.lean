namespace ConstitutionEC.Votes

/-- Hipótesis aritméticas para la ratificación ante una objeción parcial.
El denominador y la regla aplicable deben establecerse por separado. -/
inductive Rule where
  | twoThirds
  | strictMajority
  deriving DecidableEq, Repr

def minimum (rule : Rule) (members : Nat) : Nat :=
  match rule with
  | .twoThirds => (2 * members + 2) / 3
  | .strictMajority => members / 2 + 1

def condition (rule : Rule) (members votes : Nat) : Prop :=
  match rule with
  | .twoThirds => 2 * members ≤ 3 * votes
  | .strictMajority => members < 2 * votes

theorem threshold_iff (r : Rule) (n v : Nat) :
    minimum r n ≤ v ↔ condition r n v := by
  cases r <;> simp only [minimum, condition] <;> omega

/-- F16. Ningún recuento admisible alcanza el mínimo con los votantes disponibles. -/
def impossible (r : Rule) (members available : Nat) : Bool :=
  decide (available < minimum r members)

theorem impossible_iff (r : Rule) (n a : Nat) :
    impossible r n a = true ↔ ¬ ∃ v, v ≤ a ∧ condition r n v := by
  simp only [impossible, decide_eq_true_eq, ← threshold_iff]
  constructor
  · rintro h ⟨v, hv, hm⟩
    exact (Nat.not_le_of_lt h) (Nat.le_trans hm hv)
  · intro h
    exact Nat.lt_of_not_ge fun hle => h ⟨a, Nat.le_refl _, hle⟩

/-- Comparación paramétrica. No atribuye a una legislatura un tamaño determinado. -/
theorem relaxation (n v : Nat) (positive : 0 < n)
    (h : condition .twoThirds n v) : condition .strictMajority n v := by
  simp only [condition] at h ⊢
  omega

/-- Caso sintético con disponibilidad de 70 votos afirmativos como máximo. -/
theorem hypothetical :
    impossible .twoThirds 138 70 = true ∧
    impossible .strictMajority 138 70 = false := by decide +kernel

end ConstitutionEC.Votes
