import ConstitutionEC.Subdivision

namespace ConstitutionEC.PathImpact

open Subdivision

/-- Structural overlap, not proof of semantic interference or a broken link.
A modification of an ancestor may affect a descendant, and vice versa. -/
def pathPrefix (a b : List Part) : Bool :=
  decide (a = b.take a.length)

def overlaps (a b : Target) : Bool :=
  decide (a.scope = b.scope ∧ a.article = b.article) &&
    (pathPrefix a.path b.path || pathPrefix b.path a.path)

theorem overlap_iff (a b : Target) :
    overlaps a b = true ↔
      a.scope = b.scope ∧ a.article = b.article ∧
      (a.path = b.path.take a.path.length ∨ b.path = a.path.take b.path.length) := by
  simp [overlaps,pathPrefix,and_assoc]

theorem symmetric (a b : Target) : overlaps a b = overlaps b a := by
  cases ha : overlaps a b <;> cases hb : overlaps b a <;> try rfl
  · have h := (overlap_iff b a).mp hb
    have hh : overlaps a b = true := (overlap_iff a b).mpr
      ⟨h.1.symm,h.2.1.symm,h.2.2.symm⟩
    simp_all
  · have h := (overlap_iff a b).mp ha
    have hh : overlaps b a = true := (overlap_iff b a).mpr
      ⟨h.1.symm,h.2.1.symm,h.2.2.symm⟩
    simp_all

theorem article_overlap (a : Target) :
    overlaps ⟨a.scope,a.article,[]⟩ a = true := by simp [overlaps,pathPrefix]

theorem different_scope (a b : Target) (h : a.scope ≠ b.scope) :
    overlaps a b = false := by simp [overlaps,h]

theorem different_article (a b : Target) (h : a.article ≠ b.article) :
    overlaps a b = false := by simp [overlaps,h]

/-- Exact structural target and conservative parent envelope for the
unnumbered last paragraph of art. 180 are not identical claims. -/
inductive Result where
  | unknown | noneListed | originOnly | targetOnly | both
  deriving DecidableEq, Repr

def audit (identityReviewed : Bool) (changed : List Target) (origin target : Target) : Result :=
  if !identityReviewed then .unknown
  else match changed.any (overlaps origin), changed.any (overlaps target) with
    | false,false => .noneListed
    | true,false => .originOnly
    | false,true => .targetOnly
    | true,true => .both

theorem unreviewed (xs : List Target) (o t : Target) :
    audit false xs o t = .unknown := rfl

theorem target_only_iff (xs : List Target) (o t : Target) :
    audit true xs o t = .targetOnly ↔
      (¬ ∃ x ∈ xs, overlaps o x = true) ∧
      ∃ x ∈ xs, overlaps t x = true := by
  simp only [audit, Bool.not_true, Bool.false_eq_true, ↓reduceIte]
  cases ho : xs.any (overlaps o) <;> cases ht : xs.any (overlaps t) <;>
    simp_all [List.any_eq_true]

theorem boundaries :
    overlaps ⟨.main,77,[.numeral 9]⟩ ⟨.main,77,[.numeral 9,.paragraph 1]⟩ = true ∧
    overlaps ⟨.main,77,[.numeral 9]⟩ ⟨.main,77,[.numeral 11]⟩ = false ∧
    overlaps ⟨.main,77,[.paragraph 1]⟩ ⟨.main,77,[.numeral 1]⟩ = false ∧
    audit true [⟨.transition,20,[]⟩,⟨.main,179,[]⟩]
      ⟨.transition,20,[]⟩ ⟨.main,179,[]⟩ = .both ∧
    audit true [⟨.main,179,[]⟩]
      ⟨.transition,20,[]⟩ ⟨.main,179,[]⟩ = .targetOnly := by decide +kernel

end ConstitutionEC.PathImpact
