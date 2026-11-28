module
public import Gamma

public section

namespace Gamma

/-- Some 20-edge graph on 11 vertices remains connected after deleting any
two vertices, admits no proper two-coloring, and has a chromatic polynomial
with value zero and derivative minus two at two. For order 11, the signed
half derivative at two is the derivative divided by two. -/
theorem counterexample :
    ∃ g : SimpleGraph11, ∃ p : Poly, g.edges.length = 20 ∧
      ThreeConnected g ∧ ¬ Bipartite g ∧
      (∀ k : Nat, (coloringCount g k : Int) = eval p k) ∧
      eval p 2 = 0 ∧ eval (deriv p) 2 = -2 :=
  ⟨G, chiG, twenty_edges, three_connected, not_bipartite,
    chromatic_poly_matches_colorings, chi_at_two, deriv_at_two⟩

end Gamma
