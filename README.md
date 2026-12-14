# Do bubbles form in a market of identical LLM traders?

An experimental asset market in the style of Smith, Suchanek & Williams (1988), traded only by copies of the same large language model (Claude Sonnet 5.5). An independent hobby research project, not peer-reviewed.

- 📄 Paper (English): [`paper/paper_en.pdf`](paper/paper_en.pdf)
- 📄 논문 (한국어): [`paper/paper_ko.pdf`](paper/paper_ko.pdf)

In 80 markets and 4,000 trader calls, no bubbles formed. The paper explains why, along with the full design, results, limitations and deviations from the original plan.

## Repository

```
docs/      Frozen plan document, trader prompts, literature notes
notes/     Lab notebook (append-only)
scripts/   Market engine, experiment runner, analysis, figures, paper build
runs/      Market states
results/   Analysis outputs
paper/     Paper sources, figures and PDFs
```

Raw call logs are not included because they contain personal account information. To reproduce the analysis and figures, see Appendix D of the paper.

## AI use

This study was directed by the researcher, who set the research question and the study's principles, approved the design and the main experiment, and reviewed the paper and directed its revisions. Claude Code was used as a research agent for implementation, execution, analysis and drafting. See the "AI use statement" in the paper for details.

## License

Code: MIT ([`LICENSE`](LICENSE)). Paper, figures, notebook and documents: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).