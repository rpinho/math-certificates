module
public import Std

/-!
# Minimal periods of a family of greedy 3-sumfree sequences
Begin with 1, d−1, 2d−1 for d ≥ 3. Append the least larger integer that is
not the sum of three distinct earlier terms. A period p starts at the
zero-based index k if shifting an index by p adds m to its value throughout
the tail. Minimize p first and then k. The comparisons give (k,p,m) at
d = 3, 4, 5 and for every d ≥ 6, and explicitly rule out the printed
period/modulus pairs for d = 4 and d ≥ 6.
-/

@[expose] public section

/-- `IsStrict3Sum S x` holds iff `x` is the sum of three strictly increasing members of `S`. -/
def IsStrict3Sum (S : Nat → Prop) (x : Nat) : Prop :=
  ∃ a b c, S a ∧ S b ∧ S c ∧ a < b ∧ b < c ∧ a + b + c = x

/-- Characteristic predicate `InSeq d x` of the greedy strict 3-sumfree sequence `S_{1, d-1, 2d-1}`.
    For `d >= 3`, the seed on `[1, 2d - 1]` is `{1, d - 1, 2d - 1}`, `0` is excluded, and every
    `x > 2d - 1` belongs to the sequence iff it is not a strict 3-sum of smaller members. -/
def InSeq (d : Nat) : Nat → Prop
  | 0 => False
  | x + 1 =>
    if x + 1 ≤ 2 * d - 1 then
      x + 1 = 1 ∨ x + 1 = d - 1 ∨ x + 1 = 2 * d - 1
    else
      ¬ ∃ (a b c : Nat) (_ha : a < x + 1) (_hb : b < x + 1) (_hc : c < x + 1),
          InSeq d a ∧ InSeq d b ∧ InSeq d c ∧ a < b ∧ b < c ∧ a + b + c = x + 1
termination_by x => x

theorem inSeq_zero (d : Nat) : ¬ InSeq d 0 := by
  simp [InSeq]

theorem inSeq_pos {d x : Nat} (h : InSeq d x) : 0 < x := by
  cases x with
  | zero => exact False.elim (inSeq_zero d h)
  | succ _ => omega

theorem inSeq_seed (d x : Nat) (hd : d ≥ 3) (hx : x ≤ 2 * d - 1) :
    InSeq d x ↔ (x = 1 ∨ x = d - 1 ∨ x = 2 * d - 1) := by
  cases x with
  | zero =>
    simp [InSeq]
    omega
  | succ _ =>
    simp [InSeq, hx]

theorem inSeq_gt (d x : Nat) (hx : x > 2 * d - 1) :
    InSeq d x ↔ ¬ IsStrict3Sum (fun y => y < x ∧ InSeq d y) x := by
  cases x with
  | zero => omega
  | succ n =>
    have hnotle : ¬ (n + 1 ≤ 2 * d - 1) := by omega
    simp only [InSeq, hnotle, ↓reduceIte, IsStrict3Sum]
    constructor
    · intro h ⟨a, b, c, ⟨ha, hIa⟩, ⟨hb, hIb⟩, ⟨hc, hIc⟩, hab, hbc, hsum⟩
      exact h ⟨a, b, c, ha, hb, hc, hIa, hIb, hIc, hab, hbc, hsum⟩
    · intro h ⟨a, b, c, ha, hb, hc, hIa, hIb, hIc, hab, hbc, hsum⟩
      exact h ⟨a, b, c, ⟨ha, hIa⟩, ⟨hb, hIb⟩, ⟨hc, hIc⟩, hab, hbc, hsum⟩

namespace Internal

def decExistsLt : (n : Nat) → (P : (y : Nat) → y < n → Prop) →
    ((y : Nat) → (hy : y < n) → Decidable (P y hy)) → Decidable (∃ y, ∃ hy : y < n, P y hy)
  | 0, _, _ => isFalse (by rintro ⟨y, hy, _⟩; omega)
  | n + 1, P, hP =>
    match hP n (Nat.lt_succ_self n) with
    | isTrue hn => isTrue ⟨n, Nat.lt_succ_self n, hn⟩
    | isFalse hn =>
      match decExistsLt n (fun y hy => P y (Nat.lt_succ_of_lt hy))
          (fun y hy => hP y (Nat.lt_succ_of_lt hy)) with
      | isTrue hlt =>
        isTrue (by
          obtain ⟨y, hy, py⟩ := hlt
          exact ⟨y, Nat.lt_succ_of_lt hy, py⟩)
      | isFalse hlt =>
        isFalse (by
          rintro ⟨y, hy, py⟩
          by_cases hyn : y = n
          · subst hyn; exact hn py
          · have hylt : y < n := by omega
            exact hlt ⟨y, hylt, py⟩)

def decInSeq (d : Nat) : (x : Nat) → Decidable (InSeq d x)
  | 0 => isFalse (inSeq_zero d)
  | x + 1 =>
    if hle : x + 1 ≤ 2 * d - 1 then
      have hiff : InSeq d (x + 1) ↔ (x + 1 = 1 ∨ x + 1 = d - 1 ∨ x + 1 = 2 * d - 1) := by
        simp [InSeq, hle]
      decidable_of_iff (x + 1 = 1 ∨ x + 1 = d - 1 ∨ x + 1 = 2 * d - 1) hiff.symm
    else
      let P3 (a b c : Nat) (_ha : a < x + 1) (_hb : b < x + 1) (_hc : c < x + 1) : Prop :=
        InSeq d a ∧ InSeq d b ∧ InSeq d c ∧ a < b ∧ b < c ∧ a + b + c = x + 1
      have dec3 : Decidable (∃ a, ∃ ha : a < x + 1, ∃ b, ∃ hb : b < x + 1,
          ∃ c, ∃ hc : c < x + 1, P3 a b c ha hb hc) :=
        decExistsLt (x + 1) _ fun a _ =>
          decExistsLt (x + 1) _ fun b _ =>
            decExistsLt (x + 1) _ fun c _ =>
              haveI := decInSeq d a
              haveI := decInSeq d b
              haveI := decInSeq d c
              inferInstance
      have hiff : InSeq d (x + 1) ↔ ¬ (∃ a, ∃ ha : a < x + 1, ∃ b, ∃ hb : b < x + 1,
          ∃ c, ∃ hc : c < x + 1, P3 a b c ha hb hc) := by
        simp only [InSeq, hle, ↓reduceIte, P3]
        constructor
        · intro h ⟨a, ha, b, hb, c, hc, hrest⟩
          exact h ⟨a, b, c, ha, hb, hc, hrest⟩
        · intro h ⟨a, b, c, ha, hb, hc, hrest⟩
          exact h ⟨a, ha, b, hb, c, hc, hrest⟩
      @decidable_of_iff _ _ hiff.symm (@instDecidableNot _ dec3)
termination_by x => x

attribute [local instance] decInSeq

/-- Every interval `(m, max (2*d) (3*m + 1)]` contains a member of `InSeq d`. -/
theorem exists_inSeq_above (d m : Nat) :
    ∃ x, m < x ∧ x ≤ max (2 * d) (3 * m + 1) ∧ InSeq d x := by
  let B := max (2 * d) (3 * m + 1)
  have hdec : Decidable (∃ y, ∃ _ : y < B, m < y ∧ InSeq d y) :=
    decExistsLt B _ fun _ _ => inferInstance
  cases hdec with
  | isTrue hex =>
    obtain ⟨y, _, hmy, hIy⟩ := hex
    exact ⟨y, hmy, by omega, hIy⟩
  | isFalse hno =>
    refine ⟨B, by omega, Nat.le_refl B, ?_⟩
    rw [inSeq_gt d B (by omega)]
    rintro ⟨a, b, c, ⟨_, _⟩, ⟨_, _⟩, ⟨hcB, hIc⟩, _, _, _⟩
    by_cases hmc : m < c
    · exact hno ⟨c, hcB, hmc, hIc⟩
    · omega

def scanLeast (d cur bound : Nat) : Nat :=
  if cur ≥ bound then
    bound
  else if InSeq d cur then
    cur
  else
    scanLeast d (cur + 1) bound
termination_by bound - cur

theorem scanLeast_spec (d cur bound : Nat)
    (hex : ∃ x, cur ≤ x ∧ x ≤ bound ∧ InSeq d x) :
    cur ≤ scanLeast d cur bound ∧
    scanLeast d cur bound ≤ bound ∧
    InSeq d (scanLeast d cur bound) ∧
    (∀ z, cur ≤ z → z < scanLeast d cur bound → ¬ InSeq d z) := by
  unfold scanLeast
  split
  · obtain ⟨x, _, _, hIx⟩ := hex
    have hxb' : x = bound := by omega
    subst hxb'
    refine ⟨by omega, Nat.le_refl _, hIx, ?_⟩
    intro z _ _; omega
  · split
    · next hcur =>
      refine ⟨Nat.le_refl _, by omega, hcur, ?_⟩
      intro z _ _; omega
    · next hncur =>
      have hex' : ∃ x, cur + 1 ≤ x ∧ x ≤ bound ∧ InSeq d x := by
        obtain ⟨x, _, hxb, hIx⟩ := hex
        have hne : x ≠ cur := by intro heq; subst heq; exact hncur hIx
        exact ⟨x, by omega, hxb, hIx⟩
      obtain ⟨_, h2, h3, h4⟩ := scanLeast_spec d (cur + 1) bound hex'
      refine ⟨by omega, h2, h3, ?_⟩
      intro z _ hzs
      by_cases hzc : z = cur
      · subst hzc; exact hncur
      · exact h4 z (by omega) hzs
termination_by bound - cur

def nextInSeq (d m : Nat) : Nat :=
  scanLeast d (m + 1) (max (2 * d) (3 * m + 1))

theorem nextInSeq_spec (d m : Nat) :
    m < nextInSeq d m ∧
    InSeq d (nextInSeq d m) ∧
    (∀ z, m < z → z < nextInSeq d m → ¬ InSeq d z) := by
  unfold nextInSeq
  obtain ⟨x, hmx, hxb, hIx⟩ := exists_inSeq_above d m
  obtain ⟨h1, _, h3, h4⟩ := scanLeast_spec d (m + 1) (max (2 * d) (3 * m + 1))
    ⟨x, by omega, hxb, hIx⟩
  exact ⟨by omega, h3, fun z hmz hzn => h4 z (by omega) hzn⟩

end Internal

/-- Exact 0-indexed strictly increasing enumeration of `S_{1, d-1, 2d-1}`. -/
def seq (d : Nat) : Nat → Nat
  | 0 => Internal.nextInSeq d 0
  | i + 1 => Internal.nextInSeq d (seq d i)

/-- Alias matching the specification's `Greedy3Sumfree` identifier. -/
abbrev Greedy3Sumfree (d : Nat) (i : Nat) : Nat := seq d i

/-- Ultimate periodicity with preperiod `k`, positive period `p`, and step/modulus `m`. -/
def HasPeriodMod (seq : Nat → Nat) (k p m : Nat) : Prop :=
  p > 0 ∧ ∀ i ≥ k, seq (i + p) = seq i + m

/-- Exact minimal periodicity predicate for `(k, p, m)` on `seq`. -/
def IsMinimalPeriodicity (seq : Nat → Nat) (k p m : Nat) : Prop :=
  HasPeriodMod seq k p m ∧
  (∀ p', p' > 0 → (∃ k' m', HasPeriodMod seq k' p' m') → p ≤ p') ∧
  (∀ k', HasPeriodMod seq k' p m → k ≤ k')

theorem d3_minimal_periodicity : IsMinimalPeriodicity (seq 3) 5 1 5 := by sorry

theorem d4_minimal_periodicity : IsMinimalPeriodicity (seq 4) 7 3 27 := by sorry

theorem d5_minimal_periodicity : IsMinimalPeriodicity (seq 5) 13 10 104 := by sorry

theorem all_d_ge_6_minimal_periodicity (d : Nat) (hd : d ≥ 6) :
    IsMinimalPeriodicity (seq d) (d + 3) d (8 * d - 3) := by sorry

theorem d4_refutes_conj4 :
    (3 ≠ 4 ∧ 27 ≠ 31) ∧
    (∀ k' m', ¬ IsMinimalPeriodicity (seq 4) k' 4 m') ∧
    (∀ k' p', ¬ IsMinimalPeriodicity (seq 4) k' p' 31) ∧
    (∀ k', ¬ HasPeriodMod (seq 4) k' 4 31) := by sorry

theorem all_d_ge_6_refutes_conj4 (d : Nat) (hd : d ≥ 6) :
    8 * d - 3 ≠ 8 * d - 1 ∧
    (∀ k' p', ¬ IsMinimalPeriodicity (seq d) k' p' (8 * d - 1)) ∧
    (∀ k', ¬ HasPeriodMod (seq d) k' d (8 * d - 1)) := by sorry
