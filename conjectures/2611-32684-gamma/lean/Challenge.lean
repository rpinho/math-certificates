module
public import Std

/-!
# A negative chromatic derivative at two
The coefficients are in increasing degree order. A graph has one ordered
pair per undirected edge. The polynomial is identified by its values on
every finite palette. The connectivity predicate quantifies over all pairs
of deleted vertices and includes repeated deletions.
-/

@[expose] public section

namespace Gamma

/-- Coefficients in increasing degree order. -/
abbrev Poly := List Int

def eval : Poly → Int → Int
  | [], _ => 0
  | a :: p, x => a + x * eval p x

def deriv (p : Poly) : Poly :=
  p.tail.zipIdx.map fun (a,i) => a * ((i : Int) + 1)

/-- One canonically oriented entry per undirected edge. -/
structure SimpleGraph (n : Nat) where
  edges : List (Fin n × Fin n)
  ordered : ∀ e ∈ edges, e.1 < e.2
  uniqueEdges : edges.Nodup

abbrev SimpleGraph11 := SimpleGraph 11

def Adj (g : SimpleGraph n) (a b : Fin n) : Prop :=
  (a,b) ∈ g.edges ∨ (b,a) ∈ g.edges

instance (g : SimpleGraph n) (a b : Fin n) : Decidable (Adj g a b) :=
  inferInstanceAs (Decidable (_ ∨ _))

def IsProperColoring (g : SimpleGraph n) (c : Fin n → Fin k) : Prop :=
  ∀ e ∈ g.edges, c e.1 ≠ c e.2

instance (g : SimpleGraph n) (c : Fin n → Fin k) : Decidable (IsProperColoring g c) :=
  inferInstanceAs (Decidable (∀ e ∈ g.edges, _))

def extendColor (f : Fin n → Fin k) (d : Fin k) : Fin (n+1) → Fin k :=
  Fin.lastCases d f

/-- Enumeration of actual functions; the inner loop chooses the last coordinate. -/
def assignments (k : Nat) : (n : Nat) → List (Fin n → Fin k)
  | 0 => [Fin.elim0]
  | n+1 => (assignments k n).flatMap fun f => (List.finRange k).map (extendColor f)

def coloringCount (g : SimpleGraph n) (k : Nat) : Nat :=
  ((assignments k n).filter (fun c => decide (IsProperColoring g c))).length

def Bipartite (g : SimpleGraph n) := ∃ c : Fin n → Fin 2, IsProperColoring g c

/-- Follow the vertices of a path in order, starting at a. -/
def follows (g : SimpleGraph n) (a : Fin n) : List (Fin n) → Prop
  | [] => True
  | b :: rest => Adj g a b ∧ follows g b rest

def PathAvoiding (g : SimpleGraph n) (deleted : List (Fin n)) (a b : Fin n) : Prop :=
  ∃ tail, (a :: tail).Nodup ∧ follows g a tail ∧ (a :: tail).getLast? = some b ∧
    ∀ x ∈ a :: tail, x ∉ deleted

def ThreeConnected (g : SimpleGraph11) : Prop :=
  ∀ u v a b, a ∉ [u,v] → b ∉ [u,v] → PathAvoiding g [u,v] a b

end Gamma

namespace Gamma

/-- Some 20-edge graph on 11 vertices remains connected after deleting any
two vertices, admits no proper two-coloring, and has a chromatic polynomial
with value zero and derivative minus two at two. For order 11, the signed
half derivative at two is the derivative divided by two. -/
theorem counterexample :
    ∃ g : SimpleGraph11, ∃ p : Poly, g.edges.length = 20 ∧
      ThreeConnected g ∧ ¬ Bipartite g ∧
      (∀ k : Nat, (coloringCount g k : Int) = eval p k) ∧
      eval p 2 = 0 ∧ eval (deriv p) 2 = -2 := by sorry

end Gamma
