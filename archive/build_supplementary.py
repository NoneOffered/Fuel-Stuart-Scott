"""Build supplementary_information.tex from IEEE appendix content."""
from pathlib import Path

base = Path(__file__).resolve().parent
lines = (base / "latex" / "main.tex").read_text(encoding="utf-8").splitlines()
body = "\n".join(lines[667:1245])

# Figure paths and labels
body = body.replace("Images/FlowsheetFirstHalf.pdf", "FlowsheetFirstHalf.pdf")
body = body.replace("Images/FlowsheetSecondHalf.pdf", "FlowsheetSecondHalf.pdf")
body = body.replace(
    r"\label{fig:placeholder}",
    r"\label{fig:flowsheet-first}",
    1,
)
body = body.replace(
    r"\label{fig:placeholder}",
    r"\label{fig:flowsheet-second}",
    1,
)

# Section renames (SI-1 … SI-7)
renames = [
    (
        r"\section{Flowsheet Model} \label{app:model:overview}",
        "\\section{SI-1: Aspen Plus flowsheet details}\n\\label{si:flowsheet}",
    ),
    (
        r"\section{Elemental Mass Balance} \label{app:elem:mass:balance}",
        "\\section{SI-2: Elemental mass balance calculations}\n\\label{si:massbalance}",
    ),
    (
        r"\section{Compositional Data \& Fuel Energies} \label{app:comp:data}",
        "\\section{SI-3: Feedstock compositional data and fuel energies}\n\\label{si:composition}",
    ),
    (
        r"\section{Ash \& Char Handling} \label{app:char+yield}",
        "\\section{SI-4: Yield-adjustment method for ash and waste lignin}\n\\label{si:ashchar}",
    ),
    (
        r"\section{Mass \& Energy Balance} \label{app:mass:e:balance}",
        "\\section{SI-5: Energy balance tables}\n\\label{si:energybalance}",
    ),
    (
        r"\section{Reactor \& Filter sizing} \label{app:reactor:sizing}",
        "\\section{SI-6: CAPEX equipment sizing and scaling}\n\\label{si:reactorsizing}",
    ),
    (
        r"\section{Complete Expenditure Breakdowns} \label{app:breakdown:squared}",
        "\\section{SI-7: OPEX assumptions and full expenditure breakdowns}\n\\label{si:expenditure}",
    ),
]
for old, new in renames:
    body = body.replace(old, new)

body = body.replace("°", r"\textdegree{}")

body = body.replace(r"\cite{LHV:formula}", "(Demirbas, 2007; see main text)")
body = body.replace(r"\begin{table*}", r"\begin{table}")
body = body.replace(r"\end{table*}", r"\end{table}")

# Drop commented-out junk at end of original appendices
if "% \\section{Proof" in body:
    body = body.split("% \\section{Proof")[0].rstrip()

preamble = r"""%% Supplementary Information — Fuel submission
%% Compile: pdflatex supplementary_information.tex (x2)
\documentclass[12pt,a4paper]{article}

\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[british]{babel}
\usepackage{graphicx}
\usepackage{amsmath}
\usepackage{booktabs}
\usepackage{float}
\usepackage{geometry}
\usepackage{hyperref}
\usepackage{caption}
\usepackage{pdflscape}
\usepackage{adjustbox}
\usepackage{textcomp}

\geometry{margin=2cm}
\graphicspath{{Images/}}

\hypersetup{hidelinks}
\captionsetup{font=small,labelfont=bf}

\title{\textbf{Supplementary Information}\\[0.75em]
\large Techno-economic and carbon-intensity assessment of lignin--methanol oil production for marine fuel applications}
\author{Stuart Scott, A. Smallbone, Neal Morgan, A. Caiazzo}
\date{}

\begin{document}
\maketitle

\noindent This document supports the main manuscript submitted to \textit{Fuel}. Sections SI-1--SI-8 provide Aspen flowsheet detail, mass and energy balances, compositional data, yield-adjustment methods, equipment sizing, and full economic breakdowns referenced in the main text.

\tableofcontents
\newpage

"""

si8 = r"""
\section{SI-8: Full sensitivity-analysis data}
\label{si:sensitivity}

Sensitivity of minimum selling price (MSP), carbon intensity and energy return on investment (EROI) to lignin price, methanol price, solvolysis yield, methanol recovery efficiency, feedstock ash content, biomethanol fraction and steam utility choice is reported in the main manuscript (Figs.~5--7 and associated discussion).

\begin{table}[h]
\centering
\caption{Parameters varied in sensitivity analysis (see main text for plots).}
\label{tab:si-sens-summary}
\small
\begin{tabular}{ll}
\toprule
\textbf{Parameter} & \textbf{Base-case range explored} \\
\midrule
Lignin price & Waste and technical feedstock cost uncertainty \\
Methanol price & Grey and biomethanol market values \\
Solvolysis yield (CLO) & 40--63.75~wt\% (scenario bounds) \\
Methanol recovery ($B_8$, $B_9$) & 85--95\% \\
Feedstock ash & 2--10~wt\% \\
Biomethanol fraction & 0--100\% \\
Process steam & Natural gas vs.\ biogas \\
CAPEX & $-30\%$ to $+50\%$ uncertainty \\
\bottomrule
\end{tabular}
\end{table}

\end{document}
"""

out = preamble + body + si8
for path in [base / "supplementary_information.tex", base / "overleaf_project" / "supplementary_information.tex"]:
    path.write_text(out, encoding="utf-8")
    print(f"Wrote {path} ({len(out.splitlines())} lines)")
