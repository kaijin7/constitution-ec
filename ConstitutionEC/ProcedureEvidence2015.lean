import ConstitutionEC.Votes
import ConstitutionEC.VoteIdentity

namespace ConstitutionEC.ProcedureEvidence2015

def enactedNumber (proposal : Nat) : Option Nat :=
  if proposal < 2 || 17 < proposal || proposal == 9 then none
  else if proposal < 9 then some (proposal - 1)
  else some (proposal - 2)

theorem correspondence :
    ((List.range' 1 17).filterMap enactedNumber) = List.range' 1 15 := by decide +kernel

theorem omitted_and_renumbered :
    enactedNumber 1 = none ∧ enactedNumber 9 = none ∧
    enactedNumber 8 = some 7 ∧ enactedNumber 10 = some 8 := by decide +kernel

/-- Independent arithmetic and retrospective grouping control. -/
theorem threshold_does_not_resolve_grouping :
    Votes.minimum .twoThirds 137 = 92 ∧
    Votes.condition .twoThirds 137 100 ∧
    VoteIdentity.audit true true true (List.range' 1 15) [List.range' 1 15] =
      .failed := by unfold Votes.condition; decide +kernel

end ConstitutionEC.ProcedureEvidence2015
