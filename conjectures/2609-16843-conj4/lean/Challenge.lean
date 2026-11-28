module
public import Std

/-!
# The periods of the greedy 3-sumfree sequences starting at (1,d−1,2d−1)

The three seeds determine a unique sequence. A shift by p indices adds m
to the values throughout the tail beginning at index k. The least p is
chosen first and then the least k for that p and m. The last two theorems
rule out the period and modulus printed in Conjecture 4 for d=4 and d≥6.
-/

@[expose] public section

namespace PalomarSumfree3

/-- x is a sum of three distinct terms from the prefix through index i. -/
def TripleSum (s : Nat → Nat) (i x : Nat) : Prop :=
  ∃ a b c, a < b ∧ b < c ∧ c ≤ i ∧ s a + s b + s c = x

/-- The prescribed seeds followed by the least larger integer that is not a
sum of three distinct earlier terms. The indexing starts at zero. -/
def Greedy (d : Nat) (s : Nat → Nat) : Prop :=
  (s 0 = 1 ∧ s 1 = d - 1 ∧ s 2 = 2 * d - 1) ∧
  ∀ i ≥ 2, s i < s (i + 1) ∧
    ¬ TripleSum s i (s (i + 1)) ∧
    ∀ x, s i < x → x < s (i + 1) → TripleSum s i x

/-- Ultimate periodicity with preperiod `k`, positive period `p`, and step/modulus `m`. -/
def HasPeriodMod (seq : Nat → Nat) (k p m : Nat) : Prop :=
  p > 0 ∧ ∀ i ≥ k, seq (i + p) = seq i + m

/-- Exact minimal periodicity predicate for `(k, p, m)` on `seq`. -/
def IsMinimalPeriodicity (seq : Nat → Nat) (k p m : Nat) : Prop :=
  HasPeriodMod seq k p m ∧
  (∀ p', p' > 0 → (∃ k' m', HasPeriodMod seq k' p' m') → p ≤ p') ∧
  (∀ k', HasPeriodMod seq k' p m → k ≤ k')

theorem greedy_sequence_exists_uniquely (d : Nat) (hd : 3 ≤ d) :
    ∃ s, Greedy d s ∧ ∀ t, Greedy d t → t = s := by sorry

theorem d3_minimal_periodicity (s : Nat → Nat) (hs : Greedy 3 s) : IsMinimalPeriodicity s 5 1 5 := by sorry

theorem d4_minimal_periodicity (s : Nat → Nat) (hs : Greedy 4 s) : IsMinimalPeriodicity s 7 3 27 := by sorry

theorem d5_minimal_periodicity (s : Nat → Nat) (hs : Greedy 5 s) : IsMinimalPeriodicity s 13 10 104 := by sorry

theorem all_d_ge_6_minimal_periodicity (d : Nat) (hd : d ≥ 6) (s : Nat → Nat) (hs : Greedy d s) :
    IsMinimalPeriodicity s (d + 3) d (8 * d - 3) := by sorry

theorem d4_refutes_conj4 (s : Nat → Nat) (hs : Greedy 4 s) :
    (∀ k m, ¬ IsMinimalPeriodicity s k 4 m) ∧
    (∀ k p, ¬ IsMinimalPeriodicity s k p 31) ∧
    (∀ k, ¬ HasPeriodMod s k 4 31) := by sorry

theorem all_d_ge_6_refutes_conj4 (d : Nat) (hd : d ≥ 6) (s : Nat → Nat) (hs : Greedy d s) :
    (∀ k p, ¬ IsMinimalPeriodicity s k p (8 * d - 1)) ∧
    (∀ k, ¬ HasPeriodMod s k d (8 * d - 1)) := by sorry

end PalomarSumfree3
