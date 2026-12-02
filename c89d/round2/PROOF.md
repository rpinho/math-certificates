# From the difference table to the Ramsey bound

Let $G=\mathbb F_2^{10}$. Give each of its 1024 elements a part of measure $1/1024$. For two parts indexed by $x,y$, use red probability $q(x\oplus y)$ and complementary blue probability. Take bit zero to be least significant. All additions in $Q$ are modulo two.

- $Q(z)=\sum_{i=0}^{3} z_{2i}z_{2i+1}+(z_8\lor z_9)$.
- $S(z)=1$ precisely when all four pair XORs equal $1-z_8$. Put $h(z)=Q(z)\oplus S(z)$.
- If $h(z)=0$, set $q(z)=1$. If $h(z)=1$, set $q(z)=p=17163/957296$ for odd parity among bits zero through seven and $q(z)=0$ for even parity.

The table has 496 hard red entries (including zero), 272 hard blue entries and 256 fractional entries. The rule determines all entries of the symmetric kernel. The [literal densities and integer labels](cert/construction_c89d_r2.json) allow both representations to be checked against the rule.

## Blow-ups and the first moment

For $N=1024m$, take $m$ vertices in each block. Colour edges within a block red. Between blocks draw each edge colour independently with the prescribed probability. For seven distinct vertices with block labels $b_1,\ldots,b_7$, the probability of a monochromatic clique is

$$
F(b)=\prod_{i<j} q(b_i\oplus b_j)+\prod_{i<j}\bigl(1-q(b_i\oplus b_j)\bigr).
$$

Several vertices can belong to one block. Such an edge contributes one to the red product and zero to the blue product. Sampling seven vertices with replacement gives i.i.d. uniform block labels. Conditional on distinct vertices this gives the ordered sample without replacement. The collision probability is at most $\binom{7}{2}/N$, so the expected monochromatic fraction for a uniformly sampled seven-set differs from $t=\mathbb E F$ by at most that amount.

Some colouring has at most its expected monochromatic fraction. The minimum fraction at size $n$ is nondecreasing in $n$ by averaging over all induced colourings on $n-1$ vertices, and is bounded by one. Its limit along $1024m$ is therefore the constant on Tao’s page. Taking $m\to\infty$ gives $C_{89d}\le t$. This is the argument in [section (a) of the referee report](referee/REFEREE.md).

## The finite count

Translation by the first label fixes it at zero without changing any difference. The other six labels range over all $1024^6$ ordered tuples, with repetition. On each colour’s support group these tuples by the number of fractional edges. Write $R_e,B_e$ for their integer counts. The density is exactly

$$
t=1024^{-6}\sum_{e=0}^{12}\left(R_e p^e+B_e(1-p)^e\right).
$$

| Fractional edges | Red tuples | Blue tuples |
| ---: | ---: | ---: |
| 0 | 339896958976 | 4211343360 |
| 1 | 2816810680320 | 0 |
| 2 | 15138375598080 | 0 |
| 3 | 48136370257920 | 0 |
| 4 | 101850430832640 | 0 |
| 5 | 153203606814720 | 0 |
| 6 | 169464621957120 | 58958807040 |
| 7 | 140863434915840 | 0 |
| 8 | 87099719024640 | 0 |
| 9 | 38018686648320 | 0 |
| 10 | 10719657984000 | 158379540480 |
| 11 | 1740248186880 | 0 |
| 12 | 178197626880 | 176876421120 |

Substitution gives the following ordinary density.

```text
410772098688477720185298624471708176278037964674947754939602037671447954915921/651260528778402413872494412259190680594242433907567184349108634448523080104952201216
```

Multiplication by 2²⁰ gives 0.661372438710972072239054326120618941804… . Rounding this coefficient upward gives 0.661372438711. The finite sum is exact for the step graphon. The inequality for the limiting minimum follows from the blow-ups above.

The referee enumerates support cliques containing zero and sums their positive vertex multiplicities up to seven. For multiplicities $m_u$, the number of ordered assignments with the anchor fixed is $6!/((m_0-1)!\prod_{u\ne0}m_u!)$. Demirbas’s counter B also accounts for repeated blocks by multiplicity. The producer instead sums binary characters over the row labels. Their native outputs are reduced to the same two polynomials in [the comparison script](compare.py). The producer’s local-minimum claim was outside the referee’s scope and is unnecessary for the upper bound.
