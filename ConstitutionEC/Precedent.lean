namespace ConstitutionEC.Precedent

inductive Role where
  | holding | dictum | dissent | unresolved
  deriving DecidableEq, Repr

inductive Finding where
  | unknown | nonHolding | noPattern | candidate
  deriving DecidableEq, Repr

/-- Only identified holdings, with binding scope, relevant facts, dates,
and subsequent treatment checked, can activate this restricted pattern. -/
def audit (a b : Role) (scopeChecked : Bool) (opposed : Option Bool) : Finding :=
  if a = .unresolved ∨ b = .unresolved then .unknown
  else if a ≠ .holding ∨ b ≠ .holding then .nonHolding
  else if !scopeChecked then .unknown
  else match opposed with
    | none => .unknown
    | some false => .noPattern
    | some true => .candidate

theorem candidate_iff (a b : Role) (s : Bool) (o : Option Bool) :
    audit a b s o = .candidate ↔
      a = .holding ∧ b = .holding ∧ s = true ∧ o = some true := by
  cases a <;> cases b <;> cases s <;> cases o <;> simp [audit]
  rename_i v
  cases v <;> decide

theorem dissent_no_candidate (a : Role) (s : Bool) (o : Option Bool) :
    audit a .dissent s o ≠ .candidate := by simp [candidate_iff]

theorem unresolved_scope (o : Option Bool) :
    audit .holding .holding false o = .unknown := rfl

/-- Dictamen 4-20-RC/20 pp.5-6: majority decision and dissent.
Disagreement inside one judgment is not conflict between binding holdings. -/
theorem observed_dissent :
    audit .holding .dissent false (some true) = .nonHolding := by decide +kernel

end ConstitutionEC.Precedent
