import ConstitutionEC.DeadlineSet
import ConstitutionEC.ReferenceTime
import ConstitutionEC.Art138Application

namespace ConstitutionEC.CaseAudit

/-- The extremal lower endpoint is a constructive witness if no upper bound excludes it.
The two scans are linear in the number of windows, ignoring arithmetic bit cost. -/
def fastConflict (ws : List Deadlines.Window) : Bool :=
  let lower := DeadlineSet.maxLower ws
  ws.any (fun w => decide (w.upper < lower))

theorem fast_iff (ws : List Deadlines.Window) :
    fastConflict ws = true ↔ ¬ DeadlineSet.jointlyFeasible ws := by
  classical
  simp only [fastConflict, List.any_eq_true, decide_eq_true_eq]
  constructor
  · rintro ⟨w, hw, hlt⟩ ⟨t, ht⟩
    have hl := (DeadlineSet.maxLower_le_iff ws t).mpr (fun a ha => (ht a ha).1)
    have hu := (ht w hw).2
    omega
  · intro h
    exact Classical.byContradiction (fun hn => h ⟨DeadlineSet.maxLower ws,
      fun w hw => ⟨(DeadlineSet.maxLower_le_iff ws (DeadlineSet.maxLower ws)).mp
        (Nat.le_refl _) w hw,
        Nat.le_of_not_gt (fun hb => hn ⟨w, hw, hb⟩)⟩⟩)

theorem fast_equals_pairwise (ws : List Deadlines.Window) :
    fastConflict ws = DeadlineSet.hasConflict ws := by
  have h : fastConflict ws = true ↔ DeadlineSet.hasConflict ws = true :=
    (fast_iff ws).trans (DeadlineSet.conflict_iff ws).symm
  cases h₁ : fastConflict ws <;> cases h₂ : DeadlineSet.hasConflict ws <;>
    simp_all

/-- The reported threshold pair is sufficient for a numerical divergence;
not a finding of invalid law. No assumption about the full membership is needed. -/
theorem recorded_vote_gap :
    70 ≤ Art138Application.yesVotes ∧ Art138Application.yesVotes < 92 := by
  decide +kernel

/-- The date difference is a normalized calendar-day observation only.
A legal deadline computation, including the precise start and exceptions,
is not established by this certificate. -/
theorem elapsed_observation :
    Art138Application.voted - Art138Application.received = 20 ∧
    Art138Application.voted - Art138Application.received ≤ 30 := by
  decide +kernel

/-- There are not two established comparable legal obligations in this case. -/
theorem deadline_unresolved :
    Deadlines.classify false (some ⟨0,30⟩) none = .unknown := by
  decide +kernel

/-- RT20 refers to article 179, but the relevant historical boundaries
and exceptions have not been reconstructed. -/
theorem rt20_unresolved :
    ReferenceTime.f02 true ⟨20110713,20110713⟩ 20110713 none .unresolved = .unknown ∧
    ReferenceTime.f03 true ⟨20110713,20110713⟩ 20110713 none .unresolved = .unknown := by
  decide +kernel

end ConstitutionEC.CaseAudit
