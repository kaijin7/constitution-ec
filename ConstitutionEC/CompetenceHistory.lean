import ConstitutionEC.Normative
import ConstitutionEC.Election2018

namespace ConstitutionEC.CompetenceHistory

inductive Action where
  | plan | build | maintain
  deriving DecidableEq, Repr

inductive Authorization where
  | unknown | granted | denied
  deriving DecidableEq, Repr

inductive ClauseResult where
  | unknown | conditionMet | conditionNotMet | notExpresslyListed
  deriving DecidableEq, Repr

/-- Evaluates only the express authorization condition of the published 2015
municipal clause. Does not establish legal permission from all applicable rules. -/
def municipalClause (a : Action) (x : Authorization) : ClauseResult :=
  match a with
  | .plan => .notExpresslyListed
  | .build | .maintain =>
    match x with
    | .unknown => .unknown
    | .granted => .conditionMet
    | .denied => .conditionNotMet

theorem condition_met_iff (a : Action) (x : Authorization) :
    municipalClause a x = .conditionMet ↔
    (a = .build ∨ a = .maintain) ∧ x = .granted := by
  cases a <;> cases x <;> decide

theorem unknown_build : municipalClause .build .unknown = .unknown := rfl

theorem plan_not_listed (x : Authorization) :
    municipalClause .plan x = .notExpresslyListed := rfl

/-- Exclusive title is not manufactured from an authorization to manage.
This is a synthetic normalization control, not an exhaustive reading of art. 264. -/
theorem authorization_not_double_title (a : Normative.Alignment) (r : Normative.Review) :
    Normative.f09 a r 1 2 .exclusive .exceptional ≠ .candidate := by
  simp [Normative.f09_iff]

theorem route_matches_referendum (n : Nat) :
    Amendments2015.route n = some .referendum ↔
    Election2018.expresslyAffected (.article n) = true := by
  rw [Amendments2015.referendum_iff, Election2018.affected_iff]
  simp

theorem route_counts :
    ((List.range' 1 15).filter (fun n => Amendments2015.route n == some .referendum)).length = 2 ∧
    ((List.range' 1 15).filter (fun n => Amendments2015.route n == some .court)).length = 13 := by
  decide +kernel

end ConstitutionEC.CompetenceHistory
