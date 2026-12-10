import ConstitutionEC.Complement
import ConstitutionEC.ReformProcedure

namespace ConstitutionEC.Mandate2018

open ReformProcedure

/-- Whether the adopted response was timely, under externally reviewed dates
and scope. A located instrument is not necessarily the first response. -/
def timing (reviewed : Bool) (due adopted : Option Nat) : Gate :=
  if !reviewed then .unknown
  else match due, adopted with
  | some d, some a => if a ≤ d then .passed else .failed
  | _, _ => .unknown

theorem late_iff (r : Bool) (d a : Option Nat) :
    timing r d a = .failed ↔
      r = true ∧ ∃ x y, d = some x ∧ a = some y ∧ x < y := by
  cases r <;> cases d <;> cases a <;> simp [timing]

theorem unreviewed_timing (d a : Option Nat) :
    timing false d a = .unknown := rfl

/-- Each group is one final vote over identified proposed articles.
A reliable group of two or more identifies a block; a pass needs the
complete final-vote projection. Retries and procedural motions are excluded. -/
def grouping (applicable reliable complete : Bool) (sizes : List Nat) : Gate :=
  if !applicable || !reliable then .unknown
  else if sizes.any (fun n => decide (1 < n)) then .failed
  else if complete && !sizes.isEmpty && sizes.all (fun n => n == 1)
    then .passed else .unknown

theorem block_iff (a r c : Bool) (xs : List Nat) :
    grouping a r c xs = .failed ↔
      a = true ∧ r = true ∧ ∃ n ∈ xs, 1 < n := by
  cases a <;> cases r <;> simp [grouping]
  split <;> simp_all
  all_goals split <;> simp_all

theorem incomplete_no_pass (a r : Bool) (xs : List Nat) :
    grouping a r false xs ≠ .passed := by
  cases a <;> cases r <;> simp [grouping]
  split <;> simp_all

theorem grouping_controls :
    grouping true true true [1,1,1] = .passed ∧
    grouping true true true [1,2] = .failed ∧
    grouping true true true [] = .unknown ∧
    grouping true true true [0] = .unknown ∧
    grouping true false true [15] = .unknown := by decide +kernel

/-- Court's reported 2015 vote is a retrospective benchmark, not an
application of the 2020 law to 2015. The 2024 motion concerns one article. -/
theorem documentary_controls :
    grouping true true true [15] = .failed ∧
    grouping true true true [1] = .passed ∧
    Complement.audit .yes .unknown .unknown .yes .unknown = .instrumentFound ∧
    timing false (some 20190802) (some 20201005) = .unknown ∧
    timing true (some 20190802) (some 20201005) = .failed := by
  decide +kernel

end ConstitutionEC.Mandate2018
