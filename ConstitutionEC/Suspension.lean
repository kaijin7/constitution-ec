namespace ConstitutionEC.Suspension

/-- An ordered pause wholly contained in a normalized time interval. -/
def active (start stop resume finish : Nat) : Nat :=
  (stop - start) + (finish - resume)

theorem active_eq (start stop resume finish : Nat)
    (h1 : start ≤ stop) (h2 : stop ≤ resume) (h3 : resume ≤ finish) :
    active start stop resume finish = finish - start - (resume - stop) := by
  unfold active
  omega

theorem active_le (start stop resume finish : Nat)
    (h1 : start ≤ stop) (h2 : stop ≤ resume) (h3 : resume ≤ finish) :
    active start stop resume finish ≤ finish - start := by
  rw [active_eq start stop resume finish h1 h2 h3]
  omega

/-- Authority and applicability of the suspension are externally established.
An unresolved premise must not be treated as absence of a suspension. -/
def elapsed (start stop resume finish : Nat) (allowed : Option Bool) : Option Nat :=
  if start ≤ stop ∧ stop ≤ resume ∧ resume ≤ finish then
    allowed.map (fun yes => if yes then active start stop resume finish else finish - start)
  else none

theorem unknown_authority (s p r f : Nat) :
    elapsed s p r f none = none := by
  unfold elapsed
  split <;> rfl

theorem invalid_order (s p r f : Nat)
    (h : ¬ (s ≤ p ∧ p ≤ r ∧ r ≤ f)) (a : Option Bool) :
    elapsed s p r f a = none := by simp [elapsed, h]

/-- Acta 930, printed pp. 29,31,34-35: day offsets from 2022-11-01.
The interpretation of the legal suspension is not certified by this arithmetic. -/
theorem observed_scenarios :
    elapsed 0 197 381 576 (some false) = some 576 ∧
    elapsed 0 197 381 576 (some true) = some 392 ∧
    elapsed 0 197 381 576 none = none := by decide +kernel

/-- Conditional anniversary window: 365 days followed by 30 days.
Not a general rule that every legal year equals 365 days. -/
theorem observed_window :
    576 > (395 : Nat) ∧ 366 ≤ active 0 197 381 576 ∧
    active 0 197 381 576 ≤ 395 ∧ 576 < (578 : Nat) := by decide +kernel

end ConstitutionEC.Suspension
