import ConstitutionEC.Structure
import ConstitutionEC.Snapshots

namespace ConstitutionEC.References

/-- Numeric article target in an explicitly resolved scope, in one documentary edition.
No inference about subsections, suffixed labels, external law or present validity. -/
structure Target where
  scope : Scope
  number : Nat

inductive Status where
  | present
  | absent
  | unknown
  deriving DecidableEq, Repr

/-- A negative result is allowed only with matching scope and explicit completeness.
Completeness is a separate documentary premise, not a consequence of a list. -/
def classify (doc : Inventory) (complete : Bool) (t : Target) : Status :=
  if t.scope = doc.scope then
    if t.number ∈ doc.numbers then .present
    else if complete then .absent else .unknown
  else .unknown

theorem absent_iff (doc : Inventory) (c : Bool) (t : Target) :
    classify doc c t = .absent ↔
      t.scope = doc.scope ∧ t.number ∉ doc.numbers ∧ c = true := by
  unfold classify
  split <;> simp_all
  split <;> simp_all

theorem present_iff (doc : Inventory) (c : Bool) (t : Target) :
    classify doc c t = .present ↔
      t.scope = doc.scope ∧ t.number ∈ doc.numbers := by
  unfold classify
  split <;> simp_all
  split <;> simp_all

theorem wrong_scope (doc : Inventory) (c : Bool) (t : Target)
    (h : t.scope ≠ doc.scope) : classify doc c t = .unknown := by
  simp [classify, h]

theorem incomplete_no_absence (doc : Inventory) (t : Target) :
    classify doc false t ≠ .absent := by
  simp [absent_iff]

/-- True only if both scope and completeness match; synthetic checks. -/
theorem synthetic_boundaries :
    classify ⟨"synthetic",.main,[1,2]⟩ true ⟨.main,3⟩ = .absent ∧
    classify ⟨"synthetic",.main,[1,2]⟩ false ⟨.main,3⟩ = .unknown ∧
    classify ⟨"synthetic",.main,[1,2]⟩ true ⟨.transition,1⟩ = .unknown := by
  decide +kernel

/-- Existing observed numbering, not a claim of constitutional validity. -/
theorem observed_scope :
    classify presidencia_main false ⟨.main,138⟩ = .present ∧
    classify presidencia_transition false ⟨.transition,1⟩ = .present ∧
    classify presidencia_transition false ⟨.main,1⟩ = .unknown := by
  decide +kernel

/-- Documentary link RT 20 -> main 179 (Presidencia p.166, line 16).
The extracted origin and target are present; historical applicability is not proved. -/
theorem transition_reference :
    classify presidencia_transition false ⟨.transition,20⟩ = .present ∧
    classify presidencia_main false ⟨.main,179⟩ = .present := by
  decide +kernel


end ConstitutionEC.References
