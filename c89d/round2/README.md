# A step graphon for the Ramsey multiplicity of K₇

C89d is the smallest limiting fraction of seven-vertex sets that are monochromatic in a red–blue colouring of a complete graph. Each step graphon supplies an upper bound through finite blow-ups. [Tao’s definition](https://teorth.github.io/optimizationproblems/constants/89d.html)

The rigorous upper bound **C89d ≤ 0.661372438711 × 2⁻²⁰** rounds the graphon density upward (compare.py).

The rigorous finite count gives `410772098688477720185298624471708176278037964674947754939602037671447954915921/651260528778402413872494412259190680594242433907567184349108634448523080104952201216`, or **0.661372438710972072…** in units of 2⁻²⁰ (compare.py). The improvements below use the exact comparison fractions before any rounding.

| Earlier construction | Published ceiling | Exact coefficient begins | Decrease in the same units |
| --- | ---: | ---: | ---: |
| [Matt Van Horn, open PR #495](https://github.com/teorth/optimizationproblems/pull/495) | 0.6614986139 | 0.661498613829962759636… | 0.000126175118990687… (rigorous, compare.py) |
| [Ahmet Demirbas, merged table row](https://github.com/teorth/optimizationproblems/pull/462) | 0.6825446529 | 0.682544652839519560677… | 0.021172214128547488… (rigorous, compare.py) |

Van Horn supplied the switching. This round puts red probability 17163/957296 on the 256 odd-parity differences on its blue side and uses the pure switching everywhere else. The W offsets return to red and the G offsets to blue. The producer’s Walsh expansion, Demirbas’s support-clique counter B and the clean-room AI referee’s C counter compute the same rational. The table asterisk reflects the current review status.

[Construction and proof](PROOF.md) · [Certificate](cert/construction_c89d_r2.json) · [Reproduction](REPRODUCE.md) · [Referee](referee/REFEREE.md) · [Credits](CREDITS.md) · [Prior art](PRIOR_ART.md)
