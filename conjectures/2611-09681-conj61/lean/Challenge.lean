module
public import Std

/-!
# Counterexamples to two 11-adic partition congruences
The coefficient families are the integer coefficients of
∏ (1+q^m)^a (1-q^m)^(-b) for b = 1 and b = 5. For the coefficient of q^k,
only factors with m ≤ k contribute. The two assertions below have the
residue-class and shift hypotheses of Conjecture 6.1.
-/

@[expose] public section

set_option warningAsError false

namespace BanerjeeSmoot

abbrev Series := Nat → Int
abbrev Poly (N : Nat := 54) := Fin (N + 1) → Int

def truncate (N : Nat) (f : Series) : Poly N := fun i => f i.val

/-- Sum over j = 0, ..., last. -/
def sumThrough (term : Nat → Int) : Nat → Int
  | 0 => term 0
  | j + 1 => sumThrough term j + term (j + 1)

/-- Cauchy multiplication modulo q^(N+1). -/
def polyMul {N : Nat} (f g : Poly N) : Poly N := fun k =>
  sumThrough (fun j => f ⟨min j k.val, by omega⟩ *
                        g ⟨k.val - j, by omega⟩) k.val

/-- The multiplicative recurrence for the binomial coefficient n choose j.
Beyond n the falling numerator reaches zero. -/
def binom (n : Nat) : Nat → Nat
  | 0 => 1
  | j + 1 => binom n j * (n - j) / (j + 1)

/-- Coefficients of (1-x)^(-b), including the identity when b=0. -/
def multichoose (b j : Nat) : Nat :=
  match b with
  | 0 => if j = 0 then 1 else 0
  | t + 1 => binom (t + j) j

/-- Cauchy multiplication by a factor supported at multiples of positive m.
Term j multiplies [q^(k-j*m)] f by [q^(j*m)] of the factor. -/
def strideMul (m : Nat) (weight : Nat → Int) (f : Series) : Series := fun k =>
  sumThrough (fun j => weight j * f (k - j*m)) (k / m)

def mulOnePlusPow (m a : Nat) (f : Series) : Series :=
  strideMul m (fun j => (binom a j : Int)) f

def mulInvOneMinusPow (m b : Nat) (f : Series) : Series :=
  strideMul m (fun j => (multichoose b j : Int)) f

/-- For a negative exponent -s use (1+x)^(-s) = Σ (-1)^j C(s+j-1,j) x^j. -/
def mulSignedPlusPow (m : Nat) (a : Int) (f : Series) : Series :=
  match a with
  | .ofNat s => mulOnePlusPow m s f
  | .negSucc t => strideMul m (fun j => (-1 : Int)^j * multichoose (t+1) j) f

def one : Series := fun k => if k = 0 then 1 else 0

/-- Multiply the first M numerator and denominator factors, in ascending order of m. -/
def partialProduct (a : Int) (b : Nat) : Nat → Series
  | 0 => one
  | m + 1 => mulInvOneMinusPow (m+1) b (mulSignedPlusPow (m+1) a (partialProduct a b m))


/-- The eventual coefficient of the infinite product. -/
def coefficient (a : Int) (b k : Nat) : Int := partialProduct a b k k

/-- The two coefficient families in §6 of the paper. -/
def p₁ (a : Int) := coefficient a 1
def p₂ (a : Int) := coefficient a 5

/-- The least nonnegative representative of the shift satisfies
24δ ≡ b-a (mod 11^α). Integer arithmetic permits negative right sides. -/
def IsShift (a : Int) (b α δ : Nat) : Prop :=
  δ < 11^α ∧ (24 * (δ : Int) + a - b) % (11 : Int)^α = 0

def ConjecturePartOne : Prop :=
  ∀ (a : Int) (α n δ : Nat), 0 < α →
    (a % 11 = 3 ∨ a % 11 = 5 ∨ a % 11 = 7) → IsShift a 1 α δ →
    p₁ a (11^α * n + δ) % (11 : Int)^((α+1)/2) = 0

def ConjecturePartTwo : Prop :=
  ∀ (a : Int) (α n δ : Nat), 0 < α →
    (a % 11 ≠ 1 ∧ a % 11 ≠ 3 ∧ a % 11 ≠ 5) → IsShift a 5 α δ →
    p₂ a (11^α * n + δ) % (11 : Int)^((α+1)/2) = 0

/-- Explicit coefficients of degree 54 for the two conjecture instances. -/
theorem part1_coefficient : p₁ 36 54 = 62043410886974649205238011198 := by sorry
theorem part2_coefficient : p₂ 40 54 = 66134580699742235651549220246110 := by sorry

/-- Conjecture 6.1, first part, is false. -/
theorem _root_.banerjee_smoot_conj61_part1_false : ¬ ConjecturePartOne := by sorry

/-- Conjecture 6.1, second part, is false. -/
theorem _root_.banerjee_smoot_conj61_part2_false : ¬ ConjecturePartTwo := by sorry

end BanerjeeSmoot
