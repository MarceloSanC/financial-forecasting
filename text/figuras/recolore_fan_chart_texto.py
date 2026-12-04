"""Versão do fan chart para o texto do TCC, com as faixas em cores opacas bem separadas.

A banca achou a figura original (oos_fan_chart.pdf, saída do pipeline com proveniência em
oos_fan_chart.json) difícil de ler: as três faixas eram o mesmo azul com transparências
de 12%, 24% e 36%, e os retornos realizados, em cinza escuro, encobriam a mediana.
Este script não muda nenhum dado nem traço, só cores:
  - faixas de 96%, 80% e 50% (e as amostras na legenda) viram três azuis opacos em
    degraus nítidos; como são desenhadas de fora para dentro, cada uma cobre a de fora;
  - a mediana vira azul-marinho;
  - o retorno realizado vira um cinza mais claro, para não encobrir mediana e faixas.
O original continua intacto; o texto inclui oos_fan_chart_texto.pdf.

Rodar a partir de text/figuras/:
    uv run --no-project --with pymupdf python recolore_fan_chart_texto.py
"""

import re

import pymupdf

SOURCE = "oos_fan_chart.pdf"
TARGET = "oos_fan_chart_texto.pdf"
BLUE = rb"0\.1647058824\s+0\.4705882353\s+0\.8392156863"  # #2a78d6, cor do TFT
# Estado gráfico da faixa -> cor opaca. /A2-/A4: faixas nos painéis; /A6-/A8: legenda.
BANDS = {b"2": "d9e8f8", b"3": "9fc6ee", b"4": "5b9be0"}
LEGEND = {b"6": b"2", b"7": b"3", b"8": b"4"}
MEDIAN = "0b2559"
OBSERVED = b"0.62 G"  # era 0.3019607843 G (#4d4d4d)
EXPECTED = {"faixas": 6, "legenda": 3, "mediana": 3, "observado": 3}


def _rgb(hex_color: str) -> bytes:
    return " ".join(f"{int(hex_color[i : i + 2], 16) / 255:.4f}" for i in (0, 2, 4)).encode()


def main() -> None:
    doc = pymupdf.open(SOURCE)
    page = doc[0]
    band = re.compile(rb"/A([234]) gs\s+" + BLUE + rb" rg\s+1 j 0 G\s+" + BLUE + rb"\s+rg")
    legend = re.compile(rb"/A([678]) gs " + BLUE + rb" rg((?:\s+\S+ [jw])*\s+0 G\s+)" + BLUE + rb"\s+rg")
    median = re.compile(BLUE + rb"(\s+)RG")
    observed = re.compile(rb"0\.3019607843 G")
    counts = dict.fromkeys(EXPECTED, 0)
    for xref in page.get_contents():
        s = doc.xref_stream(xref)
        s, n = band.subn(lambda m: b"/A5 gs\n" + _rgb(BANDS[m.group(1)]) + b" rg 1 j 0 G " + _rgb(BANDS[m.group(1)]) + b" rg", s)
        counts["faixas"] += n
        s, n = legend.subn(
            lambda m: b"/A5 gs " + _rgb(BANDS[LEGEND[m.group(1)]]) + b" rg" + m.group(2) + _rgb(BANDS[LEGEND[m.group(1)]]) + b" rg", s
        )
        counts["legenda"] += n
        s, n = median.subn(lambda m: _rgb(MEDIAN) + m.group(1) + b"RG", s)
        counts["mediana"] += n
        s, n = observed.subn(OBSERVED, s)
        counts["observado"] += n
        doc.update_stream(xref, s)
    if counts != EXPECTED:
        raise SystemExit(f"esperava {EXPECTED}, achei {counts}: a figura mudou?")
    doc.save(TARGET, garbage=3, deflate=True)


if __name__ == "__main__":
    main()
