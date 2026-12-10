namespace ConstitutionEC.Calendar

/-- Gregorian calendar, year >= 1; no legal computation of procedural periods. -/
def leap (y : Nat) : Bool :=
  decide (y % 4 = 0 ∧ (y % 100 ≠ 0 ∨ y % 400 = 0))

def monthDays (y m : Nat) : Nat :=
  match m with
  | 1 | 3 | 5 | 7 | 8 | 10 | 12 => 31
  | 4 | 6 | 9 | 11 => 30
  | 2 => if leap y then 29 else 28
  | _ => 0

structure Date where
  year : Nat
  month : Nat
  day : Nat
  deriving DecidableEq, Repr

def Valid (d : Date) : Prop :=
  0 < d.year ∧ 1 ≤ d.day ∧ d.day ≤ monthDays d.year d.month

def invalid (d : Date) : Bool :=
  !(decide (0 < d.year) && decide (1 ≤ d.day) &&
    decide (d.day ≤ monthDays d.year d.month))

theorem invalid_iff (d : Date) : invalid d = true ↔ ¬ Valid d := by
  simp [invalid, Valid] <;> omega

theorem april_31 (y : Nat) : invalid ⟨y,4,31⟩ = true := by
  simp [invalid, monthDays]

theorem february_29 (y : Nat) :
    invalid ⟨y,2,29⟩ = false ↔ 0 < y ∧ leap y = true := by
  cases h : leap y <;> simp [invalid, monthDays, h]

theorem leap_400_period (y : Nat) : leap (y + 400) = leap y := by
  have h4 : (y + 400) % 4 = y % 4 := by omega
  have h100 : (y + 400) % 100 = y % 100 := by omega
  have h400 : (y + 400) % 400 = y % 400 := by omega
  simp only [leap, h4, h100, h400]

theorem invalid_zero_day (y m : Nat) : invalid ⟨y,m,0⟩ = true := by
  simp [invalid]

theorem invalid_zero_year (m d : Nat) : invalid ⟨0,m,d⟩ = true := by
  simp [invalid]

theorem century_examples :
    invalid ⟨1900,2,29⟩ = true ∧ invalid ⟨2000,2,29⟩ = false ∧
    invalid ⟨2100,2,29⟩ = true ∧ invalid ⟨2024,2,29⟩ = false ∧
    invalid ⟨2026,2,29⟩ = true := by decide +kernel

theorem invalid_month_examples :
    invalid ⟨2024,0,1⟩ = true ∧ invalid ⟨2024,13,1⟩ = true ∧
    invalid ⟨2024,12,31⟩ = false := by decide +kernel

end ConstitutionEC.Calendar
