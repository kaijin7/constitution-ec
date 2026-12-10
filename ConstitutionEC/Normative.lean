namespace ConstitutionEC.Normative

/-- Same action, subject, time and context for F08; same function, territory
and time for F09. The evidence-based alignment is supplied externally. -/
inductive Alignment where
  | same
  | different
  | unknown
  deriving DecidableEq, Repr

inductive Review where
  | excluded
  | applies
  | unknown
  deriving DecidableEq, Repr

inductive Result where
  | unknown
  | noFlag
  | exceptionProtected
  | candidate
  deriving DecidableEq, Repr

def screen (a : Alignment) (r : Review) (clash : Bool) : Result :=
  match a with
  | .unknown => .unknown
  | .different => .noFlag
  | .same =>
    if !clash then .noFlag else
      match r with
      | .unknown => .unknown
      | .applies => .exceptionProtected
      | .excluded => .candidate

theorem candidate_iff (a : Alignment) (r : Review) (c : Bool) :
    screen a r c = .candidate ↔
      a = .same ∧ r = .excluded ∧ c = true := by
  cases a <;> cases r <;> cases c <;> decide

theorem alignment_unknown (r : Review) (c : Bool) :
    screen .unknown r c = .unknown := rfl

theorem unresolved_no_candidate (a : Alignment) (c : Bool) :
    screen a .unknown c ≠ .candidate := by
  cases a <;> cases c <;> decide

inductive Mode where
  | obligatory
  | forbidden
  | permitted
  deriving DecidableEq, Repr

/-- A permission contributes no hard Boolean constraint. This deliberately
does not model strong permissions or a complete deontic logic. -/
def satisfies (m : Mode) (performed : Bool) : Bool :=
  match m with
  | .obligatory => performed
  | .forbidden => !performed
  | .permitted => true

def deonticClash (x y : Mode) : Bool :=
  (x == .obligatory && y == .forbidden) ||
  (x == .forbidden && y == .obligatory)

theorem deontic_clash_iff (x y : Mode) :
    deonticClash x y = true ↔
      ¬ ∃ b : Bool, satisfies x b = true ∧ satisfies y b = true := by
  cases x <;> cases y <;> decide +kernel

theorem permission_no_clash (x : Mode) :
    deonticClash .permitted x = false := by cases x <;> rfl

def f08 (a : Alignment) (r : Review) (x y : Mode) : Result :=
  screen a r (deonticClash x y)

theorem f08_iff (a : Alignment) (r : Review) (x y : Mode) :
    f08 a r x y = .candidate ↔ a = .same ∧ r = .excluded ∧
      ¬ ∃ b : Bool, satisfies x b = true ∧ satisfies y b = true := by
  rw [f08, candidate_iff, deontic_clash_iff]

inductive Capacity where
  | exclusive
  | concurrent
  | delegated
  | subsidiary
  | exceptional
  deriving DecidableEq, Repr

/-- Authority IDs denote distinct legal holders, not just spelling variants.
Only exclusive title versus exclusive title can trigger this narrow detector. -/
def titleClash (x y : Nat) (m n : Capacity) : Bool :=
  decide (x ≠ y ∧ m = .exclusive ∧ n = .exclusive)

def f09 (a : Alignment) (r : Review) (x y : Nat) (m n : Capacity) : Result :=
  screen a r (titleClash x y m n)

theorem f09_iff (a : Alignment) (r : Review) (x y : Nat) (m n : Capacity) :
    f09 a r x y m n = .candidate ↔
      a = .same ∧ r = .excluded ∧ (x ≠ y ∧ m = .exclusive ∧ n = .exclusive) := by
  simp [f09, candidate_iff, titleClash]

theorem same_holder (a : Alignment) (r : Review) (x : Nat) (m n : Capacity) :
    f09 a r x x m n ≠ .candidate := by
  simp [f09_iff]

theorem concurrent_not_candidate (a : Alignment) (r : Review) (x y : Nat) (m : Capacity) :
    f09 a r x y .concurrent m ≠ .candidate := by
  simp [f09_iff]

theorem different_functions (r : Review) (x y : Nat) (m n : Capacity) :
    f09 .different r x y m n = .noFlag := rfl

/-- Observed textual distinctions: art. 265 concurrent title; arts. 261.6
and 264.7 have distinct policy and infrastructure functions.
These are scoped comparisons only, not a complete competence adjudication. -/
theorem documentary_examples :
    f09 .same .unknown 1 2 .concurrent .concurrent = .noFlag ∧
    f09 .different .unknown 1 2 .exclusive .exclusive = .noFlag ∧
    f09 .unknown .unknown 1 2 .exclusive .exclusive = .unknown := by
  decide +kernel

theorem synthetic_boundaries :
    f08 .same .excluded .obligatory .forbidden = .candidate ∧
    f08 .same .unknown .obligatory .forbidden = .unknown ∧
    f08 .same .applies .obligatory .forbidden = .exceptionProtected ∧
    f09 .same .excluded 1 2 .exclusive .exclusive = .candidate ∧
    f09 .same .excluded 1 2 .exclusive .delegated = .noFlag := by
  decide +kernel

end ConstitutionEC.Normative
