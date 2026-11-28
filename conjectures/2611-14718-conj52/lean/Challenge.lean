module
public import Init.Data.Rat.Lemmas

/-!
# Subcubic tree counterexamples to stochastic dominance
The static distribution samples a maximal independent set uniformly. The
sequential distribution chooses a remaining vertex uniformly, removes its
closed neighborhood, and repeats. Both quantities are CDFs at the given
size threshold. The 15-vertex tree F₃ has sequential CDF 64/3375 and static
CDF 1/55 at size six. The family Fₘ links m copies of a five-vertex tree
in a chain and has the same strict reversal at size 2m for every m ≥ 3.
The two auxiliary holes witness positivity of the static denominator and
termination of the sequential recursion. They are proved in the Solution.
-/

@[expose] public section

namespace SubcubicConj52

structure QProb where
  num : Nat
  den : Nat
  den_pos : 0 < den
  deriving Repr

namespace QProb

def zero : QProb := ⟨0, 1, Nat.one_pos⟩

def one : QProb := ⟨1, 1, Nat.one_pos⟩

def add (p q : QProb) : QProb :=
  ⟨p.num * q.den + q.num * p.den, p.den * q.den, Nat.mul_pos p.den_pos q.den_pos⟩

def scaleNat (k : Nat) (p : QProb) : QProb :=
  ⟨k * p.num, p.den, p.den_pos⟩

def divNat (p : QProb) (k : Nat) (hk : 0 < k) : QProb :=
  ⟨p.num, k * p.den, Nat.mul_pos hk p.den_pos⟩

/-- Exact rational equality cleared to cross-multiplied `Nat` arithmetic. -/
def Eq (p q : QProb) : Prop :=
  p.num * q.den = q.num * p.den

/-- Exact rational `≤` cleared to cross-multiplied `Nat` arithmetic. -/
def Le (p q : QProb) : Prop :=
  p.num * q.den ≤ q.num * p.den

/-- Exact rational `<` cleared to cross-multiplied `Nat` arithmetic. -/
def Lt (p q : QProb) : Prop :=
  p.num * q.den < q.num * p.den

def listSum : List QProb → QProb
  | [] => zero
  | x :: xs => add x (listSum xs)

end QProb

def finRange : (n : Nat) → List (Fin n)
  | 0 => []
  | n + 1 => ⟨0, Nat.succ_pos n⟩ :: (finRange n).map Fin.succ

def finSum (n : Nat) (f : Fin n → QProb) : QProb :=
  QProb.listSum ((finRange n).map f)

def setSize {n : Nat} (S : Fin n → Bool) : Nat :=
  ((finRange n).filter S).length

def extendSet {n : Nat} (b : Bool) (S : Fin n → Bool) (i : Fin (n + 1)) : Bool :=
  if h : i.val < n then S ⟨i.val, h⟩ else b

def allSubsets : (n : Nat) → List (Fin n → Bool)
  | 0 => [fun i => Fin.elim0 i]
  | n + 1 => (allSubsets n).map (extendSet false) ++ (allSubsets n).map (extendSet true)

structure SimpleGraph (n : Nat) where
  adj : Fin n → Fin n → Bool
  symm : ∀ u v : Fin n, adj u v = adj v u
  loopless : ∀ v : Fin n, adj v v = false

def SimpleGraph.degree {n : Nat} (G : SimpleGraph n) (v : Fin n) : Nat :=
  ((finRange n).filter (fun u => G.adj v u)).length

def maxDegreeLe3 {n : Nat} (G : SimpleGraph n) : Prop :=
  ∀ v : Fin n, G.degree v ≤ 3

inductive Walk {n : Nat} (G : SimpleGraph n) : Fin n → Fin n → Prop where
  | nil (u : Fin n) : Walk G u u
  | cons {u v w : Fin n} : G.adj u v = true → Walk G v w → Walk G u w

def Connected {n : Nat} (G : SimpleGraph n) : Prop :=
  0 < n ∧ ∀ u v : Fin n, Walk G u v

/-- A simple cycle in `G` is a duplicate-free vertex list `[v_0, ..., v_{k-1}]` of length `≥ 3`
where consecutive vertices and `(v_{k-1}, v_0)` are adjacent in `G`. -/
def IsSimpleCycle {n : Nat} (G : SimpleGraph n) (c : List (Fin n)) : Prop :=
  3 ≤ c.length ∧ c.Nodup ∧
  ∀ i : Fin c.length,
    G.adj (c.get i) (c.get ⟨(i.val + 1) % c.length, Nat.mod_lt _ (Nat.zero_lt_of_lt i.isLt)⟩) = true

def Acyclic {n : Nat} (G : SimpleGraph n) : Prop :=
  ∀ c : List (Fin n), ¬ IsSimpleCycle G c

/-- Standard graph-theoretic tree definition: non-empty connected acyclic simple graph. -/
def IsTree {n : Nat} (G : SimpleGraph n) : Prop :=
  Connected G ∧ Acyclic G

def isIndepSetB {n : Nat} (G : SimpleGraph n) (S : Fin n → Bool) : Bool :=
  (finRange n).all (fun u =>
    !S u || (finRange n).all (fun v => !S v || !G.adj u v))

def isMaximalIndepSetB {n : Nat} (G : SimpleGraph n) (S : Fin n → Bool) : Bool :=
  isIndepSetB G S &&
  (finRange n).all (fun v => S v || (finRange n).any (fun u => S u && G.adj v u))

def allMIS {n : Nat} (G : SimpleGraph n) : List (Fin n → Bool) :=
  (allSubsets n).filter (isMaximalIndepSetB G)

def NstatTotal {n : Nat} (G : SimpleGraph n) : Nat :=
  (allMIS G).length

def NstatCountEq {n : Nat} (G : SimpleGraph n) (t : Nat) : Nat :=
  ((allMIS G).filter (fun S => decide (setSize S = t))).length

def NstatCountLe {n : Nat} (G : SimpleGraph n) (t : Nat) : Nat :=
  ((allMIS G).filter (fun S => decide (setSize S ≤ t))).length

def inducedSubgraph {n : Nat} (G : SimpleGraph n) (keep : Fin n → Bool) :
    SimpleGraph ((finRange n).filter keep).length where
  adj i j := G.adj (((finRange n).filter keep).get i) (((finRange n).filter keep).get j)
  symm _ _ := G.symm _ _
  loopless _ := G.loopless _

def notInClosedNhd {n : Nat} (G : SimpleGraph n) (v u : Fin n) : Bool :=
  !(decide (u = v)) && !(G.adj v u)

def remVerts {n : Nat} (G : SimpleGraph n) (v : Fin n) : List (Fin n) :=
  (finRange n).filter (notInClosedNhd G v)

def remOrder {n : Nat} (G : SimpleGraph n) (v : Fin n) : Nat :=
  (remVerts G v).length
/-- The chosen vertex is absent after deleting its closed neighborhood. -/
theorem remOrder_lt {n : Nat} (G : SimpleGraph n) (v : Fin n) :
    remOrder G v < n := by sorry

def deleteClosedNhd {n : Nat} (G : SimpleGraph n) (v : Fin n) : SimpleGraph (remOrder G v) :=
  inducedSubgraph G (notInClosedNhd G v)

/-- Every finite simple graph has a maximal independent set. -/
theorem NstatTotal_pos {n : Nat} (G : SimpleGraph n) : 0 < NstatTotal G := by sorry

/-- Exact rational static CDF `P(N^stat(G) ≤ t) = #{MIS of size ≤ t} / #{all MIS}`. -/
def Nstat {n : Nat} (G : SimpleGraph n) (t : Nat) : QProb :=
  ⟨NstatCountLe G t, NstatTotal G, NstatTotal_pos G⟩

/-- Exact rational sequential (RSA) CDF `P(N^seq(G) ≤ t)` via the paper's uniform vertex-deletion
Markov chain (arXiv:2611.14718v2, Section 2.1). -/
def Nseq {n : Nat} (G : SimpleGraph n) (t : Nat) : QProb :=
  match n with
  | 0 => QProb.one
  | m + 1 =>
    match t with
    | 0 => QProb.zero
    | t' + 1 =>
      QProb.divNat
        (finSum (m + 1) (fun v => Nseq (deleteClosedNhd G v) t'))
        (m + 1)
        (Nat.succ_pos m)
termination_by n
decreasing_by
  exact remOrder_lt G v

/-- Conjecture 5.2 order at threshold `t`: `P(N^seq(G) ≤ t) ≤ P(N^stat(G) ≤ t)`. -/
def SeqDominatesStatAt {n : Nat} (G : SimpleGraph n) (t : Nat) : Prop :=
  QProb.Le (Nseq G t) (Nstat G t)

/-- First-order stochastic dominance `N^stat(G) ≤_st N^seq(G)` across all thresholds `t`. -/
def SeqDominatesStat {n : Nat} (G : SimpleGraph n) : Prop :=
  ∀ t : Nat, SeqDominatesStatAt G t

/-- Conjecture 5.2 (`\label{conj:grado3}`) of Higuita-Diaz, Lopez, and Roldan-Correa
(`arXiv:2611.14718v2`). -/
def Conjecture52 : Prop :=
  ∀ (n : Nat) (G : SimpleGraph n), maxDegreeLe3 G → SeqDominatesStat G

def graphOfEdges {n : Nat} (edges : List (Nat × Nat)) : SimpleGraph n where
  adj u v := decide (u ≠ v) && (edges.contains (u.val, v.val) || edges.contains (v.val, u.val))
  symm u v := by simp [ne_comm, Bool.or_comm]
  loopless v := by simp

def F3Edges : List (Nat × Nat) :=
  [(0, 1), (0, 2), (0, 3), (1, 4), (2, 8), (3, 12), (4, 5),
   (5, 6), (5, 7), (6, 13), (8, 9), (9, 10), (9, 11), (10, 14)]

def F3 : SimpleGraph 15 := graphOfEdges F3Edges

/-- The unit at index `i` is numbered `L,h,R,a,b` at positions `5*i` through `5*i+4`.
Rooting at the first left leaf gives the bridge parent of each later left leaf. -/
def chainParent (v : Nat) : Nat :=
  if v % 5 = 0 then v - 3
  else if v % 5 = 3 then v - 2
  else v - 1

private theorem chainParent_lt {v : Nat} (hv : v ≠ 0) : chainParent v < v := by
  unfold chainParent
  split <;> first | omega | split <;> omega

def Fm (m : Nat) : SimpleGraph (5 * m) where
  adj u v := decide ((u.val ≠ 0 ∧ v.val = chainParent u.val) ∨
    (v.val ≠ 0 ∧ u.val = chainParent v.val))
  symm u v := by simp [or_comm]
  loopless v := by
    simp only [or_self, decide_eq_false_iff_not]
    exact fun ⟨h0, heq⟩ => (Nat.ne_of_lt (chainParent_lt h0)) heq.symm

theorem F3_isTree : IsTree F3 := by sorry

theorem F3_maxDegreeLe3 : maxDegreeLe3 F3 := by sorry

theorem F3_Nstat : QProb.Eq (Nstat F3 6) ⟨1, 55, by decide⟩ := by sorry

theorem F3_Nseq : QProb.Eq (Nseq F3 6) ⟨64, 3375, by decide⟩ := by sorry

theorem conj52_disproof_F3 : ¬ Conjecture52 := by sorry

theorem infinite_family_Fm_disproof (m : Nat) (hm : 3 ≤ m) :
    IsTree (Fm m) ∧ maxDegreeLe3 (Fm m) ∧
    QProb.Lt (Nstat (Fm m) (2*m)) (Nseq (Fm m) (2*m)) ∧ ¬SeqDominatesStat (Fm m) := by sorry

end SubcubicConj52
