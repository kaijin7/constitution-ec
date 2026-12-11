import ConstitutionEC.Subdivision

namespace ConstitutionEC.ReviewedGroup

open Subdivision

inductive Kind where
  | paragraph | numeral | literal
  deriving DecidableEq, Repr

def part (k : Kind) (n : Nat) : Part :=
  match k with
  | .paragraph => .paragraph n
  | .numeral => .numeral n
  | .literal => .literal n

structure Group where
  source : String
  parent : Target
  kind : Kind
  ordinals : List Nat
  reviewedComplete : Bool
  deriving Repr

/-- Classification is confined to immediate siblings in the named document. -/
def classify (g : Group) (s : String) (p : Target) (k : Kind) (n : Nat) : Status :=
  if s ≠ g.source ∨ p ≠ g.parent ∨ k ≠ g.kind ∨ n = 0 ∨ !g.reviewedComplete then .unknown
  else if n ∈ g.ordinals then .confirmed else .absent

theorem absent_iff (g : Group) (s : String) (p : Target) (k : Kind) (n : Nat) :
    classify g s p k n = .absent ↔
      s = g.source ∧ p = g.parent ∧ k = g.kind ∧ n ≠ 0 ∧
      g.reviewedComplete = true ∧ n ∉ g.ordinals := by
  by_cases hs : s = g.source <;> by_cases hp : p = g.parent <;>
    by_cases hk : k = g.kind <;> by_cases hn : n = 0 <;>
    cases hc : g.reviewedComplete <;> simp [classify,hs,hp,hk,hn,hc]

theorem wrong_parent (g : Group) (s : String) (p : Target) (k : Kind) (n : Nat)
    (h : p ≠ g.parent) : classify g s p k n = .unknown := by simp [classify,h]

theorem wrong_kind (g : Group) (s : String) (p : Target) (k : Kind) (n : Nat)
    (h : k ≠ g.kind) : classify g s p k n = .unknown := by simp [classify,h]

theorem wrong_source (g : Group) (s : String) (p : Target) (k : Kind) (n : Nat)
    (h : s ≠ g.source) : classify g s p k n = .unknown := by simp [classify,h]

def defense : Group := ⟨"ro449",⟨.main,76,[.numeral 7]⟩,.literal,List.range' 1 13,true⟩

theorem defense_controls :
    classify defense "ro449" ⟨.main,76,[.numeral 7]⟩ .literal 13 = .confirmed ∧
    classify defense "ro449" ⟨.main,76,[.numeral 7]⟩ .literal 14 = .absent ∧
    classify defense "ro449" ⟨.main,76,[.numeral 6]⟩ .literal 14 = .unknown ∧
    classify defense "ro449" ⟨.main,76,[.numeral 7]⟩ .paragraph 14 = .unknown ∧
    classify defense "ro490" ⟨.main,76,[.numeral 7]⟩ .literal 14 = .unknown := by decide +kernel

end ConstitutionEC.ReviewedGroup
