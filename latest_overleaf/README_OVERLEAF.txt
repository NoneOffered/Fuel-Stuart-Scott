# Overleaf compile instructions

## Main manuscript
1. Set **Main document** to `main.tex`
2. Compiler: **pdfLaTeX**
3. Build: pdfLaTeX → BibTeX → pdfLaTeX × 2

The main article includes flowsheet figures, mass-balance tables, compositional data, LHV equations and the sensitivity-parameter table in the Methodology and Results sections.

## Supplementary Information
1. Menu → **Main document** → select `supplementary_information.tex`
2. Recompile (pdfLaTeX × 2; no bibliography)

Contains SI-1 through SI-4 only (yield adjustment, energy balance, equipment sizing, expenditure breakdowns).

## Local build (Windows)
```powershell
.\compile.ps1
```

## Files
- `main.tex` — Elsevier elsarticle manuscript (integrated tables/figures)
- `supplementary_information.tex` — SI-1 to SI-4
- `references.bib` — bibliography
- `Images/` — all figure PDFs
