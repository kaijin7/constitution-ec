namespace ConstitutionEC.Complement

/-- Coverage applies to the precisely identified complementary instrument,
date, authority and corpus, including substitutes. The input is a premise. -/
inductive Evidence where
  | unknown
  | yes
  | no
  deriving DecidableEq, Repr

inductive Result where
  | unknown
  | instrumentFound
  | implementationPending
  | notDue
  | omissionCandidate
  | noMandate
  deriving DecidableEq, Repr

def audit (mandate due complete instrument implemented : Evidence) : Result :=
  match mandate with
  | .unknown => .unknown
  | .no => .noMandate
  | .yes =>
    match instrument with
    | .yes => if implemented = .no then .implementationPending else .instrumentFound
    | .unknown => .unknown
    | .no =>
      match due with
      | .no => .notDue
      | .unknown => .unknown
      | .yes => if complete = .yes then .omissionCandidate else .unknown

theorem omission_iff (m d c i e : Evidence) :
    audit m d c i e = .omissionCandidate ↔
      m = .yes ∧ d = .yes ∧ c = .yes ∧ i = .no := by
  cases m <;> cases d <;> cases c <;> cases i <;> cases e <;> decide

theorem incomplete_no_omission (m d i e : Evidence) :
    audit m d .unknown i e ≠ .omissionCandidate := by
  simp [omission_iff]

theorem implementation_not_omission (d c : Evidence) :
    audit .yes d c .yes .no = .implementationPending := rfl

theorem no_instrument_evidence_unknown (d c e : Evidence) :
    audit .yes d c .unknown e = .unknown := rfl

theorem synthetic_examples :
    audit .yes .yes .yes .no .unknown = .omissionCandidate ∧
    audit .yes .yes .no .no .unknown = .unknown ∧
    audit .yes .no .yes .no .unknown = .notDue ∧
    audit .yes .yes .yes .yes .no = .implementationPending := by
  decide +kernel

/-- Transitional mandate known from a documentary extract; no evidence
of completeness, substitute instruments or legally computed deadline. -/
theorem transitional_unresolved :
    audit .yes .unknown .unknown .unknown .unknown = .unknown := rfl

end ConstitutionEC.Complement
