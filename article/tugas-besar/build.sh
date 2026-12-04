#!/usr/bin/env bash
# Membangun artikel tugas besar (PDF dan DOCX) dari satu sumber Markdown.
# Butuh pandoc >= 3, xelatex (TeX Live, font TeX Gyre Termes). Jalankan: bash build.sh
set -euo pipefail
cd "$(dirname "$0")"
pandoc artikel_tugas_besar.md -o artikel_tugas_besar.pdf --pdf-engine=xelatex \
  --lua-filter=template/gaya.lua --resource-path=.:../.. -V colorlinks=true -V urlcolor=black -V linkcolor=black
pandoc artikel_tugas_besar.md -o artikel_tugas_besar.docx --lua-filter=template/gaya.lua \
  --reference-doc=template/reference.docx --resource-path=.:../.. --number-sections
python3 template/rapikan_docx.py artikel_tugas_besar.docx
echo "Selesai: artikel_tugas_besar.pdf dan artikel_tugas_besar.docx"
