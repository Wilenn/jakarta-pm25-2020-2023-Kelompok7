#!/usr/bin/env bash
# Membangun PDF artikel dari sumber Markdown. Butuh pandoc (>=3) dan xelatex (TeX Live)
# dengan font TeX Gyre. Jalankan dari folder article/:  bash build_article.sh
set -euo pipefail
cd "$(dirname "$0")"
pandoc artikel_final.md -o artikel_final.pdf --pdf-engine=xelatex \
  --resource-path=.:.. -V colorlinks=true -V linkcolor=aksen -V urlcolor=aksen
echo "Selesai: article/artikel_final.pdf"
