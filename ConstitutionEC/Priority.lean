import ConstitutionEC.Versions

namespace ConstitutionEC.Priority

/-- Numeric rank is merely the ordinary order of article 425. No automatic
resolution when competence or more favorable human-rights rules are unsettled. -/
inductive Rank where
  | constitution | treaty | organic | ordinary | regional
  | regulation | ordinance | resolution | other
  deriving DecidableEq, Repr

def level : Rank → Nat
  | .constitution => 0
  | .treaty => 1
  | .organic => 2
  | .ordinary => 3
  | .regional => 4
  | .regulation => 5
  | .ordinance => 6
  | .resolution => 7
  | .other => 8

inductive Verdict where
  | unknown | noConflict | sameRank | leftPriority | rightPriority
  deriving DecidableEq, Repr

/-- An ordinary priority suggestion, not an invalidity decision.
The review gate must include temporal applicability, competence and rights. -/
def compare (aligned reviewed conflict : Bool) (a b : Rank) : Verdict :=
  if !aligned || !reviewed then .unknown
  else if !conflict then .noConflict
  else if level a < level b then .leftPriority
  else if level b < level a then .rightPriority
  else .sameRank

theorem left_iff (a b : Rank) (x y c : Bool) :
    compare x y c a b = .leftPriority ↔
      x = true ∧ y = true ∧ c = true ∧ level a < level b := by
  cases x <;> cases y <;> cases c <;> simp [compare]
  split <;> simp_all
  all_goals split <;> simp_all

theorem unresolved_review (a b : Rank) (x c : Bool) :
    compare x false c a b = .unknown := by cases x <;> rfl

theorem same_rank (a : Rank) :
    compare true true true a a = .sameRank := by simp [compare]

/-- The documentary threshold comparison has no established joint applicability. -/
theorem lofl_open :
    compare true false true .constitution .organic = .unknown ∧
    compare true true true .constitution .organic = .leftPriority := by
  decide +kernel

/-- A judicial disposition has its own source, target identity and exact scope.
Not listed is not a declaration of validity. -/
inductive Ruling where
  | unknown | expresslyInvalidated | notListed
  deriving DecidableEq, Repr

def scope (sameInstrument : Bool) (articles : List Nat) (n : Nat) : Ruling :=
  if !sameInstrument then .unknown
  else if n ∈ articles then .expresslyInvalidated else .notListed

theorem scope_iff (same : Bool) (xs : List Nat) (n : Nat) :
    scope same xs n = .expresslyInvalidated ↔ same = true ∧ n ∈ xs := by
  cases same <;> simp [scope]

theorem observed_judgment :
    scope true Versions.invalidatedCJ 1 = .expresslyInvalidated ∧
    scope true Versions.invalidatedCJ 2 = .notListed ∧
    scope false Versions.invalidatedCJ 86 = .unknown := by decide +kernel

end ConstitutionEC.Priority
