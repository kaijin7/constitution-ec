import ConstitutionEC.Structure

namespace ConstitutionEC.ReferenceImpact

structure Identifier where
  scope : Scope
  number : Nat
  deriving DecidableEq, Repr

/-- Explicitly affected identifiers, not inferred from full-text similarity.
No assumption that either list is exhaustive. -/
structure Edge where
  origin : Identifier
  target : Identifier
  deriving DecidableEq, Repr

def needsReview (changed : List Identifier) (e : Edge) : Bool :=
  decide (e.target ∈ changed ∧ e.origin ∉ changed)

theorem review_iff (changed : List Identifier) (e : Edge) :
    needsReview changed e = true ↔ e.target ∈ changed ∧ e.origin ∉ changed := by
  simp [needsReview]

theorem explicitly_changed_origin_excluded (changed : List Identifier) (e : Edge)
    (h : e.origin ∈ changed) : needsReview changed e = false := by
  simp [needsReview, h]

theorem unchanged_target (changed : List Identifier) (e : Edge)
    (h : e.target ∉ changed) : needsReview changed e = false := by
  simp [needsReview, h]

/-- The scope field distinguishes RT20 from main 20.
The 2011 act expressly modified RT20 and art.179 together.
A later hypothetical amendment to art.179 alone requires reviewing RT20,
but does not establish continued application or a broken reference. -/
theorem observed_and_hypothetical :
    needsReview [⟨.transition,20⟩,⟨.main,179⟩,⟨.main,180⟩,⟨.main,181⟩] ⟨⟨.transition,20⟩,⟨.main,179⟩⟩ = false ∧
    needsReview [⟨.main,179⟩] ⟨⟨.transition,20⟩,⟨.main,179⟩⟩ = true ∧
    needsReview [⟨.main,20⟩] ⟨⟨.transition,20⟩,⟨.main,179⟩⟩ = false := by decide +kernel

end ConstitutionEC.ReferenceImpact
