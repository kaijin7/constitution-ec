import ConstitutionEC.ConsultationScope

namespace ConstitutionEC.ProposalHistory

/-- Documentary states of one target within one identified partial-reform
proposal. No state asserts present constitutional validity. -/
inductive Stage where
  | initial | requested | routeQualified | assemblyApproved
  | authorized | excluded | called | held | accepted | rejected
  deriving DecidableEq, Repr

def advance : Stage → Stage → Option Stage
  | .initial, .requested => some .requested
  | .requested, .routeQualified => some .routeQualified
  | .routeQualified, .assemblyApproved => some .assemblyApproved
  | .assemblyApproved, .authorized => some .authorized
  | .assemblyApproved, .excluded => some .excluded
  | .authorized, .called => some .called
  | .called, .held => some .held
  | .held, .accepted => some .accepted
  | .held, .rejected => some .rejected
  | _, _ => none

def replay (s : Stage) : List Stage → Option Stage
  | [] => some s
  | x :: xs => (advance s x).bind (fun t => replay t xs)

def eligible (s : Stage) (reviewed : Bool) (allowed ballot : List Nat)
    (target : Nat) (published exactText : Bool) : Bool :=
  decide (s = .accepted) &&
  ConsultationScope.eligible reviewed allowed ballot target .accepted published exactText

theorem terminal_excluded (x : Stage) (xs : List Stage) :
    replay .excluded (x::xs) = none := by cases x <;> rfl

theorem terminal_rejected (x : Stage) (xs : List Stage) :
    replay .rejected (x::xs) = none := by cases x <;> rfl

theorem no_skip :
    advance .routeQualified .called = none ∧
    advance .assemblyApproved .accepted = none ∧
    advance .excluded .called = none ∧
    advance .held .authorized = none := by decide

theorem eligibility_requires_accepted (s : Stage) (r : Bool) (a b : List Nat)
    (n : Nat) (p e : Bool) :
    eligible s r a b n p e = true ↔
      s = .accepted ∧ ConsultationScope.eligible r a b n .accepted p e = true := by
  simp [eligible]

def trace110 : List Stage :=
  [.requested,.routeQualified,.assemblyApproved,.authorized,.called,.held,.rejected]

def trace115 : List Stage :=
  [.requested,.routeQualified,.assemblyApproved,.excluded]

theorem observed_paths :
    replay .initial trace110 = some .rejected ∧
    replay .initial trace115 = some .excluded ∧
    eligible .rejected true [110] [110] 110 true true = false ∧
    eligible .excluded true [110] [110] 115 true true = false := by decide +kernel

end ConstitutionEC.ProposalHistory
