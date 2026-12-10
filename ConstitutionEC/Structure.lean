namespace ConstitutionEC

/-- Cada secuencia pertenece a una sola edición y un solo ámbito. -/
inductive Scope where
  | main
  | transition
  deriving DecidableEq, Repr

structure Inventory where
  sourceSHA256 : String
  scope : Scope
  numbers : List Nat

/-- F06 compara cada posición con el número esperado y exige la longitud exacta. -/
def fits : Nat → Nat → List Nat → Bool
  | _, 0, [] => true
  | _, 0, _ :: _ => false
  | _, _ + 1, [] => false
  | start, n + 1, x :: xs => decide (x = start) && fits (start + 1) n xs

theorem fits_iff (start n : Nat) (xs : List Nat) :
    fits start n xs = true ↔ xs = List.range' start n := by
  induction n generalizing start xs with
  | zero => cases xs <;> simp [fits, List.range']
  | succ n ih => cases xs <;> simp [fits, List.range', ih]

/-- El tamaño esperado es una hipótesis documental independiente de la lista observada. -/
def flag (expected : Nat) (doc : Inventory) : Bool :=
  !(fits 1 expected doc.numbers)

theorem flag_iff (expected : Nat) (doc : Inventory) :
    flag expected doc = true ↔ doc.numbers ≠ List.range' 1 expected := by
  simp only [flag, Bool.not_eq_true', Ne, ← fits_iff]
  cases fits 1 expected doc.numbers <;> decide

end ConstitutionEC
