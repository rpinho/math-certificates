module
public import Std

/-!
# Counterexamples to two greedy 2-sumfree periodicity formulas
Start with f < g and append the least larger integer that is not the sum of
two distinct earlier values. The zero-based preperiod k is minimized after
the period p, and m is the additive value shift per period. The theorems give
(11,10,33) for seeds (4,11) and (6,6,24) for (5,10). They compare these
with the particular clauses of the paper that predict period 9 and preperiod 7.
-/

@[expose] public section

def listAnyB (p : Nat → Bool) : List Nat → Bool
  | [] => false
  | y :: ys => if p y = true then true else listAnyB p ys

def hasList2Sum (L : List Nat) (x : Nat) : Bool :=
  listAnyB (fun a => listAnyB (fun b => if a < b ∧ a + b = x then true else false) L) L

def findNext (L : List Nat) (start fuel : Nat) : Nat :=
  match fuel with
  | 0 => start
  | fuel' + 1 =>
    if hasList2Sum L start = true then
      findNext L (start + 1) fuel'
    else
      start

/-- Prefix state `(terms_so_far, last_term)` of the constructive greedy 2-sum sequence. -/
def seqState (f g : Nat) : Nat → List Nat × Nat
  | 0 => ([f], f)
  | 1 => ([f, g], g)
  | m + 2 =>
    ( (seqState f g (m + 1)).1 ++
        [findNext (seqState f g (m + 1)).1 ((seqState f g (m + 1)).2 + 1) ((seqState f g (m + 1)).2 + 1)],
      findNext (seqState f g (m + 1)).1 ((seqState f g (m + 1)).2 + 1) ((seqState f g (m + 1)).2 + 1) )

/-- Constructive 0-based strict greedy 2-sum sequence `seq f g`:
    `seq f g 0 = f`, `seq f g 1 = g`, and each subsequent term is the least integer
    exceeding the previous term that is not a strict 2-sum of earlier terms. -/
def seq (f g n : Nat) : Nat :=
  (seqState f g n).2

/-- Exact ultimate periodicity of a 0-indexed sequence `s`:
    `0 < p`, `0 < m`, and `s (n + p) = s n + m` for every `n ≥ k`. -/
def HasPeriodMod (s : Nat → Nat) (k p m : Nat) : Prop :=
  0 < p ∧ 0 < m ∧ ∀ n, k ≤ n → s (n + p) = s n + m

/-- Exact minimal ultimate periodicity of `s` with parameters `(k, p, m)`:
    1. `HasPeriodMod s k p m` holds,
    2. `p` is the minimum period across all valid triples `(k', p', m')`,
    3. `k` is the minimum preperiod for period `p` across all `(k', m')`. -/
def IsMinimalPeriodicity (s : Nat → Nat) (k p m : Nat) : Prop :=
  HasPeriodMod s k p m ∧
  (∀ k' p' m', HasPeriodMod s k' p' m' → p ≤ p') ∧
  (∀ k' m', HasPeriodMod s k' p m' → k ≤ k')

/-- Definition 3 Clause (4) formula `\mathcal{L}_f(d)` from `arXiv:2609.18522v1` (lines 286-302, 338-341)
    for the block `b = 1` range `f + q^+ + 1 ≤ d ≤ 2*f + 2`, including the `d = 2*b*f - 1`
    subtraction for `f ≤ 4` (with `f = 4` exceptions at `d = 5, 36` and `d ≡ 4 mod 8, d ≥ 44`). -/
def conj5Clause4Block1Formula (f d : Nat) : Nat :=
  let qMinus := f / 2
  let qPlus := (f + 1) / 2
  let j := d - (f + qPlus + 1)
  let base := 1 * (f + 1 + qMinus) + qPlus + 1 - j * 0
  let corr := if f ≤ 4 ∧ d = 2 * f - 1 then base - 1 else base
  if f = 4 ∧ d = 5 then 2
  else if f = 4 ∧ d = 36 then 5
  else if f = 4 ∧ d % 8 = 4 ∧ 44 ≤ d then corr + (d + 44) / 8
  else corr

/-- Definition 8 Clause (d) + Clause (k_0) formula `\mathcal{K}_f(d, f)` from `arXiv:2609.18522v1`
    (lines 511-526, 561-565) for `f ≥ 5` and `r = f` (`d = f + h * (2 * f)`). -/
def conj9ClauseDFormula (f d : Nat) : Nat :=
  let twoF := 2 * f
  let r := (d - 1) % twoF + 1
  let h := (d - 1) / twoF
  let base := (4 * f + 1) * h + (5 * f - 3)
  if h = 0 then base - (2 * f + r) else base

theorem conj5_disproof_S4_11 :
    IsMinimalPeriodicity (seq 4 11) 11 10 33 ∧
    conj5Clause4Block1Formula 4 (11 - 4) = 9 ∧
    10 ≠ 9 ∧
    (∀ k m, ¬ HasPeriodMod (seq 4 11) k 9 m) ∧
    (∀ k m, ¬ IsMinimalPeriodicity (seq 4 11) k (conj5Clause4Block1Formula 4 (11 - 4)) m) := by sorry

theorem conj9_disproof_S5_10 :
    IsMinimalPeriodicity (seq 5 10) 6 6 24 ∧
    conj9ClauseDFormula 5 (10 - 5) = 7 ∧
    6 ≠ 7 ∧
    (∀ p m, ¬ IsMinimalPeriodicity (seq 5 10) 7 p m) ∧
    (∀ p m, ¬ IsMinimalPeriodicity (seq 5 10) (conj9ClauseDFormula 5 (10 - 5)) p m) := by sorry
