module
public import Std

/-!
# Normalized dichromatic polynomials above order minus one
The digraph is loopless and may have both arcs on a pair. Color classes
must be acyclic. The polynomial is the sum, over partitions into acyclic
blocks, of the falling factorial indexed by the block count. For a digraph
of order n ≥ 2, normalization divides by x^n. The inequalities are over
the rationals and include the endpoint comparison x = n−1 versus x = n.
Cyclic digraphs have strict increase, and the numerator of the derivative
is positive strictly above n−1 for these digraphs. The related coefficient
result applies to hereditary systems of allowable blocks.
-/

@[expose] public section

namespace Dichrom

open Lean.Grind
attribute [local instance] Semiring.natCast Ring.intCast
variable {α K : Type} [CommRing K]

def splits : List α → List (List α × List α)
  | [] => [([], [])]
  | a :: l => (splits l).map (fun (s,r) => (a::s,r)) ++
                (splits l).map (fun (s,r) => (s,a::r))

theorem split_size {l s r : List α} (h : (s,r) ∈ splits l) :
    s.length + r.length = l.length := by
  induction l generalizing s r with
  | nil => simp [splits] at h; simp [h]
  | cons a l ih =>
    simp [splits] at h
    rcases h with ⟨b,hm,rfl⟩ | ⟨b,c,hm,rfl,rfl⟩ <;> specialize ih hm <;> simp_all <;> omega

abbrev Blocks (α : Type) := List (List α)

/-- The first vertex fixes the first block. Recurse on the complement. -/
def parts (ok : List α → Bool) (l : List α) : List (Blocks α) :=
  match l with
  | [] => [[]]
  | a :: t => (splits t).attach.flatMap fun ⟨(s,r),_hs⟩ =>
      if ok (a::s) then (parts ok r).map ((a::s) :: ·) else []
termination_by l.length
decreasing_by have := split_size _hs; simp; omega

/-- Integer polynomial expressions. Polynomial identities below hold under
evaluation in every commutative ring at every element, including at X in ℤ[X]. -/
inductive Poly where
  | C (a : Int) | X | add (p q : Poly) | mul (p q : Poly)
deriving Repr

def Poly.eval (x : K) : Poly → K
  | .C a => (a : K)
  | .X => x
  | .add p q => p.eval x + q.eval x
  | .mul p q => p.eval x * q.eval x

def Poly.deriv : Poly → Poly
  | .C _ => .C 0
  | .X => .C 1
  | .add p q => .add p.deriv q.deriv
  | .mul p q => .add (.mul p.deriv q) (.mul p q.deriv)

def sumPoly (l : List α) (f : α → Poly) : Poly :=
  match l with
  | [] => .C 0
  | a::t => .add (f a) (sumPoly t f)

def falling (z : Poly) : Nat → Poly
  | 0 => .C 1
  | k+1 => .mul z (falling (.add z (.C (-1))) k)

def polynomial (ok : List α → Bool) (l : List α) :=
  sumPoly (parts ok l) (fun p => falling .X p.length)

def defect (ok : List α → Bool) (l : List α) : Poly :=
  let p := polynomial ok l
  .add (.mul .X p.deriv) (.mul (.C (-(l.length : Int))) p)

def maps (cs : List β) : (n : Nat) → List (Fin n → β)
  | 0 => [Fin.elim0]
  | n+1 => cs.flatMap (fun c => (maps cs n).map (fun f => Fin.cases c f))

structure Digraph (n : Nat) where
  arc : Fin n → Fin n → Bool
  loopless : ∀ v, arc v v = false

/-- Successor along a cyclically ordered (nonempty) tuple. -/
def around (i : Fin (k+1)) : Fin (k+1) :=
  if h : i.val+1 < k+1 then ⟨i.val+1,h⟩ else 0

/-- A simple directed cycle of arbitrary positive length inside s. -/
def Digraph.Cyclic (D : Digraph n) (s : List (Fin n)) : Prop :=
  ∃ k, ∃ f : Fin (k+1) → Fin n, (List.ofFn f).Nodup ∧
    ∀ i, f i ∈ s ∧ D.arc (f i) (f (around i)) = true

def isCycle (D : Digraph n) (s : List (Fin n)) (k : Nat) (f : Fin (k+1) → Fin n) :=
  decide (List.ofFn f).Nodup && (List.finRange (k+1)).all (fun i =>
    s.contains (f i) && D.arc (f i) (f (around i)))

def Digraph.acyclic (D : Digraph n) (s : List (Fin n)) : Bool :=
  !(List.finRange n).any (fun k => (maps (List.finRange n) (k.val+1)).any (isCycle D s k.val))

def Poly.subst (p z : Poly) : Poly :=
  match p with
  | .X => z
  | .C a => .C a
  | .add p q => .add (p.subst z) (q.subst z)
  | .mul p q => .mul (p.subst z) (q.subst z)

def addC : List Int → List Int → List Int
  | [], u => u
  | t, [] => t
  | a::t,b::u => (a+b)::addC t u

def mulC : List Int → List Int → List Int
  | [], _ => []
  | a::t,u => addC (u.map (a*·)) (0::mulC t u)

def rawCoeffs : Poly → List Int
  | .C z => [z]
  | .X => [0,1]
  | .add p q => addC (rawCoeffs p) (rawCoeffs q)
  | .mul p q => mulC (rawCoeffs p) (rawCoeffs q)

def consC (a : Int) (l : List Int) :=
  if l.isEmpty && a == 0 then [] else a::l

def trim : List Int → List Int
  | [] => []
  | a::t => consC a (trim t)

/-- Monomial coefficients, constant first, with all trailing zeros removed. -/
def Poly.coeffs (p : Poly) := trim (rawCoeffs p)

structure System (α : Type) where
  ok : List α → Bool
  empty : ok [] = true
  single : ∀ v, ok [v] = true
  down : ∀ {s t}, (∀ a ∈ s, a ∈ t) → ok t = true → ok s = true

abbrev vertices (n : Nat) := List.finRange n

theorem theoremA (D : Digraph n) (_hn : 2 ≤ n) (q : Rat) (hq : (n:Rat)-1 ≤ q) :
    (defect D.acyclic (vertices n)).eval q ≥ 0 := by sorry

theorem theoremA_strict (D : Digraph n) (_hn : 2 ≤ n) (q : Rat) (hq : (n:Rat)-1 < q)
    (cycle : D.Cyclic (vertices n)) : 0 < (defect D.acyclic (vertices n)).eval q := by sorry

theorem theoremB (D : Digraph n) (hn : 2 ≤ n) (r s : Rat) (hr : (n:Rat)-1 ≤ r) (hrs : r ≤ s) :
    (polynomial D.acyclic (vertices n)).eval r / r^n ≤
      (polynomial D.acyclic (vertices n)).eval s / s^n := by sorry

theorem theoremB_strict (D : Digraph n) (hn : 2 ≤ n) (r s : Rat)
    (hr : (n:Rat)-1 ≤ r) (hrs : r < s) (cycle : D.Cyclic (vertices n)) :
    (polynomial D.acyclic (vertices n)).eval r / r^n <
      (polynomial D.acyclic (vertices n)).eval s / s^n := by sorry

theorem shifted_coefficients (A : System α) (l : List α) (m : Nat) (hm : l.length ≤ m+1) :
    ∀ c ∈ ((defect A.ok l).subst (.add (.C m) .X)).coeffs, 0 ≤ c := by sorry

/-- The endpoint inequality for a loopless digraph, at n−1 and n. -/
theorem endpoint (D : Digraph n) (hn : 2 ≤ n) :
    (polynomial D.acyclic (vertices n)).eval ((n : Rat) - 1) / ((n : Rat) - 1)^n ≤
      (polynomial D.acyclic (vertices n)).eval (n : Rat) / (n : Rat)^n := by sorry

end Dichrom
