# Credits and review scope

Charles Weill (#405, [cweill/c47-lower-bound@0f9cffe](https://github.com/cweill/c47-lower-bound/tree/0f9cffe50585f3d41cac46055f739dba47931c71)) found the 3,537-atom periodic measure used here, defined the certificate format and wrote the checker script in that repository. This round keeps his atoms and all of his masses. It adds witness rectangles and moves atom positions and the two periods. His unmodified checker returns the identical fraction on the round-10 certificate.

André Röhrig (#392) found the 452-atom measure that Weill grew his measure from, by reweighting and moving the atoms of my round 9.

My round 9 (Ricardo Pinho, #350, [c47/round9](../round9/)) supplied the exact verifier, the rejection controls and the finite-instance check used unchanged here, and the 452-atom measure that Röhrig started from.

T. S. Tomar (Tejasvi Singh Tomar) supplied [v5, Section 6, Lemma 6.2](https://doi.org/10.5281/zenodo.23716077), following Yongxi Lin's periodic construction and finite truncation-and-smearing argument. The smoothing step is due to J. M. Aldaz (2000, Lemma 1.1), as Tomar notes.

No Weill, Röhrig or Tomar search code was used. Weill's checker was run unmodified as one of the checks; it is not shipped in this packet.

Models: Claude Opus 5.5 via Claude Code produced the search, certificate, check_c47.py and original package. GPT-6.1 Sol via Codex prepared the round-9 checkers. The current clean-room AI referee used OpenAI gpt-6.2-astra. The earlier referee used Claude Opus 5.5 in a separate context. Both reports and their caveats are described in [referee/README.md](referee/README.md).
