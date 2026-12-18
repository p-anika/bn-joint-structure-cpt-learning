"""bnjoint: reusable code for joint Bayesian-network structure + CPT-type learning.

Modules
-------
config       shared file paths and constants (number of states, scoring2a settings)
io           read BN-data.csv; write the `.dat` file that scoring2a reads
gobnilp_io   read a GOBNILP log (parent sets, objective) and a .bnsl score file
cpt_scores   BIC of the three CPT types (STD, MLR, OLR), convergence flags, the tie rule
structures   read an adjacency-matrix CSV (bnlearn) and a reference table; compare per node;
             write bnlearn model strings; put two CPT-type results side by side
network_scores  whole-network BIC (table-only, two-stage); per-family BIC cross-check

The map of how these modules and the scripts fit together is in
`docs/code-guide/ARCHITECTURE.md`.
"""
