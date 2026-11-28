module
public import SubcubicConj52

public section

namespace SubcubicConj52

theorem fifteen_vertex_counterexample :
    ∃ g : SimpleGraph 15,
      (∀ u v, g.adj u v =
        (decide (u ≠ v) && (F3Edges.contains (u.val, v.val) || F3Edges.contains (v.val, u.val)))) ∧
      IsTree g ∧ maxDegreeLe3 g ∧ QProb.Eq (Nstat g 6) ⟨1, 55, by decide⟩ ∧
      QProb.Eq (Nseq g 6) ⟨64, 3375, by decide⟩ ∧ QProb.Lt (Nstat g 6) (Nseq g 6) :=
  ⟨F3, fun _ _ => rfl, F3_isTree, F3_maxDegreeLe3, F3_Nstat, F3_Nseq, F3_strict_violation⟩

theorem tree_chain_counterexamples (m : Nat) (hm : 3 ≤ m) :
    ∃ g : SimpleGraph (5 * m),
      (∀ u v, g.adj u v =
        decide ((u.val ≠ 0 ∧ v.val = chainParent u.val) ∨
          (v.val ≠ 0 ∧ u.val = chainParent v.val))) ∧
      IsTree g ∧ maxDegreeLe3 g ∧
      QProb.Lt (Nstat g (2*m)) (Nseq g (2*m)) ∧ ¬SeqDominatesStat g :=
  ⟨Fm m, fun _ _ => rfl, infinite_family_Fm_disproof m hm⟩

end SubcubicConj52
