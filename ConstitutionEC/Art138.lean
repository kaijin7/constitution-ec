namespace ConstitutionEC.Art138

/-- Ventana de mayo de 2024. Día 1 a 31. RO 568, pp. 4 y 5. -/
inductive Stage where
  | beforePublication
  | published
  deriving DecidableEq

def stage (day : Nat) : Option Stage :=
  if 1 ≤ day ∧ day ≤ 31 then
    some (if day < 30 then .beforePublication else .published)
  else none

/-- Solo ubica la publicación. No decide la regla de un expediente pendiente. -/
theorem published_iff (day : Nat) :
    stage day = some .published ↔ 30 ≤ day ∧ day ≤ 31 := by
  unfold stage
  split
  · split <;> simp <;> omega
  · simp
    omega

theorem boundary :
    stage 29 = some .beforePublication ∧ stage 30 = some .published ∧
    stage 31 = some .published ∧ stage 0 = none ∧ stage 32 = none := by
  decide +kernel

end ConstitutionEC.Art138
