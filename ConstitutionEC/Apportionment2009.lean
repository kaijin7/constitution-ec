import ConstitutionEC.ElectoralTransition

namespace ConstitutionEC.Apportionment2009

/-- Integer numerators of population quotas, common positive denominator p.
The Boolean selects a hypothetical tie-up or tie-down convention. -/
def nearest (p x : Nat) (up : Bool) : Nat :=
  if up then (2*x+p)/(2*p) else (2*x+p-1)/(2*p)

def minimumOne (p x : Nat) (up : Bool) : Nat := max 1 (nearest p x up)

def independent (n u r : Nat) (urbanUp ruralUp : Bool) : Nat × Nat :=
  (minimumOne (u+r) (n*u) urbanUp, minimumOne (u+r) (n*r) ruralUp)

/-- Below half a seat the nearest integer is zero, regardless of tie handling. -/
theorem strictly_small_zero (p x : Nat) (h : 2*x < p) (up : Bool) :
    nearest p x up = 0 := by
  cases up <;> simp only [nearest, Bool.false_eq_true, ite_false, ite_true]
  all_goals apply Nat.div_eq_of_lt <;> omega

/-- Complementary quota strictly within half of the total rounds to the total. -/
theorem complement_rounds_total (n p x y : Nat)
    (h : 2*x < p) (hs : x+y=n*p) (up : Bool) :
    nearest p y up = n := by
  have hp : 0 < 2*p := by omega
  have hm : n*(2*p) = 2*(n*p) := by
    rw [Nat.mul_comm 2 p, ← Nat.mul_assoc, Nat.mul_comm (n*p) 2]
  cases up <;> simp only [nearest, Bool.false_eq_true, ite_false, ite_true]
  all_goals rw [Nat.div_eq_iff hp, hm] <;> omega

/-- Under independent nearest rounding, a positive quota below half a seat
and the one-seat minimum cause a one-seat excess for every tie convention.
No historical population, legal interpretation, or official allocation is asserted. -/
theorem small_rural_excess (n u r : Nat) (hn : 0<n) (_hr : 0<r)
    (h : 2*(n*r) < u+r) (urbanUp ruralUp : Bool) :
    independent n u r urbanUp ruralUp = (n,1) := by
  have hs : n*r+n*u=n*(u+r) := by rw [Nat.mul_add, Nat.add_comm (n*r)]
  have hz := strictly_small_zero (u+r) (n*r) h ruralUp
  have hy := complement_rounds_total n (u+r) (n*r) (n*u) h hs urbanUp
  unfold independent minimumOne
  rw [hz, hy, Nat.max_eq_right (by omega : 1≤n)]
  rfl

theorem excess_total (n u r : Nat) (hn : 0<n) (_hr : 0<r)
    (h : 2*(n*r) < u+r) (b c : Bool) :
    (independent n u r b c).1 + (independent n u r b c).2 = n+1 := by
  rw [small_rural_excess n u r hn _hr h b c]

/-- Countermodel inputs, not observed cantons. -/
theorem witnesses :
    independent 5 99 1 true true = (5,1) ∧
    independent 5 99 1 false false = (5,1) ∧
    independent 5 50 50 true true = (3,3) ∧
    independent 5 50 50 false false = (2,2) ∧
    independent 5 80 20 true true = (4,1) := by decide +kernel

end ConstitutionEC.Apportionment2009
