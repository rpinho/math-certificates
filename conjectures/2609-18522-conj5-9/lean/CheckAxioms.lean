module
/-
  CheckAxioms.lean
  Prints the kernel axiom dependencies of every main theorem and control in Sumfree2Conj59.lean.
-/
public import Sumfree2Conj59

@[expose] public section


#print axioms inSeq_le
#print axioms inSeq_gt
#print axioms inSeq_iff_exists_seq
#print axioms seq_greedy_step
#print axioms IsMinimalPeriodicity.unique
#print axioms periodic_mask_characterization
#print axioms certify_sequence
#print axioms S4_11_inSeq_iff
#print axioms S4_11_seq_eq
#print axioms S4_11_minimal
#print axioms S4_11_global_minimality
#print axioms S4_11_witness_prefix
#print axioms S4_11_no_period_9
#print axioms S4_11_preperiod_10_fails
#print axioms conj5_disproof_S4_11
#print axioms S5_10_inSeq_iff
#print axioms S5_10_seq_eq
#print axioms S5_10_minimal
#print axioms S5_10_global_minimality
#print axioms S5_10_witness_prefix
#print axioms S5_10_preperiod_7_not_minimal
#print axioms S5_10_preperiod_5_fails
#print axioms S5_10_doubled_period_not_minimal
#print axioms conj9_disproof_S5_10
#print axioms S1_3_minimal
#print axioms S1_2_minimal
#print axioms S2_3_minimal
#print axioms S4_12_minimal_and_conj5_agrees
