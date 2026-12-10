namespace ConstitutionEC.Referendum

inductive Outcome where
  | accepted
  | rejected
  | unresolved
  deriving DecidableEq, Repr

/-- Valid ballots only. A tie or no evidence is not an approval. -/
def outcome (yes no : Nat) : Outcome :=
  if yes > no then .accepted else if yes < no then .rejected else .unresolved

theorem accepted_iff (y n : Nat) : outcome y n = .accepted ↔ n < y := by
  unfold outcome
  split <;> simp_all
  split <;> simp_all

theorem rejected_iff (y n : Nat) : outcome y n = .rejected ↔ y < n := by
  unfold outcome
  split
  · rename_i h
    simp
    omega
  · split <;> simp_all

/-- An electoral result cannot authorize inserting a rejected proposal.
Publication and legal effect are separate evidence. -/
def eligible (o : Outcome) (published annexVerified : Bool) : Bool :=
  decide (o = .accepted) && published && annexVerified

theorem eligible_iff (o : Outcome) (p a : Bool) :
    eligible o p a = true ↔ o = .accepted ∧ p = true ∧ a = true := by
  cases o <;> cases p <;> cases a <;> decide

theorem rejected_never_eligible (p a : Bool) :
    eligible .rejected p a = false := by
  cases p <;> cases a <;> decide

theorem missing_annex (o : Outcome) (p : Bool) :
    eligible o p false = false := by
  cases o <;> cases p <;> decide

/-- RO 554, pp. 48-49; A-E only, not the six consultation questions. -/
def results : List (Nat × Nat) :=
  [(7079407,2720584),(6263941,3472059),(5771174,3860518),
   (3314564,6199181),(2912979,6638627)]

theorem results_2024 :
    results.map (fun (y,n) => outcome y n) =
      [.accepted,.accepted,.accepted,.rejected,.rejected] := by
  decide +kernel

end ConstitutionEC.Referendum
