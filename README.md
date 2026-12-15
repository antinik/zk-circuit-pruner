# zk-circuit-pruner

Zero-dependency Python CLI tool for direct binary Circom/iden3 (`.r1cs`) and JSON R1CS constraint deduplication, commutative symmetry pruning (\(A \cdot B = C \iff B \cdot A = C\)), and deterministic SHA-256 equivalence certificate generation.

## Formal Verification Grounding
- **ZK Arithmetic Circuit Complexity (`M253`):** `10.5281/zenodo.25135896`
- **Lex-Leader Symmetry Breaking Soundness (`M266`):** `10.5281/zenodo.25253226`
- **Cube-and-Conquer UNSAT Partition Soundness (`M272`):** `10.5281/zenodo.25255111`

## Quick Start
```bash
# Run built-in BN254 254-bit binary .r1cs benchmark
python3 zk_pruner.py

# Prune an existing Circom .r1cs or JSON constraint file
python3 zk_pruner.py circuit.r1cs
```

## License & Public Goods Funding
Released under the **MIT License** as open-source public goods infrastructure for Zero-Knowledge circuit efficiency (Gitcoin Grants / Giveth / Drips).
