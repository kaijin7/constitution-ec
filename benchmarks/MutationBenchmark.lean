import ConstitutionEC

namespace ConstitutionEC.MutationBenchmark

/-- Synthetic input mutations only. Expected results are external labels.
Output is kept separate from legal status or corpus coverage. -/
def cases : List (String × String × String × String) :=
  [("F01:present", "clean", "present", reprStr (References.classify ⟨"synthetic",.main,[1,2]⟩ true ⟨.main,2⟩)),
   ("F01:missing_target", "flag", "absent", reprStr (References.classify ⟨"synthetic",.main,[1,2]⟩ true ⟨.main,3⟩)),
   ("F01:incomplete", "unknown", "unknown", reprStr (References.classify ⟨"synthetic",.main,[1,2]⟩ false ⟨.main,3⟩)),
   ("F02:before_end", "clean", "noTemporalFlag", reprStr (ReferenceTime.f02 true ⟨1,100⟩ 29 (some 30) .exceptionsExcluded)),
   ("F02:after_end", "flag", "candidate", reprStr (ReferenceTime.f02 true ⟨1,100⟩ 30 (some 30) .exceptionsExcluded)),
   ("F02:exception", "clean", "exceptionProtected", reprStr (ReferenceTime.f02 true ⟨1,100⟩ 30 (some 30) .exceptionApplies)),
   ("F02:unreviewed", "unknown", "unknown", reprStr (ReferenceTime.f02 true ⟨1,100⟩ 30 (some 30) .unresolved)),
   ("F03:on_start", "clean", "noTemporalFlag", reprStr (ReferenceTime.f03 true ⟨1,100⟩ 30 (some 30) .exceptionsExcluded)),
   ("F03:before_start", "flag", "candidate", reprStr (ReferenceTime.f03 true ⟨1,100⟩ 29 (some 30) .exceptionsExcluded)),
   ("F03:missing_start", "unknown", "unknown", reprStr (ReferenceTime.f03 true ⟨1,100⟩ 29 none .exceptionsExcluded)),
   ("F04:valid", "clean", "false", reprStr (Calendar.invalid ⟨2024,4,30⟩)),
   ("F04:april31", "flag", "true", reprStr (Calendar.invalid ⟨2024,4,31⟩)),
   ("F04:leap", "clean", "false", reprStr (Calendar.invalid ⟨2024,2,29⟩)),
   ("F05:endpoint", "clean", "compatible", reprStr (Deadlines.classify true (some ⟨0,30⟩) (some ⟨30,60⟩))),
   ("F05:disjoint", "flag", "conflict", reprStr (Deadlines.classify true (some ⟨0,30⟩) (some ⟨31,60⟩))),
   ("F05:different_context", "unknown", "unknown", reprStr (Deadlines.classify false (some ⟨0,30⟩) (some ⟨31,60⟩))),
   ("F06:sequence", "clean", "false", reprStr (flag 3 ⟨"synthetic",.main,[1,2,3]⟩)),
   ("F06:duplicate", "flag", "true", reprStr (flag 3 ⟨"synthetic",.main,[1,2,2]⟩)),
   ("F06:missing", "flag", "true", reprStr (flag 3 ⟨"synthetic",.main,[1,3]⟩)),
   ("F08:compatible", "clean", "noFlag", reprStr (Normative.f08 .same .excluded .obligatory .obligatory)),
   ("F08:contradiction", "flag", "candidate", reprStr (Normative.f08 .same .excluded .obligatory .forbidden)),
   ("F08:unknown_context", "unknown", "unknown", reprStr (Normative.f08 .unknown .excluded .obligatory .forbidden)),
   ("F09:concurrent", "clean", "noFlag", reprStr (Normative.f09 .same .excluded 1 2 .exclusive .concurrent)),
   ("F09:exclusive", "flag", "candidate", reprStr (Normative.f09 .same .excluded 1 2 .exclusive .exclusive)),
   ("F09:exception", "clean", "exceptionProtected", reprStr (Normative.f09 .same .applies 1 2 .exclusive .exclusive)),
   ("F09:unknown_context", "unknown", "unknown", reprStr (Normative.f09 .unknown .excluded 1 2 .exclusive .exclusive)),
   ("F11:no_conflict", "clean", "noConflict", reprStr (Priority.compare true true false .constitution .organic)),
   ("F11:rank_conflict", "flag", "leftPriority", reprStr (Priority.compare true true true .constitution .organic)),
   ("F11:unreviewed", "unknown", "unknown", reprStr (Priority.compare true false true .constitution .organic)),
   ("F12:found", "clean", "instrumentFound", reprStr (Complement.audit .yes .yes .yes .yes .unknown)),
   ("F12:omission", "flag", "omissionCandidate", reprStr (Complement.audit .yes .yes .yes .no .unknown)),
   ("F12:incomplete", "unknown", "unknown", reprStr (Complement.audit .yes .yes .unknown .no .unknown)),
   ("F13:individual", "clean", "passed", reprStr (VoteIdentity.audit true true true [1,2] [[1],[2]])),
   ("F13:block", "flag", "failed", reprStr (VoteIdentity.audit true true true [1,2] [[1,2]])),
   ("F13:duplicate", "unknown", "unknown", reprStr (VoteIdentity.audit true true true [1,2] [[1],[1]])),
   ("F14:same_rule", "clean", "noPattern", reprStr (Precedent.audit .holding .holding true (some false))),
   ("F14:opposed", "flag", "candidate", reprStr (Precedent.audit .holding .holding true (some true))),
   ("F14:dissent", "clean", "nonHolding", reprStr (Precedent.audit .holding .dissent true (some true))),
   ("F14:unreviewed", "unknown", "unknown", reprStr (Precedent.audit .holding .holding false (some true))),
   ("F15:unchanged", "clean", "false", reprStr (ReferenceImpact.needsReview [] ⟨⟨.transition,20⟩,⟨.main,179⟩⟩)),
   ("F15:target_change", "flag", "true", reprStr (ReferenceImpact.needsReview [⟨.main,179⟩] ⟨⟨.transition,20⟩,⟨.main,179⟩⟩)),
   ("F15:both_change", "clean", "false", reprStr (ReferenceImpact.needsReview [⟨.main,179⟩,⟨.transition,20⟩] ⟨⟨.transition,20⟩,⟨.main,179⟩⟩)),
   ("F16:reachable", "clean", "false", reprStr (Votes.impossible .twoThirds 138 92)),
   ("F16:unreachable", "flag", "true", reprStr (Votes.impossible .twoThirds 138 91)),
   ("F17:stable", "clean", "unchanged", reprStr (Preventive.audit true (some 70) (some 70) (some 137))),
   ("F17:changed", "flag", "newlyAccepted", reprStr (Preventive.audit true (some 92) (some 70) (some 137))),
   ("F17:unreviewed", "unknown", "unknown", reprStr (Preventive.audit false (some 92) (some 70) (some 137)))]

end ConstitutionEC.MutationBenchmark

#eval do
  for (id, label, expected, observed) in ConstitutionEC.MutationBenchmark.cases do
    IO.println (String.intercalate "|" [id,label,expected,observed])
