import ConstitutionEC.VoteIdentity
import ConstitutionEC.Preventive
import ConstitutionEC.Suspension

namespace ConstitutionEC.PreventiveProcedure

open ReformProcedure

structure Tally where
  yes : Nat
  no : Nat
  blank : Nat
  abstain : Nat
  registered : Nat
  deriving DecidableEq, Repr

def consistent (t : Tally) (members : Nat) : Bool :=
  decide (0 < members ∧ t.registered ≤ members ∧
    t.yes + t.no + t.blank + t.abstain = t.registered)

inductive Rule where
  | twoThirds | strictMajority | roundedHalfPlusOne
  deriving DecidableEq, Repr

def minimum (r : Rule) (n : Nat) : Nat :=
  match r with
  | .twoThirds => Votes.minimum .twoThirds n
  | .strictMajority => Votes.minimum .strictMajority n
  | .roundedHalfPlusOne => Art138Application.roundedHalfPlusOne n

def vote (reviewed : Bool) (r : Rule) (members : Option Nat) (t : Tally) : Gate :=
  if !reviewed then .unknown else
    match members with
    | none => .unknown
    | some n =>
      if !consistent t n then .unknown
      else if minimum r n ≤ t.yes then .passed else .failed

theorem no_review (r : Rule) (n : Option Nat) (t : Tally) :
    vote false r n t = .unknown := rfl

theorem bad_count (r : Rule) (n : Nat) (t : Tally) (h : consistent t n = false) :
    vote true r (some n) t = .unknown := by simp [vote,h]

theorem vote_pass_iff (r : Rule) (n : Nat) (t : Tally) :
    vote true r (some n) t = .passed ↔ consistent t n = true ∧ minimum r n ≤ t.yes := by
  cases h : consistent t n <;> simp [vote,h]

inductive Sensitivity where
  | unresolved | allPass | allFail | mixed
  deriving DecidableEq, Repr

/-- Conditional scenario set, not a decision on which scenario is law.
An empty or incomplete set cannot establish a robust result. -/
def sensitivity (complete : Bool) (xs : List Gate) : Sensitivity :=
  if !complete || xs.isEmpty || xs.any (· == .unknown) then .unresolved
  else if xs.all (· == .passed) then .allPass
  else if xs.all (· == .failed) then .allFail
  else .mixed

theorem incomplete (xs : List Gate) :
    sensitivity false xs = .unresolved := rfl

theorem empty (b : Bool) : sensitivity b [] = .unresolved := by cases b <;> rfl

theorem unknown_member (xs : List Gate) (h : .unknown ∈ xs) :
    sensitivity true xs = .unresolved := by
  have ha : xs.any (· == Gate.unknown) = true := by
    exact List.any_eq_true.mpr ⟨.unknown,h,by decide⟩
  simp [sensitivity,ha]

/-- The overall gate retains independent qualification and timing premises. -/
def integrated (qualification timing identity voteResult : Gate) : Gate :=
  combine [qualification,timing,identity,voteResult]

theorem pass_iff (q t i v : Gate) :
    integrated q t i v = .passed ↔
      q = .passed ∧ t = .passed ∧ i = .passed ∧ v = .passed := by
  cases q <;> cases t <;> cases i <;> cases v <;> decide

def amendmentTally : Tally := ⟨94,36,0,0,130⟩
def ratificationTally : Tally := ⟨76,29,0,16,121⟩

theorem observed_votes :
    sensitivity true ([137,138].map (fun n => vote true .twoThirds (some n) amendmentTally)) = .allPass ∧
    sensitivity true ([.twoThirds,.strictMajority,.roundedHalfPlusOne].map
      (fun r => vote true r (some 137) ratificationTally)) = .mixed ∧
    vote true .twoThirds none amendmentTally = .unknown ∧
    integrated .unknown .unknown .passed .unknown = .unknown := by decide +kernel

theorem observed_suspension :
    sensitivity true ([false,true].map (fun b => intervalGate true
      (Suspension.elapsed 0 197 381 576 (some b)) 366 (some 395))) = .mixed ∧
    intervalGate true (Suspension.elapsed 0 197 381 576 none) 366 (some 395) = .unknown := by
  decide +kernel

end ConstitutionEC.PreventiveProcedure
