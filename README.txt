Elsevier Fuel manuscript — submitted 19 August 2026

Compile on Overleaf
  Main document: main.tex
  Compiler: pdfLaTeX  (pdfLaTeX → BibTeX → pdfLaTeX × 2)

  For the SI, switch the main document to supplementary_information.tex and recompile.

Local build (Windows, MiKTeX/TeX Live)
  .\compile.ps1

Files
  main.tex                         submitted manuscript
  supplementary_information.tex    SI-1 to SI-4 (unchanged from 9 July)
  supplementary_information.pdf    last local SI PDF
  reference.bib                    local bibliography (see note below)
  compile.ps1                      local build script
  submission\                      cover letter, highlights, portal copy-paste pack
  archive\                         older drafts and Overleaf exports

Bibliography note
  The 19 August Overleaf zip did not include the .bib file. The manuscript
  calls \bibliography{reference}. reference.bib here is the 9 July local copy.
  These cite keys were added later and may only exist on Overleaf:
  BiocharDemonstrator2025, Lucian2017, Mazumder2020, Nadarajah2024,
  Saba2019, Shackley2011.
  Re-export reference.bib from Overleaf if you need a full local recompile.
