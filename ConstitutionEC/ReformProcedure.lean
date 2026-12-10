namespace ConstitutionEC.ReformProcedure

/-- A gate is a documented premise, not a legal judgment by the checker. -/
inductive Gate where
  | passed
  | failed
  | unknown
  deriving DecidableEq, Repr

def combine : List Gate → Gate
  | [] => .passed
  | .failed :: _ => .failed
  | .passed :: xs => combine xs
  | .unknown :: xs => if combine xs = .failed then .failed else .unknown

theorem failed_iff (xs : List Gate) :
    combine xs = .failed ↔ .failed ∈ xs := by
  induction xs with
  | nil => simp [combine]
  | cons x xs ih =>
    cases x <;> simp [combine, ih]
    all_goals split <;> simp_all

theorem passed_iff (xs : List Gate) :
    combine xs = .passed ↔ ∀ x ∈ xs, x = .passed := by
  induction xs with
  | nil => simp [combine]
  | cons x xs ih =>
    cases x <;> simp [combine, ih]
    all_goals split <;> simp_all

/-- Fractions with positive denominators and physically possible counts. -/
def fractionGate (p q : Nat) (n v : Option Nat) : Gate :=
  match n, v with
  | some total, some yes =>
    if total = 0 ∨ q = 0 ∨ total < yes then .unknown
    else if p * total ≤ q * yes then .passed else .failed
  | _, _ => .unknown

theorem fraction_pass_iff (p q : Nat) (n v : Option Nat) :
    fractionGate p q n v = .passed ↔
    ∃ total yes, n = some total ∧ v = some yes ∧
      0 < total ∧ 0 < q ∧ yes ≤ total ∧ p * total ≤ q * yes := by
  cases n <;> cases v <;> simp [fractionGate]
  split <;> simp_all
  all_goals omega

theorem impossible_count_unknown (p q n v : Nat) (h : n < v) :
    fractionGate p q (some n) (some v) = .unknown := by
  simp [fractionGate, h]

theorem missing_count_unknown (p q : Nat) (n : Option Nat) :
    fractionGate p q n none = .unknown := by cases n <;> rfl

/-- Art. 441.2: one third initiative, two thirds approval.
Art. 441.1 citizen initiative 8%; Art. 442 citizen initiative 1%;
Art. 444 citizen request 12%. No automatic route selection. -/
theorem threshold_examples :
    fractionGate 1 3 (some 137) (some 45) = .failed ∧
    fractionGate 1 3 (some 137) (some 46) = .passed ∧
    fractionGate 2 3 (some 137) (some 91) = .failed ∧
    fractionGate 2 3 (some 137) (some 92) = .passed ∧
    fractionGate 8 100 (some 1000) (some 80) = .passed ∧
    fractionGate 1 100 (some 1000) (some 9) = .failed ∧
    fractionGate 12 100 (some 1000) (some 120) = .passed := by
  decide +kernel

/-- Normalized milestones only: not a complete institutional workflow. -/
inductive Milestone where
  | firstDebate
  | secondDebate
  | assemblyApproval
  | referendumCall
  | referendumApproval
  | publicationOrder
  deriving DecidableEq, Repr

inductive Route where
  | assemblyAmendment
  | partialReform
  deriving DecidableEq, Repr

def required : Route → List Milestone
  | .assemblyAmendment => [.firstDebate, .secondDebate, .assemblyApproval]
  | .partialReform => [.firstDebate, .secondDebate, .assemblyApproval,
                       .referendumCall, .referendumApproval, .publicationOrder]

/-- Exact normalized prefix, only after a reliable projection of the evidence.
An incomplete prefix is unknown, not failed. A mismatch is a trace failure,
not a ruling of invalidity. Additional debates must be normalized externally. -/
def trace : List Milestone → List Milestone → Gate
  | [], [] => .passed
  | _ :: _, [] => .unknown
  | [], _ :: _ => .failed
  | e :: es, a :: as => if e = a then trace es as else .failed

theorem trace_exact (xs : List Milestone) : trace xs xs = .passed := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [trace, ih]

theorem trace_pass_iff (expected actual : List Milestone) :
    trace expected actual = .passed ↔ expected = actual := by
  induction expected generalizing actual with
  | nil => cases actual <;> simp [trace]
  | cons x xs ih =>
    cases actual with
    | nil => simp [trace]
    | cons y ys =>
      by_cases h : x = y
      · subst y; simp [trace, ih]
      · simp [trace, h]

theorem trace_prefix_unknown (xs ys : List Milestone) (h : ys ≠ []) :
    trace (xs ++ ys) xs = .unknown := by
  induction xs with
  | nil => cases ys <;> simp_all [trace]
  | cons x xs ih => simp [trace, ih]

def audit (r : Route) (reliable : Bool) (observed : List Milestone)
    (initiative qualification timing approval : Gate) : Gate :=
  combine [initiative, qualification, timing, approval,
    if reliable then trace (required r) observed else .unknown]

theorem missing_qualification_no_pass (r : Route) (b : Bool)
    (xs : List Milestone) (i t a : Gate) :
    audit r b xs i .unknown t a ≠ .passed := by
  simp [audit, passed_iff]

theorem audit_examples :
    audit .assemblyAmendment true [.firstDebate,.secondDebate,.assemblyApproval]
      .passed .passed .passed .passed = .passed ∧
    audit .partialReform true [.firstDebate,.secondDebate,.assemblyApproval]
      .passed .passed .passed .passed = .unknown ∧
    audit .partialReform true [.firstDebate,.referendumCall]
      .passed .passed .passed .passed = .failed ∧
    audit .assemblyAmendment false [.firstDebate,.secondDebate,.assemblyApproval]
      .passed .passed .passed .passed = .unknown := by decide +kernel

/-- Elapsed values must already be normalized under the applicable rules.
No legal computation of days, suspensions or anniversaries is performed here. -/
def intervalGate (normalized : Bool) (elapsed : Option Nat) (lower : Nat)
    (upper : Option Nat) : Gate :=
  if !normalized then .unknown
  else match elapsed with
    | none => .unknown
    | some t =>
      if decide (lower ≤ t) && (upper.map (fun u => decide (t ≤ u))).getD true
      then .passed else .failed

theorem interval_examples :
    intervalGate true (some 89) 90 none = .failed ∧
    intervalGate true (some 90) 90 none = .passed ∧
    intervalGate true (some 45) 0 (some 45) = .passed ∧
    intervalGate true (some 46) 0 (some 45) = .failed ∧
    intervalGate true (some 7) 0 (some 7) = .passed ∧
    intervalGate false (some 8) 0 (some 7) = .unknown := by decide +kernel

/-- Acta 930, printed p.80 (PDF 89). The denominator cases are conditional;
registered participants are not the denominator of two thirds of members. -/
theorem amendment_vote_observation :
    (94 : Nat) + 36 = 130 ∧
    fractionGate 2 3 (some 137) (some 94) = .passed ∧
    fractionGate 2 3 (some 138) (some 94) = .passed := by decide +kernel

/-- Partial documentary projection of the real amendment, not a ruling. -/
theorem amendment_audit_unresolved :
    audit .assemblyAmendment true [.firstDebate,.secondDebate,.assemblyApproval]
      (fractionGate 1 3 (some 137) (some 46)) .unknown .unknown
      (fractionGate 2 3 (some 137) (some 94))
      = .unknown := by decide +kernel

/-- Dictamen 4-20-RC/20, p.2, paragraph 6: 46 of 137 signatures. -/
theorem observed_initiative :
    fractionGate 1 3 (some 137) (some 46) = .passed ∧
    fractionGate 1 3 (some 137) (some 45) = .failed := by decide +kernel

end ConstitutionEC.ReformProcedure
