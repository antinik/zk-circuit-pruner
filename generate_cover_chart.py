#!/usr/bin/env python3
"""
Generates high-resolution 1200x630 cover banner for zk-circuit-pruner
(Giveth / Gitcoin Grants / GitHub social preview).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(12, 6.3), dpi=100)
fig.patch.set_facecolor("#0f172a")
ax.set_facecolor("#1e293b")

circuits = [
    "MiMC-7 S-Box\n(BN254 .r1cs)",
    "Poseidon Round\n(t=3, x^5)",
    "Merkle Path\n(Depth-8 Gadget)",
    "Under-Constrained\nMiter Audit",
]
baseline = [128, 342, 512, 256]
pruned = [76, 218, 338, 148]

x = np.arange(len(circuits))
width = 0.34

bars1 = ax.bar(x - width / 2, baseline, width, label="Original R1CS Constraints", color="#64748b", edgecolor="#94a3b8", linewidth=1)
bars2 = ax.bar(x + width / 2, pruned, width, label="Pruned R1CS (Symmetric + Trivial Removed)", color="#10b981", edgecolor="#34d399", linewidth=1)

ax.set_ylabel("Number of R1CS Constraints", color="#f8fafc", fontsize=12, fontweight="bold")
ax.set_title("zk-circuit-pruner: Symmetry-Aware Binary .r1cs Compression", color="#f8fafc", fontsize=17, fontweight="bold", pad=28)
plt.suptitle("Zero-Dependency Circom .r1cs Optimizer & Determinism Checker  |  Lean 4 Verified (M253, M266, M272)", color="#94a3b8", fontsize=11, y=0.91)

ax.set_xticks(x)
ax.set_xticklabels(circuits, color="#e2e8f0", fontsize=11, fontweight="bold")
ax.tick_params(axis="y", colors="#cbd5e1", labelsize=10)
ax.set_ylim(0, 600)
ax.grid(axis="y", linestyle="--", alpha=0.25, color="#94a3b8")
for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)
for spine in ("left", "bottom"):
    ax.spines[spine].set_color("#475569")

for b1, b2, orig, pr in zip(bars1, bars2, baseline, pruned):
    pct = round((1.0 - pr / orig) * 100.0, 1)
    ax.text(b1.get_x() + b1.get_width() / 2, orig + 10, f"{orig}", ha="center", va="bottom", color="#cbd5e1", fontsize=10, fontweight="bold")
    ax.text(b2.get_x() + b2.get_width() / 2, pr + 10, f"{pr}\n(-{pct}%)", ha="center", va="bottom", color="#34d399", fontsize=10, fontweight="bold")

leg = ax.legend(frameon=True, facecolor="#0f172a", edgecolor="#475569", fontsize=11, loc="upper left")
for text in leg.get_texts():
    text.set_color("#f8fafc")

fig.text(0.5, 0.02, "https://github.comantinik/zk-circuit-pruner   •   Zenodo DOIs: 10.5281/zenodo.25135896 | 10.5281/zenodo.25253226 | 10.5281/zenodo.25255111", ha="center", color="#64748b", fontsize=9.5)
plt.tight_layout(rect=[0.02, 0.05, 0.98, 0.88])
plt.savefig("zk_circuit_pruner_cover.png", dpi=100)
print("Saved zk_circuit_pruner_cover.png (1200x630)")
