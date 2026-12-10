import ConstitutionEC.Deadlines

namespace ConstitutionEC.DeadlineSet

open Deadlines

/-- Maximum of lower bounds; the empty set is satisfied at time zero. -/
def maxLower : List Window → Nat
  | [] => 0
  | w :: ws => max w.lower (maxLower ws)

theorem maxLower_le_iff (ws : List Window) (t : Nat) :
    maxLower ws ≤ t ↔ ∀ w ∈ ws, w.lower ≤ t := by
  induction ws with
  | nil => simp [maxLower]
  | cons w ws ih =>
    simp [maxLower, Nat.max_le, ih]

def jointlyFeasible (ws : List Window) : Prop :=
  ∃ t : Nat, ∀ w ∈ ws, w.lower ≤ t ∧ t ≤ w.upper

/-- Include self-pairs: an inconsistent individual interval is also detected.
This applies only after the legal context and time axis have been normalized. -/
theorem pairwise_iff (ws : List Window) :
    jointlyFeasible ws ↔ ∀ a ∈ ws, ∀ b ∈ ws, feasible a b := by
  constructor
  · rintro ⟨t, ht⟩ a ha b hb
    obtain ⟨al, au⟩ := ht a ha
    obtain ⟨bl, bu⟩ := ht b hb
    exact ⟨t, al, au, bl, bu⟩
  · intro h
    refine ⟨maxLower ws, ?_⟩
    intro w hw
    constructor
    · exact (maxLower_le_iff ws (maxLower ws)).mp (Nat.le_refl _) w hw
    · apply (maxLower_le_iff ws w.upper).mpr
      intro a ha
      obtain ⟨t, al, _, _, wu⟩ := h a ha w hw
      omega

def hasConflict (ws : List Window) : Bool :=
  ws.any (fun a => ws.any (fun b => incompatible a b))

theorem conflict_iff (ws : List Window) :
    hasConflict ws = true ↔ ¬ jointlyFeasible ws := by
  classical
  simp only [hasConflict, List.any_eq_true, incompatible_iff, pairwise_iff]
  constructor
  · rintro ⟨a, ha, b, hb, hbad⟩ hall
    exact hbad (hall a ha b hb)
  · intro h
    exact Classical.byContradiction (fun hn =>
      h (fun a ha b hb => Classical.byContradiction (fun hbad =>
        hn ⟨a, ha, b, hb, hbad⟩)))

/-- No conflict is asserted unless comparability of all windows is established. -/
def classify (comparable : Bool) (ws : Option (List Window)) : Result :=
  match comparable, ws with
  | true, some xs => if hasConflict xs then .conflict else .compatible
  | _, _ => .unknown

theorem guarded_conflict (c : Bool) (ws : Option (List Window)) :
    classify c ws = .conflict ↔
      c = true ∧ ∃ xs, ws = some xs ∧ ¬ jointlyFeasible xs := by
  cases c <;> cases ws <;> simp [classify, ← conflict_iff]

theorem synthetic :
    classify true (some [⟨0,30⟩, ⟨20,50⟩, ⟨40,60⟩]) = .conflict ∧
    classify true (some [⟨0,30⟩, ⟨20,50⟩, ⟨30,60⟩]) = .compatible ∧
    classify true (some [⟨10,9⟩]) = .conflict ∧
    classify false (some [⟨0,30⟩, ⟨40,60⟩]) = .unknown := by
  decide +kernel

end ConstitutionEC.DeadlineSet
