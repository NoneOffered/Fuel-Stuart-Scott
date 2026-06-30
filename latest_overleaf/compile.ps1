# Build main manuscript and supplementary information PDFs.
# Requires: pdflatex, bibtex (MiKTeX or TeX Live)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Invoke-Latex {
    param([string]$JobName)
    pdflatex -interaction=nonstopmode $JobName.tex | Out-Null
}

Write-Host "Building main.tex ..."
Invoke-Latex "main"
bibtex main | Out-Null
Invoke-Latex "main"
Invoke-Latex "main"

Write-Host "Building supplementary_information.tex ..."
Invoke-Latex "supplementary_information"
Invoke-Latex "supplementary_information"

Write-Host "Done: main.pdf and supplementary_information.pdf"
