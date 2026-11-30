#!/bin/bash
# SPDX-License-Identifier: MIT
# Export the soft-goods parts of a skin variant (default: folitomo) to stl/variants/<variant>/.
# The printed parts, clasp and head mechanism are identical for every variant, so only the soft parts differ:
#   soft_head (head ball without the round fleece ears), fol_ear_L/R (leaf ears), fol_sprout, fol_bud, fol_tail.
# Then: python3 scripts/folitomo_check.py ; TOMO_VARIANT=folitomo python3 scripts/sim_v01.py && TOMO_VARIANT=folitomo python3 scripts/fit_audit.py
#       blender -b -P scripts/render_blender.py -- --final --variant folitomo
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
V="${1:-folitomo}"
OS="${OPENSCAD:-$(command -v openscad || true)}"; [ -n "$OS" ] || { echo "set OPENSCAD=/path/to/openscad" >&2; exit 1; }
mkdir -p "stl/variants/$V"
pids=()
for p in soft_head fol_ear_L fol_ear_R fol_sprout fol_bud fol_stache_L fol_stache_R fol_stache_knot fol_brow_L fol_brow_R fol_tail fol_collar fol_collar_band; do
  "$OS" -D "part=\"$p\"" -D "variant=\"$V\"" -D yaw=0 -D tilt=0 -D armL=0 -D armR=0 -o "stl/variants/$V/$p.stl" cad/evokin_v01.scad >/dev/null 2>&1 & pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
# one STL per collar leaf (the Blender build needs each leaf's own frame for its vein texture); NLEAF from the variant (22)
mkdir -p "stl/variants/$V/collar"; rm -f "stl/variants/$V/collar/"*.stl
pids=()
NLEAF=$("$OS" -D 'part="fol_collar_n"' -D "variant=\"$V\"" -o /tmp/_n.stl cad/evokin_v01.scad 2>&1 | sed -n 's/.*COL_LEAVES = \([0-9]*\).*/\1/p')
for k in $(seq 0 $((NLEAF-1))); do
  ( "$OS" -D 'part="fol_collar_leaf"' -D "leaf=$k" -D "variant=\"$V\"" -o "stl/variants/$V/collar/leaf_$(printf %02d $k).stl" cad/evokin_v01.scad >/dev/null 2>&1 || rm -f "stl/variants/$V/collar/leaf_$(printf %02d $k).stl" ) & pids+=($!)
  if (( (k+1) % 8 == 0 )); then for pid in "${pids[@]}"; do wait "$pid"; done; pids=(); fi
done
for pid in "${pids[@]}"; do wait "$pid"; done
ls -la "stl/variants/$V" | head -20; echo "collar leaves: $(ls stl/variants/$V/collar | wc -l)"
