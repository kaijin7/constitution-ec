import ConstitutionEC.Normative

namespace ConstitutionEC.NormativeImpact

open Normative

/-- Differential of candidate status, not of legal validity.
Protected and noFlag are both non-candidate in this particular detector. -/
inductive Delta where
  | unknown
  | stable
  | introduced
  | removed
  deriving DecidableEq, Repr

def known (r : Result) : Bool := r != .unknown

def compare (before after : Result) : Delta :=
  if !known before || !known after then .unknown
  else if before == .candidate then
    if after == .candidate then .stable else .removed
  else if after == .candidate then .introduced else .stable

theorem introduced_iff (b a : Result) :
    compare b a = .introduced ↔
      known b = true ∧ b ≠ .candidate ∧ a = .candidate := by
  cases b <;> cases a <;> decide

theorem removed_iff (b a : Result) :
    compare b a = .removed ↔
      b = .candidate ∧ known a = true ∧ a ≠ .candidate := by
  cases b <;> cases a <;> decide

theorem unknown_iff (b a : Result) :
    compare b a = .unknown ↔ b = .unknown ∨ a = .unknown := by
  cases b <;> cases a <;> decide

theorem stable_iff (b a : Result) :
    compare b a = .stable ↔
      known b = true ∧ known a = true ∧
      (b = .candidate ↔ a = .candidate) := by
  cases b <;> cases a <;> decide

/-- Synthetic amendments; no automated interpretation of draft language. -/
theorem hypothetical_changes :
    compare (f08 .same .excluded .obligatory .permitted)
      (f08 .same .excluded .obligatory .forbidden) = .introduced ∧
    compare (f09 .same .excluded 1 2 .exclusive .exclusive)
      (f09 .same .excluded 1 2 .exclusive .concurrent) = .removed ∧
    compare (f09 .same .excluded 1 2 .exclusive .concurrent)
      (f09 .same .unknown 1 2 .exclusive .exclusive) = .unknown := by
  decide +kernel

end ConstitutionEC.NormativeImpact
