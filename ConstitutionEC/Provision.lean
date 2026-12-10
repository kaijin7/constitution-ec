namespace ConstitutionEC.Provision

inductive Group where
  | transitional | general | repeal | finalClause | transitionArticle
  deriving DecidableEq

structure Key where
  instrument : String
  group : Group
  ordinal : Nat
  deriving DecidableEq

structure Observation where
  edition : String
  key : Key

/-- F06 compara rótulos dentro de la misma edición, sin inferir vigencia. -/
def collision (a b : Observation) : Bool :=
  decide (a.edition = b.edition ∧ a.key = b.key)

theorem collision_iff (a b : Observation) :
    collision a b = true ↔ a.edition = b.edition ∧
      a.key.instrument = b.key.instrument ∧ a.key.group = b.key.group ∧
      a.key.ordinal = b.key.ordinal := by
  rcases a with ⟨_, ⟨_, _, _⟩⟩
  rcases b with ⟨_, ⟨_, _, _⟩⟩
  simp [collision]

theorem different_origin (a b : Observation)
    (h : a.key.instrument ≠ b.key.instrument) : collision a b = false := by
  cases e : collision a b with
  | false => rfl
  | true => exact False.elim (h ((collision_iff a b).mp e).2.1)

end ConstitutionEC.Provision
