#!/bin/sh
# Converte em contornos o texto das figuras geradas pelo matplotlib.
# As fontes DejaVu embutidas nelas referenciam o glifo .notdef, proibido no
# PDF/A-2b (veraPDF, cláusula 6.2.11.8); a remoção da função de transferência
# evita a chave /TR (cláusula 6.2.5). A aparência das figuras não muda.
# Uso (na imagem texlive, dentro de text/figuras): sh contorna_fontes_pdfa.sh fig1.pdf fig2.pdf ...
set -e
for f in "$@"; do
    gs -q -dNOPAUSE -dBATCH -dSAFER -sDEVICE=pdfwrite -dNoOutputFonts \
        -dCompatibilityLevel=1.7 -sOutputFile="$f.tmp" \
        -c "<< /TransferFunctionInfo /Remove >> setdistillerparams" -f "$f"
    mv "$f.tmp" "$f"
done
