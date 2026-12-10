namespace ConstitutionEC.VersionSelection

/-- A reviewed finite evidence interval, not a presumed open-ended validity.
Start inclusive, end exclusive. Dates are ordered labels, not arithmetic. -/
structure Span where
  version : Nat
  first : Nat
  lastExclusive : Nat
  known : Nat
  reviewed : Bool
  deriving DecidableEq, Repr

def usable (s : Span) (asOf : Nat) : Bool :=
  s.reviewed && decide (s.first < s.lastExclusive ∧ s.known ≤ asOf)

def contains (s : Span) (date : Nat) : Bool :=
  decide (s.first ≤ date ∧ date < s.lastExclusive)

inductive Selection where
  | unknown
  | noneInReviewedSet
  | unique (version : Nat)
  | overlap
  deriving DecidableEq, Repr

/-- Complete means all relevant versions for this particular target and date
have been reviewed. It is supplied externally, never inferred from a ledger.
Duplicate active records are conservatively treated as overlap. -/
def select (complete : Bool) (spans : List Span) (date asOf : Nat) : Selection :=
  if !complete || !(spans.all (fun s => usable s asOf)) then .unknown
  else match spans.filter (fun s => contains s date) with
    | [] => .noneInReviewedSet
    | [s] => .unique s.version
    | _ => .overlap

theorem no_coverage (xs : List Span) (d k : Nat) :
    select false xs d k = .unknown := rfl

theorem usable_iff (s : Span) (k : Nat) :
    usable s k = true ↔ s.reviewed = true ∧ s.first < s.lastExclusive ∧ s.known ≤ k := by
  simp [usable]

theorem contains_iff (s : Span) (d : Nat) :
    contains s d = true ↔ s.first ≤ d ∧ d < s.lastExclusive := by simp [contains]

theorem unreviewed_unknown (xs : List Span) (d k : Nat) (s : Span)
    (h : s ∈ xs) (bad : usable s k = false) :
    select true xs d k = .unknown := by
  have ha : xs.all (fun t => usable t k) = false := by
    cases e : xs.all (fun t => usable t k)
    · rfl
    · have hs := (List.all_eq_true.mp e) s h
      simp_all
  simp [select,ha]

theorem unique_requires_review (xs : List Span) (d k v : Nat)
    (h : select true xs d k = .unique v) :
    ∀ s ∈ xs, usable s k = true := by
  intro s hs
  cases e : usable s k
  · rw [unreviewed_unknown xs d k s hs e] at h
    contradiction
  · rfl

/-- Synthetic adjacent periods: boundary belongs only to successor. -/
theorem adjacent_periods :
    select true [⟨1,10,20,5,true⟩,⟨2,20,30,5,true⟩] 19 5 = .unique 1 ∧
    select true [⟨1,10,20,5,true⟩,⟨2,20,30,5,true⟩] 20 5 = .unique 2 ∧
    select true [⟨1,10,20,5,true⟩,⟨2,20,30,5,true⟩] 30 5 = .noneInReviewedSet := by
  decide +kernel

theorem conflicting_and_unknown :
    select true [⟨1,10,25,5,true⟩,⟨2,20,30,5,true⟩] 20 5 = .overlap ∧
    select true [⟨1,10,20,6,true⟩] 15 5 = .unknown ∧
    select true [⟨1,20,10,5,true⟩] 15 5 = .unknown ∧
    select true [⟨1,10,20,5,false⟩] 15 5 = .unknown := by decide +kernel

end ConstitutionEC.VersionSelection
