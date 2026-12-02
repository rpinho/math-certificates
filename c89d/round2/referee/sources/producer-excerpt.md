## Exact bound

The monochromatic K₇ density of the construction is the following rational number. Sampling points from its 1024 equal parts and colouring edges independently with the prescribed probabilities gives this upper bound on the asymptotic Ramsey multiplicity constant.

```text
410772098688477720185298624471708176278037964674947754939602037671447954915921
/ 651260528778402413872494412259190680594242433907567184349108634448523080104952201216
```

Multiplying by 2²⁰ gives **0.661372438710972072239054326120618941804…**, improving the exact round-one coefficient **0.661498613829962759636…** by **0.000126175118990687396952…**, or **0.01907413%**. The margin below the printed target is 0.000126175119027927760946… in the same units. Both differences are stored as exact fractions with the ordered table. [Construction and exact margins](cert/construction_c89d_r2.json) · [Verification result](cert/check_256.json)

## Construction

Label the parts by ten-bit integers. The red probability between parts `i` and `j` depends only on `z = i XOR j`. Bit 0 is least significant. Start with round one's pure switching of the elliptic quadratic colouring.

1. Compute `Q = (z0*z1) XOR (z2*z3) XOR (z4*z5) XOR (z6*z7) XOR (z8 OR z9)`.
2. Set `S = 1` if each of the four pair XORs `z0 XOR z1`, …, `z6 XOR z7` equals `1 − z8`. Otherwise set `S = 0`.
3. Assign red probability 1 if `Q XOR S = 0`. Among the remaining differences, assign red probability **17163/957296** when the low eight bits have odd parity, and 0 when they have even parity.

This gives 496 hard red, 272 hard blue and 256 fractional differences. The within-part probability is red 1. Blue probabilities are the complements. The rational weight approximates the minimum along this one-parameter family.

