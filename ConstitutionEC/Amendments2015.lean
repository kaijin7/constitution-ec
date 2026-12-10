namespace ConstitutionEC.Amendments2015

/-- Distinguishes the articles of the 2015 instrument from constitutional IDs.
The reported dates depend on the documentary premises recorded in research. -/
inductive Route where
  | referendum
  | court
  deriving DecidableEq, Repr

def route (article : Nat) : Option Route :=
  if 1 ≤ article ∧ article ≤ 15 then
    some (if article = 2 ∨ article = 4 then .referendum else .court)
  else none

theorem referendum_iff (article : Nat) :
    route article = some .referendum ↔ article = 2 ∨ article = 4 := by
  unfold route
  split
  · split <;> simp_all
  · rename_i h
    simp
    omega

theorem court_iff (article : Nat) :
    route article = some .court ↔
      1 ≤ article ∧ article ≤ 15 ∧ article ≠ 2 ∧ article ≠ 4 := by
  unfold route
  split
  · split <;> simp_all <;> omega
  · rename_i h
    simp_all <;> omega

theorem outside_unknown (article : Nat) (h : article = 0 ∨ 15 < article) :
    route article = none := by
  unfold route
  split
  · rename_i h'
    omega
  · rfl

def reportedEnd (article : Nat) (notification : Option Nat) : Option Nat :=
  match route article with
  | some .referendum => some 20180214
  | some .court => notification
  | none => none

theorem exceptions_independent (notification : Option Nat) :
    reportedEnd 2 notification = some 20180214 ∧
    reportedEnd 4 notification = some 20180214 := by
  simp [reportedEnd, route]

theorem unknown_notification (article : Nat) (h : route article = some .court) :
    reportedEnd article none = none := by simp [reportedEnd, h]

theorem court_reported_date (article : Nat) (h : route article = some .court)
    (notification : Nat) :
    reportedEnd article (some notification) = some notification := by
  simp [reportedEnd, h]

/-- Conditional chronology, not a declaration of validity or application.
The notification date is corroborated by the ministerial agreement,
not yet checked against the original notification. -/
theorem conditional_two_routes :
    reportedEnd 2 (some 20180802) = some 20180214 ∧
    reportedEnd 8 (some 20180802) = some 20180802 ∧
    20180214 < (20180802 : Nat) ∧ 20180802 < (20190430 : Nat) := by
  decide +kernel

end ConstitutionEC.Amendments2015
