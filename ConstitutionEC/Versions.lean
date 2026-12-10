import ConstitutionEC.Temporal

namespace ConstitutionEC.Versions

/-- Bounds are evidence coverage, not presumed dates of validity.
Dates are ordered labels YYYYMMDD, not calendar arithmetic. -/
structure Window where
  first : Nat
  last : Nat
  known : Nat

def query (w : Window) (d k : Nat) (v : α) : Option α :=
  if w.first ≤ d ∧ d ≤ w.last ∧ w.known ≤ k then some v else none

theorem query_iff (w : Window) (d k : Nat) (v : α) :
    query w d k v = some v ↔ w.first ≤ d ∧ d ≤ w.last ∧ w.known ≤ k := by
  unfold query
  split <;> simp_all

theorem not_yet_known (w : Window) (d k : Nat) (v : α)
    (h : k < w.known) : query w d k v = none := by
  unfold query
  split
  · rename_i hc
    omega
  · rfl

theorem outside_window (w : Window) (d k : Nat) (v : α)
    (h : d < w.first ∨ w.last < d) : query w d k v = none := by
  unfold query
  split
  · rename_i hc
    omega
  · rfl

inductive Observation (α : Type) where
  | unknown
  | single (value : α)
  | conflict
  deriving DecidableEq

def merge [DecidableEq α] (a b : Option α) : Observation α :=
  match a, b with
  | none, none => .unknown
  | some x, none => .single x
  | none, some y => .single y
  | some x, some y => if x = y then .single x else .conflict

theorem conflict_iff [DecidableEq α] (a b : Option α) :
    merge a b = .conflict ↔ ∃ x y, a = some x ∧ b = some y ∧ x ≠ y := by
  cases a <;> cases b <;> simp [merge]

theorem merge_unknown [DecidableEq α] :
    merge (none : Option α) none = .unknown := rfl

theorem merge_one [DecidableEq α] (v : α) :
    merge (some v) none = .single v := rfl

theorem merge_comm [DecidableEq α] (a b : Option α) :
    merge a b = merge b a := by
  cases a <;> cases b <;> simp [merge]
  rename_i x y
  by_cases h : x = y
  · subst y; simp
  · simp [h, Ne.symm h]

/-- Original commencement clause of the 2015 amendments to arts. 114/144,
not a reconstruction of their later repeal or applicability. -/
def deferred2015 : Temporal.Event := ⟨20151221, some 20170524⟩

theorem deferred_2015_boundary :
    Temporal.commenced deferred2015 20170523 = some false ∧
    Temporal.commenced deferred2015 20170524 = some true := by decide +kernel

/-- Printed publication and commencement clause, RO 377. -/
def road2021 : Temporal.Event := ⟨20210125, some 20210125⟩

theorem road_2021_boundary :
    Temporal.commenced road2021 20210124 = some false ∧
    Temporal.commenced road2021 20210125 = some true := by decide +kernel

/-- Expressly listed invalidated articles of CJ resolution 006-2025,
decision 12-25-IN/25. Absence from this list does not establish validity. -/
def invalidatedCJ : List Nat := [1, 3, 4, 5, 6, 7]

theorem cj_scope :
    1 ∈ invalidatedCJ ∧ 3 ∈ invalidatedCJ ∧ 4 ∈ invalidatedCJ ∧
    5 ∈ invalidatedCJ ∧ 6 ∈ invalidatedCJ ∧ 7 ∈ invalidatedCJ ∧
    2 ∉ invalidatedCJ := by decide +kernel

theorem knowledge_example :
    query ⟨20210125, 20210125, 20261210⟩ 20210125 20261209 272 = none ∧
    query ⟨20210125, 20210125, 20261210⟩ 20210125 20261210 272 = some 272 := by
  decide +kernel

end ConstitutionEC.Versions
