module
public import SumfreeConj4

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

private theorem source_is_greedy (d : Nat) (hd : 3 ≤ d) : Greedy d (seq d) :=
  ⟨seq_seed d hd, seq_greedy_step d hd⟩

private theorem eq_source {d : Nat} {s : Nat → Nat} (hd : 3 ≤ d)
    (hs : Greedy d s) : s = seq d := by
  funext i
  induction i using Nat.strongRecOn with
  | ind i ih =>
    by_cases hi : i ≤ 2
    · have hseed := seq_seed d hd
      have hsmall : i = 0 ∨ i = 1 ∨ i = 2 := by omega
      rcases hsmall with rfl | rfl | rfl
      · exact hs.1.1.trans hseed.1.symm
      · exact hs.1.2.1.trans hseed.2.1.symm
      · exact hs.1.2.2.trans hseed.2.2.symm
    · cases i with
      | zero => omega
      | succ j =>
        have hj : 2 ≤ j := by omega
        have eqPrefix (a : Nat) (ha : a ≤ j) : s a = seq d a := ih a (by omega)
        have eqSums (x : Nat) : TripleSum s j x ↔ TripleSum (seq d) j x := by
          constructor <;> rintro ⟨a, b, c, hab, hbc, hc, h⟩
          · exact ⟨a, b, c, hab, hbc, hc, by
              simpa [eqPrefix a (by omega), eqPrefix b (by omega), eqPrefix c hc] using h⟩
          · exact ⟨a, b, c, hab, hbc, hc, by
              rw [eqPrefix a (by omega), eqPrefix b (by omega), eqPrefix c hc]
              exact h⟩
        obtain ⟨stepS, noS, fillS⟩ := hs.2 j hj
        obtain ⟨stepT, noT, fillT⟩ := (source_is_greedy d hd).2 j hj
        rcases Nat.lt_trichotomy (s (j + 1)) (seq d (j + 1)) with h | h | h
        · have hAbove : seq d j < s (j + 1) := (eqPrefix j (by omega)) ▸ stepS
          exact (noS ((eqSums _).mpr (fillT _ hAbove h))).elim
        · exact h
        · have hAbove : s j < seq d (j + 1) := (eqPrefix j (by omega)).symm ▸ stepT
          exact (noT ((eqSums _).mp (fillS _ hAbove h))).elim

theorem greedy_sequence_exists_uniquely (d : Nat) (hd : 3 ≤ d) :
    ∃ s, Greedy d s ∧ ∀ t, Greedy d t → t = s :=
  ⟨seq d, source_is_greedy d hd, fun _ ht => eq_source hd ht⟩

theorem d3_minimal_periodicity (s : Nat → Nat) (hs : Greedy 3 s) : IsMinimalPeriodicity s 5 1 5 :=
  eq_source (by decide) hs ▸ _root_.d3_minimal_periodicity

theorem d4_minimal_periodicity (s : Nat → Nat) (hs : Greedy 4 s) : IsMinimalPeriodicity s 7 3 27 :=
  eq_source (by decide) hs ▸ _root_.d4_minimal_periodicity

theorem d5_minimal_periodicity (s : Nat → Nat) (hs : Greedy 5 s) : IsMinimalPeriodicity s 13 10 104 :=
  eq_source (by decide) hs ▸ _root_.d5_minimal_periodicity

theorem all_d_ge_6_minimal_periodicity (d : Nat) (hd : d ≥ 6) (s : Nat → Nat) (hs : Greedy d s) :
    IsMinimalPeriodicity s (d + 3) d (8 * d - 3) :=
  eq_source (by omega) hs ▸ _root_.all_d_ge_6_minimal_periodicity d hd

theorem d4_refutes_conj4 (s : Nat → Nat) (hs : Greedy 4 s) :
    (∀ k m, ¬ IsMinimalPeriodicity s k 4 m) ∧
    (∀ k p, ¬ IsMinimalPeriodicity s k p 31) ∧
    (∀ k, ¬ HasPeriodMod s k 4 31) := by
  rw [eq_source (by decide) hs]
  exact _root_.d4_refutes_conj4.2

theorem all_d_ge_6_refutes_conj4 (d : Nat) (hd : d ≥ 6) (s : Nat → Nat) (hs : Greedy d s) :
    (∀ k p, ¬ IsMinimalPeriodicity s k p (8 * d - 1)) ∧
    (∀ k, ¬ HasPeriodMod s k d (8 * d - 1)) := by
  rw [eq_source (by omega) hs]
  exact (_root_.all_d_ge_6_refutes_conj4 d hd).2

end PalomarSumfree3
