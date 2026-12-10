import ConstitutionEC.Votes

namespace ConstitutionEC.Art138Application

/-- The LOFL article 8 (RO 326, p. 8) interpretation: ceil(n/2 + 1).
This is distinct from a mathematical strict majority for odd denominators. -/
def roundedHalfPlusOne (n : Nat) : Nat := (n + 3) / 2

theorem rounded_iff (n v : Nat) :
    roundedHalfPlusOne n ≤ v ↔ n + 2 ≤ 2 * v := by
  unfold roundedHalfPlusOne
  omega

theorem odd_gap (k : Nat) :
    roundedHalfPlusOne (2 * k + 1) =
      Votes.minimum .strictMajority (2 * k + 1) + 1 := by
  simp only [roundedHalfPlusOne, Votes.minimum]
  omega

theorem even_agreement (k : Nat) :
    roundedHalfPlusOne (2 * k) = Votes.minimum .strictMajority (2 * k) := by
  simp only [roundedHalfPlusOne, Votes.minimum]
  omega

theorem rounded_relaxation (n v : Nat) (hsize : 4 ≤ n)
    (h : Votes.condition .twoThirds n v) :
    roundedHalfPlusOne n ≤ v := by
  rw [rounded_iff]
  simp only [Votes.condition] at h
  omega

/-- The threshold pair alone does not uniquely identify the denominator. -/
theorem denominator_ambiguity :
    Votes.minimum .twoThirds 137 = 92 ∧ roundedHalfPlusOne 137 = 70 ∧
    Votes.minimum .twoThirds 138 = 92 ∧ roundedHalfPlusOne 138 = 70 := by
  decide +kernel

/-- One observed cross-cutoff case: Acta 931, printed p. 53, RO 584 p. 2.
Day index starts at May 1, 2024 = 1. It does not establish a general transition rule. -/
def received : Nat := 15
def amendment : Nat := 30
def voted : Nat := 35
def yesVotes : Nat := 76
def present : Nat := 121

theorem observed_transition :
    received < amendment ∧ amendment < voted ∧ voted - received = 20 ∧
    yesVotes + 29 + 16 = present ∧ 70 ≤ yesVotes ∧ yesVotes < 92 := by
  decide +kernel

/-- Conditional numeric comparison using the independently reported 137 seats. -/
theorem observed_threshold_comparison :
    Votes.minimum .twoThirds 137 = 92 ∧
    Votes.minimum .strictMajority 137 = 69 ∧
    roundedHalfPlusOne 137 = 70 ∧
    roundedHalfPlusOne 137 ≤ yesVotes ∧
    ¬ Votes.condition .twoThirds 137 yesVotes := by
  simp only [Votes.condition]
  decide +kernel

/-- A synthetic boundary witness, not a parliamentary vote. -/
theorem boundary_counterexample :
    Votes.condition .strictMajority 137 69 ∧
    ¬ (roundedHalfPlusOne 137 ≤ 69) := by
  simp only [Votes.condition]
  decide +kernel

end ConstitutionEC.Art138Application
