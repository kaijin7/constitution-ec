import ConstitutionEC.Amendments2015

namespace ConstitutionEC.Election2018

/-- Target of the 2015 instrument, not a number in the Constitution. -/
inductive OldPart where
  | article (n : Nat)
  | transitional (n : Nat)
  deriving DecidableEq, Repr

def expresslyAffected : OldPart → Bool
  | .article n => n == 2 || n == 4
  | .transitional n => n == 2

theorem affected_iff (p : OldPart) :
    expresslyAffected p = true ↔
      p = .article 2 ∨ p = .article 4 ∨ p = .transitional 2 := by
  cases p <;> simp [expresslyAffected]

/-- Documentary date candidates remain separate from an adjudicated legal boundary.
The 2018 text refers to approval, while the cited judicial account refers
to the publication of the results. No interpretation is selected here. -/
structure Dates where
  vote : Nat
  proclamation : Nat
  resultsPublication : Nat
  annexPublication : Nat
  legalBoundary : Option Nat

def observed : Dates :=
  ⟨20180204, 20180208, 20180214, 20180215, none⟩

def cessation (dates : Dates) (p : OldPart) : Option Nat :=
  if expresslyAffected p then dates.legalBoundary else none

theorem boundary_iff (d : Dates) (p : OldPart) (t : Nat) :
    cessation d p = some t ↔ expresslyAffected p = true ∧ d.legalBoundary = some t := by
  cases h : expresslyAffected p <;> simp [cessation,h]

theorem unresolved_boundary (p : OldPart) :
    cessation observed p = none := by
  cases h : expresslyAffected p <;> simp [cessation, observed,h]

theorem documentary_order :
    observed.vote < observed.proclamation ∧
    observed.proclamation < observed.resultsPublication ∧
    observed.resultsPublication < observed.annexPublication := by decide +kernel

/-- The 2022 admission and 2024 decision concerned only the admitted target.
A limited merits dismissal does not affirm validity for every possible claim. -/
inductive Subject where
  | constitution114 | constitutionGeneral (n : Nat) | electoral93Second | other
  deriving DecidableEq, Repr

inductive Outcome where
  | outsideMerits | dismissedOnArguments | unknown
  deriving DecidableEq, Repr

def reviewedScope (admitted : List Subject) (target : Subject)
    (dismissed : Bool) : Outcome :=
  if target ∉ admitted then .outsideMerits
  else if dismissed then .dismissedOnArguments else .unknown

theorem dismissal_iff (xs : List Subject) (t : Subject) (d : Bool) :
    reviewedScope xs t d = .dismissedOnArguments ↔ t ∈ xs ∧ d = true := by
  by_cases h : t ∈ xs <;> cases d <;> simp [reviewedScope,h]

theorem observed_scope :
    reviewedScope [.electoral93Second] .electoral93Second true = .dismissedOnArguments ∧
    reviewedScope [.electoral93Second] .constitution114 true = .outsideMerits ∧
    reviewedScope [.electoral93Second] (.constitutionGeneral 1) true = .outsideMerits ∧
    reviewedScope [.electoral93Second] (.constitutionGeneral 2) true = .outsideMerits := by
  decide +kernel

end ConstitutionEC.Election2018
