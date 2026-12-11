import ConstitutionEC.Referendum
import ConstitutionEC.VoteIdentity

namespace ConstitutionEC.ConsultationScope

/-- An article-level projection of one identified proposal, not the
entire constitutional text. Review is required before comparing lists. -/
def extras (allowed actual : List Nat) : List Nat :=
  actual.filter (fun n => n ∉ allowed)

def scopeGate (reviewed : Bool) (allowed actual : List Nat) : ReformProcedure.Gate :=
  if !reviewed || !VoteIdentity.validIds allowed || !VoteIdentity.validIds actual then .unknown
  else if (extras allowed actual).isEmpty then .passed else .failed

theorem extra_iff (a b : List Nat) (n : Nat) :
    n ∈ extras a b ↔ n ∈ b ∧ n ∉ a := by simp [extras]

theorem unknown_scope (a b : List Nat) : scopeGate false a b = .unknown := rfl

theorem failure_iff (a b : List Nat) :
    scopeGate true a b = .failed ↔
      VoteIdentity.validIds a = true ∧ VoteIdentity.validIds b = true ∧
      extras a b ≠ [] := by
  cases ha : VoteIdentity.validIds a <;> cases hb : VoteIdentity.validIds b <;>
    simp [scopeGate,ha,hb,List.isEmpty_iff]

/-- Scope and outcome are necessary gates, not a proof of legal validity.
A negative result is limited to this proposal. -/
def eligible (reviewed : Bool) (allowed ballot : List Nat) (n : Nat)
    (o : Referendum.Outcome) (published exactText : Bool) : Bool :=
  decide (scopeGate reviewed allowed ballot = .passed) &&
  decide (n ∈ ballot) && Referendum.eligible o published exactText

theorem eligibility_iff (r : Bool) (a b : List Nat) (n : Nat)
    (o : Referendum.Outcome) (p e : Bool) :
    eligible r a b n o p e = true ↔
      scopeGate r a b = .passed ∧ n ∈ b ∧ o = .accepted ∧ p = true ∧ e = true := by
  simp [eligible,Referendum.eligible_iff,and_assoc]

theorem excluded (r : Bool) (a b : List Nat) (n : Nat)
    (o : Referendum.Outcome) (p e : Bool) (h : n ∉ b) :
    eligible r a b n o p e = false := by simp [eligible,h]

theorem rejected (r : Bool) (a b : List Nat) (n : Nat) (p e : Bool) :
    eligible r a b n .rejected p e = false := by
  simp [eligible,Referendum.rejected_never_eligible]

theorem observed_2025 :
    extras [110] [110,115] = [115] ∧
    scopeGate true [110] [110,115] = .failed ∧
    scopeGate true [110] [110] = .passed ∧
    Referendum.outcome 4392748 6142188 = .rejected ∧
    eligible true [110] [110] 110 (Referendum.outcome 4392748 6142188) true true = false ∧
    eligible true [110] [110] 115 .accepted true true = false := by decide +kernel

end ConstitutionEC.ConsultationScope
