#!/usr/bin/env bash
# Genera build/tesis.docx a partir de las fuentes LaTeX de la memoria.
# Requisitos: Docker (imágenes texlive/texlive:latest y pandoc/core:latest) y Python 3.
# Uso, desde la raíz del repositorio o desde cualquier carpeta:
#   bash herramientas/generar-word.sh
set -euo pipefail
export MSYS_NO_PATHCONV=1

DIR_HERR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ_POSIX="$(cd "$DIR_HERR/.." && pwd)"
if pwd -W >/dev/null 2>&1; then
  RAIZ="$(cd "$RAIZ_POSIX" && pwd -W)"
else
  RAIZ="$RAIZ_POSIX"
fi
PY="$(command -v python3 || command -v python)"
TEXLIVE="texlive/texlive:latest"
PANDOC="pandoc/core:latest"

cd "$RAIZ_POSIX"
mkdir -p build/word-src/figs build/word-pdf

echo "[1/6] Compilando el PDF de referencia en build/word-pdf"
docker run --rm -v "$RAIZ:/w" -w /w "$TEXLIVE" sh -c \
  "latexmk -pdf -interaction=nonstopmode -outdir=build/word-pdf tesis.tex >/dev/null 2>&1 || true; test -f build/word-pdf/tesis.aux"

echo "[2/6] Preprocesando las fuentes"
"$PY" -I "$RAIZ/herramientas/word_preproc.py" prep "$RAIZ"

echo "[3/6] Renderizando figuras TikZ y la autorización"
docker run --rm -v "$RAIZ:/w" -w /w/build/word-src/figs "$TEXLIVE" sh -c '
  fallos=0
  for f in fig-*.tex; do
    [ -e "$f" ] || continue
    b="${f%.tex}"
    if pdflatex -interaction=nonstopmode -halt-on-error "$f" >/dev/null 2>&1; then
      gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=png16m -r200 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 \
        -sOutputFile="$b.png" "$b.pdf"
    else
      echo "  ERROR al compilar $f"; fallos=$((fallos+1))
    fi
  done
  pagina=""
  for p in 1 2 3 4 5 6 7 8; do
    if gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=txtwrite -dFirstPage=$p -dLastPage=$p -sOutputFile=- ../../word-pdf/tesis.pdf 2>/dev/null | grep -q "AUTORIZACI"; then pagina=$p; break; fi
  done
  if [ -n "$pagina" ]; then
    gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=png16m -r150 -dTextAlphaBits=4 -dGraphicsAlphaBits=4 \
      -dFirstPage=$pagina -dLastPage=$pagina -sOutputFile=autorizacion.png ../../word-pdf/tesis.pdf
    echo "  autorización: página $pagina del PDF"
  fi
  rm -f fig-*.aux fig-*.log
  echo "  figuras con error: $fallos"
'
"$PY" -I "$RAIZ/herramientas/word_preproc.py" final "$RAIZ"

echo "[4/6] Preparando el documento de referencia"
docker run --rm -v "$RAIZ:/data" -w /data "$PANDOC" \
  -o build/word-src/ref-base.docx --print-default-data-file reference.docx
"$PY" -I "$RAIZ/herramientas/word_preproc.py" ref "$RAIZ"

echo "[5/6] Convirtiendo con pandoc"
docker run --rm -v "$RAIZ:/data" -w /data "$PANDOC" \
  build/word-src/tesis-word.tex \
  -f latex -t docx \
  --top-level-division=chapter --number-sections \
  --lua-filter=herramientas/word-filtro.lua \
  --citeproc --bibliography=Referencias.bib --csl=herramientas/ieee.csl \
  -M lang=es-MX -M link-citations=true -M reference-section-title= \
  --reference-doc=build/word-src/referencia.docx \
  --resource-path=. \
  -o build/tesis.docx

echo "[6/6] Ajustes finales"
"$PY" -I "$RAIZ/herramientas/word_preproc.py" post "$RAIZ"

tam=$(wc -c < build/tesis.docx)
imgs=$("$PY" -I -c "import zipfile,sys;print(sum(1 for n in zipfile.ZipFile(sys.argv[1]).namelist() if n.startswith('word/media/')))" build/tesis.docx)
echo "Listo: build/tesis.docx ($tam bytes, $imgs imágenes)"
