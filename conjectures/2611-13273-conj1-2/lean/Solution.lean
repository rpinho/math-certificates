module
public import Dichrom

public section

namespace Dichrom

theorem endpoint (D : Digraph n) (hn : 2 ≤ n) :
    (polynomial D.acyclic (vertices n)).eval ((n : Rat) - 1) / ((n : Rat) - 1)^n ≤
      (polynomial D.acyclic (vertices n)).eval (n : Rat) / (n : Rat)^n :=
  theoremB D hn _ _ Rat.le_refl (by grind)

end Dichrom
