namespace ConstitutionEC.Dependencies

/-- All listed prerequisites are strict conjunctive prerequisites.
A seed is an independently established way to initiate a node.
Neither predicate is inferred from textual references. -/
inductive Derivable (seed : Nat → Prop) (prereqs : Nat → List Nat) : Nat → Prop where
  | initial (n : Nat) : seed n → Derivable seed prereqs n
  | step (n : Nat) : (∀ d ∈ prereqs n, Derivable seed prereqs d) →
      Derivable seed prereqs n

/-- Every node in a closed blocked set prereqs another node in that set,
and none has independent initial evidence. Finite derivations are impossible. -/
theorem closed_block (seed : Nat → Prop) (prereqs : Nat → List Nat)
    (blocked : Nat → Prop)
    (noSeed : ∀ n, blocked n → ¬ seed n)
    (internal : ∀ n, blocked n → ∃ d, d ∈ prereqs n ∧ blocked d)
    (n : Nat) (h : Derivable seed prereqs n) : ¬ blocked n := by
  induction h with
  | initial n hs =>
    intro hb
    exact noSeed n hb hs
  | step n _ ih =>
    intro hb
    obtain ⟨d, hd, hbd⟩ := internal n hb
    exact ih d hd hbd

/-- Empty prerequisites permit a derivation in this abstract model. -/
theorem no_prerequisites (seed : Nat → Prop) (prereqs : Nat → List Nat)
    (n : Nat) (h : prereqs n = []) : Derivable seed prereqs n := by
  apply Derivable.step
  simp [h]

def twoCycle (n : Nat) : List Nat :=
  if n = 0 then [1] else if n = 1 then [0] else []

theorem cycle_without_seed :
    ¬ Derivable (fun _ => False) twoCycle 0 ∧
    ¬ Derivable (fun _ => False) twoCycle 1 := by
  have noSeed : ∀ n : Nat, (n = 0 ∨ n = 1) → ¬ False := by simp
  have internal : ∀ n : Nat, (n = 0 ∨ n = 1) →
      ∃ d, d ∈ twoCycle n ∧ (d = 0 ∨ d = 1) := by
    intro n hn
    rcases hn with h | h
    · subst n
      exact ⟨1, by decide, Or.inr rfl⟩
    · subst n
      exact ⟨0, by decide, Or.inl rfl⟩
  constructor
  · intro h
    exact closed_block (fun _ => False) twoCycle (fun n => n = 0 ∨ n = 1)
      noSeed internal 0 h (Or.inl rfl)
  · intro h
    exact closed_block (fun _ => False) twoCycle (fun n => n = 0 ∨ n = 1)
      noSeed internal 1 h (Or.inr rfl)

/-- Identical cycle, but a documented independent seed breaks the deadlock. -/
theorem cycle_with_seed :
    Derivable (fun n => n = 0) twoCycle 0 ∧
    Derivable (fun n => n = 0) twoCycle 1 := by
  have h0 : Derivable (fun n => n = 0) twoCycle 0 := Derivable.initial 0 rfl
  refine ⟨h0, Derivable.step 1 ?_⟩
  intro d hd
  have he : d = 0 := by simpa [twoCycle] using hd
  subst d
  exact h0

end ConstitutionEC.Dependencies
