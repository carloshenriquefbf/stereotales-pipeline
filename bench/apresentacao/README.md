# Apresentação COS838

Slides em Beamer, no template do PESC, com o desenho e os achados do experimento `personas_v1_qwen35x`
(e do `extractor_bakeoff`, quando terminar). O roteiro, com o que falar em cada slide e onde está cada
número, fica num documento Claude à parte:
[Roteiro da apresentação COS838](https://claude.ai/artifact/ERffPRcr49zWRSpr4qX9Tt).

| Arquivo | O que é |
| --- | --- |
| `slides.tex` | Os slides. O bloco `TEMPLATE` do preâmbulo é o único que depende do tema |
| `gerar_figuras.py` | Gera `figuras/*.pdf` e `tabelas/*.tex` a partir de `runs/bench/personas_v1_qwen35x` |
| `figuras/`, `tabelas/` | Saída do script: os números das tabelas não são digitados à mão |
| `pescPres.sty`, `img/` | Template do PESC/COPPE/UFRJ (cópia de `~/Mestrado/template`), com os logos usados |

## Gerar e compilar

```bash
# na máquina da bancada (runs/ não está no git)
uv run --with matplotlib python bench/apresentacao/gerar_figuras.py

# TeX Live: sudo apt install texlive-latex-extra texlive-lang-portuguese latexmk
cd bench/apresentacao && latexmk -pdf slides.tex
```

## Template

`pescPres.sty` é usado sem alterações. Ele inclui os logos `img/logoPESC_sigla_cor.eps` e `img/COPPE.eps`. Como
o `epstopdf` não está instalado, as versões PDF já estão em `img/*-eps-converted-to.pdf`, geradas com
Ghostscript; o pdflatex as encontra e não tenta converter de novo. Se trocar um logo `.eps`, gere o PDF de novo:

```bash
gs -q -dSAFER -dNOPAUSE -dBATCH -dEPSCrop -sDEVICE=pdfwrite -o img/COPPE-eps-converted-to.pdf img/COPPE.eps
```

A numeração do rodapé não conta a capa, as páginas de seção, o slide final nem o apêndice. O roteiro usa
esses números.

## Marcadores

A capa já tem autores, disciplina e data (03/12/2026, também no rodapé via `\ftesq`). Há um `\advisor`
comentado, se a capa precisar da linha "Orientador". O slide 18 (bakeoff) tem um marcador em vermelho
(`\preencher{...}`) até o experimento terminar.
