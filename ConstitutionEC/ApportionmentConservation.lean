import ConstitutionEC.Apportionment2009

namespace ConstitutionEC.ApportionmentConservation

open Apportionment2009

/-- Projection of a preferred rural seat count onto the feasible interval.
This is a mathematical comparison policy, not a historical CNE rule. -/
def clamp (n x : Nat) : Nat := min (n-1) (max 1 x)

def balanced (n x : Nat) : Nat × Nat :=
  (n-clamp n x, clamp n x)

def distance (a b : Nat) : Nat := a-b + (b-a)

theorem clamp_bounds (n x : Nat) (h : 2 ≤ n) :
    1 ≤ clamp n x ∧ clamp n x ≤ n-1 := by
  unfold clamp
  omega

theorem clamp_identity (n x : Nat) (h1 : 1 ≤ x) (h2 : x ≤ n-1) :
    clamp n x = x := by
  unfold clamp
  rw [Nat.max_eq_right h1, Nat.min_eq_right h2]

theorem balanced_valid (n x : Nat) (h : 2 ≤ n) :
    1 ≤ (balanced n x).1 ∧ 1 ≤ (balanced n x).2 ∧
    (balanced n x).1 + (balanced n x).2 = n := by
  have hb := clamp_bounds n x h
  unfold balanced
  omega

theorem preserves_agreement (n a b : Nat) (ha : 1 ≤ a) (hb : 1 ≤ b)
    (h : a+b=n) : balanced n b = (a,b) := by
  have hc := clamp_identity n b hb (by omega)
  unfold balanced
  rw [hc]
  have hs : n-b=a := by omega
  rw [hs]

theorem nearest_feasible_unique (n x y : Nat) (_h : 2 ≤ n)
    (hy : 1 ≤ y) (hy' : y ≤ n-1) :
    distance (clamp n x) x ≤ distance y x ∧
    (distance (clamp n x) x = distance y x → clamp n x = y) := by
  unfold clamp distance
  omega

theorem independent_incompatible (n u r : Nat) (hn : 0<n) (hr : 0<r)
    (h : 2*(n*r) < u+r) (b c : Bool) :
    ¬ ∃ a d : Nat, (a,d) = independent n u r b c ∧ a+d=n := by
  rw [small_rural_excess n u r hn hr h b c]
  intro he
  obtain ⟨a,d,heq,hs⟩ := he
  cases heq
  omega

theorem small_rural_balanced (n u r : Nat) (hn : 2 ≤ n)
    (hr : 0<r) (h : 2*(n*r) < u+r) (b c : Bool) :
    balanced n (independent n u r b c).2 = (n-1,1) := by
  rw [small_rural_excess n u r (by omega) hr h b c]
  have hc : clamp n 1 = 1 := clamp_identity n 1 (by decide) (by omega)
  unfold balanced
  rw [hc]

/-- Census-based scenarios; the historic electoral boundary is not assumed. -/
theorem guayaquil_scenarios :
    (∀ b c : Bool, independent 15 1985379 54410 b c = (15,1)) ∧
    (∀ b c : Bool, independent 15 1994518 45271 b c = (15,1)) ∧
    balanced 15 1 = (14,1) := by decide +kernel

theorem machala_sensitivity :
    independent 13 204578 13118 true true = (12,1) ∧
    independent 13 213850 3846 true true = (13,1) := by decide +kernel

end ConstitutionEC.ApportionmentConservation
