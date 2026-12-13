#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
xelatex -interaction=nonstopmode -halt-on-error Lab5_PreReport_Shamsaei.tex
xelatex -interaction=nonstopmode -halt-on-error Lab5_PreReport_Shamsaei.tex
