# Reproduce the finite certificate

From the packet root, verify the file manifest. Clone Demirbas’s public repository outside the packet. The driver uses an empty scratch directory and rebuilds all three executables from source. The release run used macOS on Apple silicon, Apple Clang, GCC with OpenMP, Python 3 and BSD time. The script accepts a Python executable through the PYTHON environment variable.

```sh
shasum -a 256 -c SHA256SUMS
git clone https://github.com/factory-ahmet-demirbas/ramsey-multiplicity-k7-certificate ../demirbas-source
git -C ../demirbas-source checkout --detach 96c3554b6814bbf17e08622dfa592dd310fefcc8
./replay.sh ../demirbas-source ../c89d-replay
cat ../c89d-replay/validation/comparison.json
```

The driver sets its absolute niceness to 10 and uses the referee’s original layout in scratch. It checks the candidate hash and the public control and counter source hashes. The referee’s table builder reconstructs all 1024 probabilities and integer labels. Each colour traversal runs alone under BSD time with up to seven worker threads. The Walsh count uses one thread. Counter B traverses both colours in full, using its original OpenMP root loop. The upstream source stays in its own checkout.

The three computations start from the same literal certificate. The referee C counter groups cliques by edge types and counts ordered multiplicities with the first label fixed. Counter B emits a polynomial for each support size k. Its rooted support-set coefficient is divided by k to obtain the anchored coefficient. The Walsh expansion uses row characters and their orthogonality. The comparison expands its signed coefficients, checks the two colour polynomials against the archived histograms and evaluates each pair at the stated rational probability. Fraction arithmetic checks the common density, the upward rounding, both comparison margins and the change at half the fractional weight.

The control inputs are the public Demirbas table and the first-round table. The comparison reconstructs Van Horn’s posted W, G and switched-background rule and checks equality at every offset before comparing the control output to the published rational. The supplemental oracle test below regenerates the original small cases in scratch and compares histograms. Its final line should read `FAILS 0`.

```sh
nice -n 10 python3 ../c89d-replay/referee/src/test_small.py
```

For an arithmetic replay in seconds, run `python3 -I compare.py --archived` from the packet root. It reads the saved native outputs and type tables and repeats the exact-fraction comparisons. A full traversal also checks how those coefficients were obtained. All certificate comparisons are deterministic. There is no training split, holdout or statistical uncertainty in these finite integer counts.
