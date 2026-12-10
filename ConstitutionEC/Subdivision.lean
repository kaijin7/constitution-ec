import ConstitutionEC.Structure

namespace ConstitutionEC.Subdivision

/-- Root scope and typed path; paragraph and numbered item are distinct.
Paths are supplied by an edition-specific review, not inferred from typography. -/
inductive Part where
  | paragraph (n : Nat)
  | numeral (n : Nat)
  | literal (n : Nat)
  deriving DecidableEq, Repr

structure Target where
  scope : Scope
  article : Nat
  path : List Part
  deriving DecidableEq, Repr

inductive Status where
  | unknown
  | observed
  | confirmed
  | absent
  deriving DecidableEq, Repr

structure Edition where
  source : String
  candidates : List Target
  reviewed : List Target
  completeNumerals : List (Scope × Nat)

/-- Negative evidence is permitted only for reviewed complete top-level
numeral lists, never for nested paths or another edition. -/
def complete (e : Edition) (t : Target) : Bool :=
  match t.path with
  | [.numeral n] => decide (0 < n ∧ (t.scope,t.article) ∈ e.completeNumerals)
  | _ => false

def classify (e : Edition) (source : String) (t : Target) : Status :=
  if source ≠ e.source then .unknown
  else if t ∈ e.reviewed then .confirmed
  else if t ∈ e.candidates then .observed
  else if complete e t then .absent
  else .unknown

theorem absent_iff (e : Edition) (s : String) (t : Target) :
    classify e s t = .absent ↔ s = e.source ∧ t ∉ e.reviewed ∧
      t ∉ e.candidates ∧ complete e t = true := by
  unfold classify
  split <;> simp_all
  split <;> simp_all
  split <;> simp_all

theorem confirmed_iff (e : Edition) (s : String) (t : Target) :
    classify e s t = .confirmed ↔ s = e.source ∧ t ∈ e.reviewed := by
  by_cases h : s = e.source
  · by_cases r : t ∈ e.reviewed
    · simp [classify,h,r]
    · by_cases c : t ∈ e.candidates
      · simp [classify,h,r,c]
      · cases hc : complete e t <;> simp [classify,h,r,c,hc]
  · simp [classify,h]

theorem wrong_edition (e : Edition) (s : String) (t : Target)
    (h : s ≠ e.source) : classify e s t = .unknown := by simp [classify,h]

theorem nested_not_absent (e : Edition) (s : String) (a : Scope) (n : Nat)
    (p q : Part) (tail : List Part) :
    classify e s ⟨a,n,p::q::tail⟩ ≠ .absent := by
  simp [absent_iff,complete]

theorem paragraph_not_numeral (s : Scope) (a n : Nat) :
    (Target.mk s a [.paragraph n]) ≠ Target.mk s a [.numeral n] := by
  simp

def numerals (a count : Nat) : List Target :=
  (List.range' 1 count).map (fun n => ⟨.main,a,[.numeral n]⟩)

/-- RO449 printed pp.9-10,28-29,37-38,71-72. Only top-level numerals. -/
def original : Edition :=
  ⟨"ro449", [], numerals 120 13 ++ numerals 436 10 ++ numerals 441 2 ++
    numerals 11 9 ++ numerals 180 3 ++ numerals 181 5,
    [(.main,11),(.main,120),(.main,179),(.main,180),(.main,181),(.main,436),(.main,441)]⟩

theorem original_council :
    classify original "ro449" ⟨.main,179,[.numeral 1]⟩ = .absent ∧
    classify original "ro449" ⟨.main,179,[.paragraph 1]⟩ = .unknown ∧
    classify original "ro449" ⟨.main,180,[.numeral 3]⟩ = .confirmed ∧
    classify original "ro449" ⟨.main,181,[.numeral 5]⟩ = .confirmed ∧
    classify original "ro490" ⟨.main,181,[.numeral 5]⟩ = .unknown := by
  decide +kernel

theorem original_pilot :
    classify original "ro449" ⟨.main,120,[.numeral 6]⟩ = .confirmed ∧
    classify original "ro449" ⟨.main,436,[.numeral 1]⟩ = .confirmed ∧
    classify original "ro449" ⟨.main,436,[.numeral 6]⟩ = .confirmed ∧
    classify original "ro449" ⟨.main,441,[.numeral 3]⟩ = .absent ∧
    classify original "presidencia" ⟨.main,441,[.numeral 3]⟩ = .unknown ∧
    classify original "ro449" ⟨.transition,441,[.numeral 3]⟩ = .unknown := by
  decide +kernel

end ConstitutionEC.Subdivision
