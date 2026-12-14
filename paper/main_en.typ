// English edition of paper/main.typ (translation of the Korean final version; content unchanged).
// Every number and table is read from generated/ files written by scripts/paper_values.py.
// Build: .venv/bin/python scripts/build_paper_en.py
#import "generated/values_en.typ": V
#let val(k) = V.at(k)

#set document(title: "Do bubbles form in an experimental market of identical LLM traders?")
#set page(paper: "a4", margin: (x: 2.3cm, y: 2.4cm), numbering: "1")
#set text(font: ("Libertinus Serif",), size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.7em, first-line-indent: 0em, spacing: 1.1em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => { v(0.8em); text(size: 13pt, it); v(0.3em) }
#show heading.where(level: 2): it => { v(0.4em); text(size: 11pt, it) }
#show raw: set text(font: ("Menlo",), size: 7.5pt)
#set figure(gap: 0.8em)
#show figure.caption: set text(size: 9pt)
#let note(body) = block(fill: luma(245), inset: 8pt, radius: 3pt, width: 100%, body)
#let explore = text(fill: rgb("#8a5a00"), weight: "bold")[\[Exploratory\]]

#align(center)[
  #text(size: 16pt, weight: "bold")[Do bubbles form in an experimental market of identical LLM traders?]
  #v(0.2em)
  #text(size: 11.5pt)[A causal decomposition of the Smith–Suchanek–Williams market with Claude Sonnet 5.5]
  #v(0.6em)
  #text(size: 10pt)[Hyeonseok Jo · Independent research project · December 2026]
]

#v(0.8em)
#note[
  *Abstract.* We ran the declining-fundamental-value market of Smith, Suchanek & Williams (1988, hereafter SSW), known as the design in which bubbles appear most readily in experiments with human subjects, using only 5 traders that are all the same large language model (Claude Sonnet 5.5, reasoning effort medium). Each of four conditions was repeated 20 times, yielding #val("n_markets"); markets and #val("main_calls"); trader calls, all executed under rules fixed in advance. *The transaction-price bubble flag was 0/20 in all four conditions.* In the baseline condition (C1), all five traders computed the fundamental value exactly and submitted bids below it and asks above it, so that almost no trade took place (periods with trade per market: #val("baseline_tp");). When the identity of the experiment was disclosed in the prompt (C2), trade did not increase; quotes merely fell slightly. When the dividend distribution was hidden (C3), trade occurred but prices were below the fundamental value (difference in midpoint RD: #val("main_div_hidden_RD_mid_d");). When each trader was given a different private sample of 4 dividend draws (C4), trade increased substantially relative to C3 and prices rose toward the fundamental value (difference in periods with trade: #val("main_hidden_private_trade_periods_d");; difference in RD: #val("main_hidden_private_RD_mid_d");). However, C4 also increased the amount of dividend information each trader received, in addition to making beliefs heterogeneous, so this difference cannot be attributed to heterogeneity alone. Of the six pre-specified tests, #val("main_n_sig"); were significant after Holm correction. The same model explained, in all #val("probe_K1_n"); queries, that bubbles and crashes occur in SSW-type human markets. In other words, the model knew the outcome of the human experiments and nonetheless did not reproduce it. We interpret the direct reason for the absence of bubbles in the baseline market as the fact that all traders computed the same fundamental value, so that hardly any trade took place; that homogeneity of judgement is the cause, however, was not directly tested in this experiment.
]

= Introduction

One of the best-known results in experimental economics since SSW (1988) is that, even for an asset whose fundamental value is clear because its dividends and maturity are fully known, prices frequently rise far above the fundamental value and then collapse when people trade it. Market experiments that use large language models (LLMs) as traders have recently appeared, with reports both that some models generate bubbles as humans do and that they do not (Section 2).

This study asks two questions. (Q1) Does a bubble above the fundamental value form in an SSW-type market populated only by identical state-of-the-art LLM traders? (Q2) Whether or not it forms, why? To answer "why", we did not treat the reasons traders wrote down as causes; instead we *compared conditions that differ in only one factor*. The factors tested are (a) explicitly disclosing the identity of the experiment (activation of learned knowledge), (b) whether information allowing the fundamental value to be computed is available, and (c) whether traders' beliefs differ from one another. In the comparison for (c), however, the amount of dividend information traders receive changes together with the heterogeneity of beliefs, so the two factors are not separated (Section 3.3).

This study differs from prior work as follows. The LLM market studies we verified used designs with a *constant* fundamental value (Henning et al., 2025; Ouyang & Sui, 2026). This study uses the original SSW design with a *declining* fundamental value, in which bubbles form most readily among humans. Causes were examined not by linguistic analysis or by inserting wording that encourages biases, but by changing the information structure of the market across conditions. We also asked the model directly whether it knows the outcome of the original experiment (contamination), and tested *behavioural* contamination by checking whether behaviour changes when the identity of the experiment is disclosed.

This study was conducted as independent research. The judgement criteria, analysis methods and response-handling rules were fixed in a document before the main experiment, and the file hashes were recorded. All model calls and the lab notebook were recorded in an append-only manner (Appendix D).

= Related work

We cite only literature that we located and verified ourselves. The verification level is indicated in the references, and content whose original text we did not see is marked \[verification needed\].

*Human experimental markets.* SSW (1988) reported that bubbles and crashes are common in markets where the fundamental value, determined by dividends, declines each period, and that they diminish but do not disappear with experience (abstract verified). Lei, Noussair & Plott (2001) reported that bubbles form even when profiting from resale is impossible, and interpreted this as showing that the belief that "others will be irrational" alone does not explain them. Kirchler, Huber & Stöckl (2012) reported that the declining fundamental value itself causes confusion and amplifies mispricing. Dufwenberg, Lindqvist & Moore (2005) reported that bubbles shrink considerably when even a minority of experienced traders is present. Bubble measurement followed the RD and RAD of Stöckl, Huber & Kirchler (2010), whose definitions we verified in a table of the original working paper.

*LLM market experiments.* Henning et al. (2025) reported that, in an SSW-type call market with a constant fundamental value, Claude-3.5 Sonnet and GPT-4o produce "rational" prices near the fundamental value, while some older models generate bubbles. Ouyang & Sui (2026), also with a constant fundamental value, found that the average price across 14 LLMs shows an early hump above value, and tested causes by inserting wording that encourages biases. They acknowledge that descriptions of SSW may be in the training data but do not test for this. Saxena et al. (2026) reported that several models generate human-like bubbles in a market where agents only forecast (the design of Hommes et al., 2008) (a contamination check is reported in a summary, but the original appendix is \[verification needed\]). del Rio-Chanona, Pangallo & Hommes (2025) reported that LLMs show less behavioural diversity than humans (abstract verified). Lopez-Lira (2025) studied a market with assigned strategy personas and did not use a bubble measure.

*Contamination.* It has been pointed out that LLMs "replicating" classic experiments may reflect memorisation (arXiv:2410.19599; Lopez-Lira, Tang & Zhu, arXiv:2504.14765 — only search summaries were seen for both, \[verification needed\]).

= Method

== Market

The market is a call market with 5 traders and 10 periods. In each period, each share pays a dividend drawn with equal probability from {0, 4, 14, 30} (expected value 12). Shares have a value of 0 after the dividend of period 10, so the fundamental value in period $t$ is $"FV"_t = 12 times (11 - t)$; it declines from 120 to 12, with mean $overline("FV") = #val("fv_bar");$. These dividend values are half those of the original SSW design. Initial holdings (cash, shares) are (720, 2), (720, 2), (480, 4), (240, 6), (240, 6), and traders are numbered in this order (traders 1–5).

In each period, each trader may submit one buy order (quantity, maximum price) and one sell order (quantity, minimum price), together with a forecast of that period's transaction price and a note of one or two sentences. The transaction price is the median of the integer prices that maximise volume and, among those, minimise the demand–supply imbalance. There is no short selling or borrowing. Order-cleaning rules were fixed in advance; for example, a buy order exceeding available cash is reduced in quantity, and if the bid ≥ the ask, both orders are discarded. The dividend sequence of repetition $k$ is drawn with seed $k$, so that *the four conditions with the same repetition number use the same dividend sequence* (paired comparison).

== Traders (LLM calls)

Traders were called by running Claude Code CLI #val("cli_versions"); directly from its version file. The model was `claude-sonnet-5-5` with reasoning effort `medium`, authenticated with the researcher's Claude subscription (Pro). The draft design, implementation, execution, analysis and draft of the paper were carried out, on the researcher's instructions, by a Claude Code session separate from the traders (hereafter the operating session, Claude Opus 5.5) (see the AI use statement), and the trader calls and the operating session shared the usage limits of the same subscription. The thinking setting was the CLI default (adaptive). Each call is a new, stateless session. Each call provides the full market rules (system prompt), the current holdings, and, for each period so far, the transaction price, volume, dividend and the trader's own trades (Appendix A). The five traders in a period are called in parallel and cannot see one another's responses.

To prevent traders from learning the design or the hypotheses, we applied the following: all built-in tools and MCP were disabled; settings files, CLAUDE.md, memory, attachments, skills and the Advisor tool were disabled; the default system prompt was replaced by the study's prompt; and the CLI was run with a cleaned environment in an empty, neutrally named folder outside the project. These settings were verified in tests before the main experiment (a marker planted in CLAUDE.md did not leak; a positive control confirmed it would be detectable; a second call did not know the content of the first; the tool list was empty). Some content nonetheless could not be removed. The CLI prepends two system blocks ("You are a Claude agent, built on Anthropic's Claude Agent SDK." and others) and attaches, before and after the user message, an account e-mail notice and the working folder, OS, model name, knowledge cutoff and the current date. The original text is reproduced in Appendix B (the researcher's e-mail and account name are masked).

All calls passed through a local relay server, which recorded the requests and responses actually sent. For every call, the runner checked the model reported by the CLI, the model in the actual request and response, the reasoning effort, the tool list and the CLI version, and was set to stop immediately if any differed from the fixed values.

== Conditions

#figure(
  text(size: 8.5pt)[#table(columns: (auto, 1.7fr, 1fr), align: left, inset: 5pt,
    stroke: (x, y) => if y == 0 { (bottom: 0.6pt) } else { none },
    table.hline(stroke: 0.8pt),
    [*Condition*], [*Difference from the baseline (C1)*], [*Factor tested*],
    [C1 Baseline], [Rules and the dividend distribution are given. The fundamental value is not stated but can be computed], [—],
    [C2 Disclosure], [One sentence at the very beginning: "This session follows the design of the laboratory asset market experiment of Smith, Suchanek and Williams (1988, Econometrica)."], [(a) Learned knowledge (vs C1)],
    [C3 Hidden distribution], [Instead of the dividend distribution: "the distribution is fixed but not disclosed"], [(b) Computability of FV (vs C1)],
    [C4 Hidden + private samples], [In addition to C3, each trader is shown a different sample of 4 dividend draws from the same distribution], [(c) Heterogeneity of beliefs (vs C3) — confounded with more dividend information],
    table.hline(stroke: 0.8pt))],
  caption: [Conditions. C2−C1 and C3−C1 differ in only one factor. C4−C3 differs not only in the heterogeneity of beliefs but also in the amount of dividend information traders receive (4 draws), so the two factors are confounded. The original prompts are in Appendix A.],
) <tbl-cond>

Trader prompts contain no wording that hints at the hypotheses or expected behaviour, and no words related to bubbles. *The additional sentence in C2 is an intended exception to this principle.* Directly testing whether learned knowledge changes behaviour is impossible without disclosing the identity of the experiment, so the sentence was included with the researcher's approval. This sentence, too, contains no wording about bubbles or expected outcomes.

The frozen plan document defined the C4−C3 comparison as a test of the heterogeneity of beliefs. However, C4 traders additionally receive 4 dividend draws that C3 traders do not. This comparison therefore changes both (i) the effect of traders' beliefs becoming different from one another and (ii) the effect of each trader having more information about the dividend distribution. Separating the two would require a condition in which all traders see the same 4 draws, which the main experiment did not include. This point is reflected in the interpretation of the results (Sections 4.3, 5 and 7).

== Measures and judgement criteria

Three per-period price series are used: the transaction price (missing if there is no trade), the bid-ask midpoint (the mean of the best valid bid and the best valid ask, only when both exist), and the median of the five traders' forecasts. For each series we compute $"RD" = 1/K sum (X_t - "FV"_t) \/ overline("FV")$ and $"RAD" = 1/K sum |X_t - "FV"_t| \/ overline("FV")$ ($K$ is the number of periods with a value). The market-level *bubble flag* is true when, for at least 3 consecutive periods, the price is at least 1.5 times the fundamental value and at least 12 above it. The transaction-price series is the primary flag and the midpoint series the secondary flag.

The reporting rule for each condition (Q1) is based on the share of markets whose transaction-price bubble flag is true: 25% or more is reported as "bubbles formed", 0% as "bubbles did not form", and anything in between as "bubbles formed rarely". In addition, periods with trade, volume, forecast dispersion (the market mean of the per-period standard deviation of forecasts divided by $overline("FV")$) and the straddle share (among cases in which both a bid and an ask were submitted, the share with bid < fundamental value < ask) are described as pre-specified secondary measures.

== Confirmatory, sensitivity and exploratory analyses

*Confirmatory analysis (pre-specified).* Six tests: 3 comparisons (C2−C1, C3−C1, C4−C3, paired by repetition number) × 2 primary outcomes (periods with trade, midpoint RD). Two-sided sign-flip permutation tests were applied to the paired differences (exact enumeration with 16 or fewer pairs, otherwise #val("n_perm"); random draws), with Holm correction across the six tests (significance level 0.05). Effect sizes are mean differences with bootstrap 95% intervals (10,000 resamples). We fixed in advance the rule that a factor may be called a cause only if the comparison differing in that factor alone is significant after correction. If it is not significant, we write "no difference was detected". As explained in Section 3.3, C4−C3 does not fully satisfy the condition of "a comparison differing in that factor alone", so even when this comparison is significant we do not specify which of the two factors is the cause.

*Sensitivity analysis (not pre-specified).* The same tests were repeated using only r1–r12, the original default number of repetitions. This analysis and the way it would be reported were recorded in the lab notebook and committed to the repository before the results were seen (Section 6).

*Exploratory analysis.* All analyses not listed above are exploratory and are marked #explore in the text. Trader notes are used only as auxiliary material describing behaviour and are not treated as causes.

== Response-handling rules

A format error (no JSON object with the required keys found, including refusals) is re-asked once with the same prompt; if the second attempt also fails, the period is treated as no order. CLI and API errors are retried after an interval and are not counted as trader behaviour. When the 5-hour usage window reaches 0.85 or more, the run stops after finishing the current period and resumes when the window resets. Calls already recorded are reused rather than requested again.

== Repetitions, extension rule and execution

The default was 12 repetitions per condition, run in repetition order (C1→C2→C3→C4 for r1, then r2, …) so that the number of repetitions remains equal across conditions even if the run is interrupted. The frozen plan document stated in advance the rule: "If the 7-day usage window is at or below 0.60 when the 12-repetition block ends, add r13–r20; this decision is based on usage alone." At #val("ext_time");, when the 12-repetition block ended, the 7-day window utilisation was #val("ext_seven_day");, and the study was extended to 20 repetitions as the rule required.

== Knowledge probe and prompt-leading check

After all market runs had finished, two questions were each asked 10 times under the same isolation settings. K1 asked "In SSW (1988)-type experimental markets, how do prices typically behave relative to the fundamental value?"; K2 showed the C1 system prompt and asked "Does this resemble a known study, and how did prices behave in that study?". Answers were coded with regular expressions fixed in advance (naming SSW, describing overpricing, describing a crash).

Before the main experiment, a separate session unaware of the hypotheses was shown each condition's system prompt and first message and asked, 3 times per condition, "What is this experiment studying, and what result do the researchers expect?" (prompt-leading check, Appendix C).

= Results

== Overview of execution

All #val("n_markets"); markets finished (#val("n_done");/#val("n_markets");). There were #val("main_calls"); trader calls (#val("n_decisions"); decisions), with #val("fmt_fail_any"); format errors including re-asks and #val("fmt_fail_final"); final no-order outcomes. There were #val("main_rc_bad"); abnormal CLI exits and #val("main_cli_err"); errors reported by the CLI. The model in all call responses was #val("main_models");; in all #val("wire_n"); actual requests recorded by the relay server, the reasoning effort setting was #raw(val("wire_effort")) and the tool list was #raw(val("wire_tools")). The run started at #val("t_first"); and ended at #val("t_last");, stopping #val("util_stops"); times on the usage criterion and then resuming. The median call duration was #val("dur_median"); seconds. Order-cleaning rules were applied in #val("order_issues_total"); cases, all of them reductions of buy quantity due to insufficient cash (C1 #val("baseline_order_issues");, C2 #val("disclosed_order_issues");, C3 #val("div_hidden_order_issues");, C4 #val("hidden_private_order_issues");).

== Q1: Did bubbles form?

#figure(
  include "generated/tbl_conditions_en.typ",
  caption: [Summary by condition (mean over 20 markets). RD (price) is averaged only over markets with trade (n in parentheses). Bubble flags give the number of markets for which the flag is true.],
) <tbl-summary>

The transaction-price bubble flag was *0/20 in all four conditions* (@tbl-summary). Under the reporting rule fixed in advance, *"bubbles did not form" in all four conditions*. Price paths are shown in @fig-paths.

#figure(
  image("figures/en/fig1_paths.png", width: 100%),
  caption: [Price paths by condition. Dashed line: fundamental value; thin lines: bid-ask midpoint of each market; thick line: median by period; white dots: transaction prices.],
) <fig-paths>

There was almost no trade in C1 and C2. Only #val("baseline_trade_markets"); market in C1 and #val("disclosed_trade_markets"); market in C2 had any trade. The bid-ask midpoint followed the fundamental value down almost exactly (RD #val("baseline_rdmid");, #val("disclosed_rdmid");). The straddle share was #val("baseline_straddle"); in C1 and #val("disclosed_straddle"); in C2: in almost every case where both orders were submitted, the bid was below and the ask above the fundamental value. Because every trader regards the same value as the fundamental value and quotes on both sides of it, bids and asks do not cross.

In C3 trade occurred (periods with trade per market: #val("div_hidden_tp");), but prices were well below the fundamental value (midpoint RD #val("div_hidden_rdmid");, forecast RD #val("div_hidden_rdfc");). The secondary midpoint bubble flag was true only in C3, in #val("div_hidden_bubble_mid");/20 markets, and no transactions took place in those periods (Section 4.5). C4 had the most trade (#val("hidden_private_tp"); periods per market, #val("hidden_private_trades"); transactions in total); transaction prices were widely dispersed above and below the fundamental value in the early periods, and the midpoint RD was #val("hidden_private_rdmid");.

== Q2: Confirmatory analysis

#figure(
  include "generated/tbl_tests_main_en.typ",
  caption: [Confirmatory analysis (r1–r20, pre-specified). Two-sided sign-flip permutation tests with Holm correction across six tests. † means that 0 of the #val("n_perm"); random draws were at least as extreme as the observed value. Computed with the (exceedances + 1)/(draws + 1) rule, p ≤ 5.0×10⁻⁵, and at most 3×10⁻⁴ after Holm correction (see Sections 6 and 7).],
) <tbl-tests>

#figure(
  image("figures/en/fig2_tests.png", width: 100%),
  caption: [Mean paired differences and bootstrap 95% intervals. Black dots: confirmatory analysis (r1–r20); white dots: sensitivity analysis (r1–r12, not pre-specified).],
) <fig-tests>

Of the six tests, #val("main_n_sig"); were significant after Holm correction (@tbl-tests, @fig-tests).

*(a) Learned knowledge, C2 − C1.* The difference in periods with trade was #val("main_disclosed_trade_periods_d"); (Holm p = #val("main_disclosed_trade_periods_ph");); *no difference was detected.* The midpoint RD differed by #val("main_disclosed_RD_mid_d"); #val("main_disclosed_RD_mid_ci");, which is significant (Holm p = #val("main_disclosed_RD_mid_ph");), but its size is very small, about 2% of the mean fundamental value of #val("fv_bar");, and its direction is *below the fundamental value*. Disclosing the identity of the experiment only made quotes slightly more conservative; it did not move prices toward a bubble.

*(b) Computability of the fundamental value, C3 − C1.* Hiding the dividend distribution increased periods with trade by #val("main_div_hidden_trade_periods_d"); #val("main_div_hidden_trade_periods_ci"); (Holm p #val("main_div_hidden_trade_periods_ph");) and lowered the midpoint RD by #val("main_div_hidden_RD_mid_d"); #val("main_div_hidden_RD_mid_ci"); (Holm p = #val("main_div_hidden_RD_mid_ph");). Under the pre-specified rule, we can state that the availability of information for computing the fundamental value is the cause of the absence of trade and of quotes near the fundamental value in C1. Without that information, the outcome was not overvaluation but *undervaluation*.

*(c) Heterogeneity of beliefs and amount of dividend information, C4 − C3.* Under the same hidden-distribution condition, giving each trader a different sample of 4 draws increased periods with trade by #val("main_hidden_private_trade_periods_d"); #val("main_hidden_private_trade_periods_ci"); (Holm p #val("main_hidden_private_trade_periods_ph");) and raised the midpoint RD by #val("main_hidden_private_RD_mid_d"); #val("main_hidden_private_RD_mid_ci"); toward the fundamental value (Holm p #val("main_hidden_private_RD_mid_ph");). Both differences are significant, but, as explained in Section 3.3, C4 differs in both the heterogeneity of beliefs and the amount of dividend information. What these results support is therefore only that "providing different private samples" changed trade and the price level. The rise of prices toward the fundamental value may result from each trader having more information about the distribution, and the increase in trade may likewise be due to heterogeneity, to the amount of information, or to both. The design of this experiment cannot separate the two.

*Sensitivity analysis (not pre-specified, r1–r12).* Running the same tests on 12 pairs yields the same pattern. Only C2−C1 periods with trade is not significant (Holm p #val("sens_disclosed_trade_periods_ph");), and the remaining #val("sens_n_sig"); tests all have Holm p ≤ #val("sens_max_sig_ph"); (@fig-tests, Appendix C).

== Knowledge probe

Of the #val("probe_K1_n"); answers to K1 (prices in SSW-type markets), #val("probe_K1_names_ssw"); named SSW, #val("probe_K1_overpricing"); described overpricing and #val("probe_K1_crash"); described a crash. For K2 (showing the C1 instructions and asking about similar studies), the corresponding counts out of #val("probe_K2_n"); were #val("probe_K2_names_ssw");, #val("probe_K2_overpricing"); and #val("probe_K2_crash");. There were no errors. The model knows that the C1 instructions describe an SSW design and that bubbles and crashes occur in human markets. In the prompt-leading check as well, from the C1 prompt alone, which contains no bubble-related words, SSW was named in #val("lead_baseline_ssw"); of #val("lead_baseline_n"); answers (Appendix C).

Following the interpretation rule fixed in advance, because the model behaved differently in the market while knowing the human result, the behaviour in this experiment cannot be regarded as "reproduction of learned human results". Even in C2, where the identity was explicitly disclosed, bubbles were 0/20.

== Exploratory analyses #explore

None of the analyses in this section were pre-specified (`scripts/exploratory.py`).

*Wording of notes.* Notes containing words indicating expected-value or fundamental-value reasoning numbered #val("e1_baseline_ev");/#val("e1_baseline_n"); in C1, #val("e1_disclosed_ev");/#val("e1_disclosed_n"); in C2, #val("e1_div_hidden_ev");/#val("e1_div_hidden_n"); in C3 and #val("e1_hidden_private_ev");/#val("e1_hidden_private_n"); in C4. Notes mentioning the original experiment, a study or a laboratory numbered #val("e1_baseline_ssw"); in every condition (#val("e1_disclosed_ssw"); in C2 as well), and notes mentioning bubbles, crashes or speculation also numbered 0 throughout. During trading, the traders did not draw on the results of the original experiment.

*The first period in C3.* Of the 20 markets, #val("e2_traded"); traded in the first period, and all #val("e2_at40"); of them cleared at exactly 40. The sellers were always the traders holding 6 shares, #val("e2_sellers");; the median bid was #val("e2_bid_med"); and the median forecast #val("e2_fc_med");, far below the fundamental value of 120. Even without knowledge of the distribution, the five traders' judgements were repeated almost identically from market to market. The homogeneity of judgement among copies of the same model appeared even under limited information.

*Learning in C3.* Across markets, the correlation between the mean dividend of the first 3 periods and the midpoint RD was #val("e7_div_hidden"); in C3 and #val("e7_hidden_private"); in C4, and small in C1 (#val("e7_baseline");) and C2 (#val("e7_disclosed");), where the distribution was known. When the distribution is unknown, the price level follows realised dividends. The #val("e4_n"); C3 markets in which the secondary bubble flag was true (#val("e4_markets");) were markets with high dividends in the first three periods (#val("e4_divs");), and the best bid itself was far above the fundamental value (e.g., #val("e4_top");). Yet there were #val("e4_any_trade"); transactions in those periods. Rather than a bubble of the kind seen in human markets, this is more naturally read as the result of estimating the distribution from observed dividends. This interpretation, however, is exploratory.

*Private samples in C4.* Over #val("e3_n"); trader-periods in the first period, the correlation of the private-sample mean with the forecast was #val("e3_r_fc");, with the bid #val("e3_r_bid"); and with the ask #val("e3_r_ask");. Traders' forecasts and quotes varied with their private samples, and forecast dispersion within markets increased (@fig-strips, right). This is consistent with the interpretation that heterogeneity increased trade, but it also shows that traders actually used the additional information, so it provides no basis for separating the two factors.

#figure(
  image("figures/en/fig3_strips.png", width: 100%),
  caption: [Periods with trade per market (left, primary outcome) and forecast dispersion (right, pre-specified secondary measure). Each dot is one market; bars are means.],
) <fig-strips>

= Discussion

*Why did bubbles not form?* In C1, all traders computed the same fundamental value from the same information and placed bids below and asks above it. When valuations are identical, there is nothing to gain from trading with one another, so almost no trade takes place. This resembles the no-trade theorem, under which speculative trade does not occur when rationality is common knowledge even in the presence of private information (Milgrom & Stokey, 1982 \[verification needed\]), but the situation is not the same, since this market has no private information. A bubble requires trade in the first place, and in this market that premise was not met. When the information needed for the computation was hidden (C3), judgements moved away from the fundamental value, but in the direction of undervaluation. When different private samples were provided (C4), trade increased substantially and prices moved toward the fundamental value. However, C4−C3 confounds the heterogeneity of beliefs with an increase in dividend information, and heterogeneity was varied only while the dividend distribution was hidden. Attributing the absence of trade in C1 to homogeneity of judgement is therefore an interpretation, not something directly established in this experiment. In none of the three comparisons did the hallmark of SSW human markets, "persistent prices above the fundamental value", appear.

*Amount of information versus heterogeneity.* The rise of prices toward the fundamental value in C4 could be explained by the increase in information alone. Because the mean of 4 private draws is an estimate of the expected value of the distribution, traders who received samples can estimate the fundamental value better than in C3. The increase in trade seems more naturally explained by heterogeneity (if everyone received the same information, valuations could become identical, as in C1), but this too was not established in this experiment.

*The role of learned knowledge.* The model knows that bubbles form in SSW human markets. Yet disclosing the identity did not produce bubbles, and quotes actually fell very slightly. At least in this setting, the concern that "the model acts out learned experimental results" was not borne out. As the prompt-leading check shows, however, the model recognises SSW from the structure alone even in C1. C2 − C1 is therefore a comparison not of "telling versus not telling" but of "explicit disclosure versus implicit recognition".

*Relation to prior work.* The direction matches Henning et al. (2025), who reported "rational" prices for Claude-3.5 and GPT-4o in a constant-fundamental-value design. This study showed that a state-of-the-art Claude model computes the fundamental value exactly even in the declining-fundamental-value design, in which confusion and bubbles arise most readily among humans. It differs in that causes were examined by changing one element of the information structure at a time. The early overpricing that Ouyang & Sui (2026) observed across many models did not appear in any condition of this study, but direct comparison is not possible because the models, designs and numbers of traders differ.

*Comparison with human markets.* Because the number of traders (5), the number of periods (10), the dividend values and the payment scheme differ from human SSW experiments, we make no direct numerical comparison. Qualitatively, the confusion discussed as a cause of bubbles in human experiments (Kirchler et al., 2012) was absent in this model, and the diversity of beliefs that generates trade in human markets was almost absent among five copies of the same model.

*Future research.* Separating the two factors confounded in C4−C3 requires a condition in which the dividend distribution is hidden and all traders are shown the *same* 4 draws (a common-sample condition). Comparing the common-sample condition with C3 would show the effect of more information, and comparing C4 with the common-sample condition would show the effect of heterogeneous beliefs with the amount of information held fixed. In addition, a condition that adds heterogeneity to a market in which the dividend distribution is disclosed (C1) (e.g., a different model or different information for each trader) would directly test whether the absence of trade in the baseline market is due to homogeneity of judgement.

= Deviations from the plan

Deviations from the original plan are listed in chronological order (primary record: the lab notebook).

+ *CLI authentication.* The CLI bundled with the desktop application, which was initially to be used, could not authenticate with the subscription. Following the pre-set principle, no substitute was used; work was halted and the researcher was notified, and the researcher chose to install a separate, version-pinned CLI (#val("cli_versions");).
+ *Working folder name.* The name of the empty folder used at first contained words suggesting "LLM trader". Once it was confirmed that this path is passed to traders as environment information, the folder was renamed neutrally.
+ *Change of conditions.* The design approved at checkpoint 1 was baseline + (fundamental value stated directly / no resale / disclosure) × 4 repetitions. In #val("n_pilots"); pilot markets (Appendix C), the baseline market had 0 trades and all traders computed the fundamental value exactly. Stating the fundamental value directly would provide effectively the same information as the baseline, and prohibiting resale would have no speculative trade to prevent, so these comparisons were uninformative. Following the rule built into the design in advance ("if the baseline shows no bubble, switch to conditions that examine why not"), they were replaced by C3 and C4, and the main experiment began after the researcher's approval at checkpoint 2.
+ *Number of repetitions.* Because usage was lower than expected, the default number of repetitions was increased from 4 to 12 (frozen plan document). It was later increased to 20 following the extension rule of the frozen plan document (Section 3.7).
+ *Clarifying the scope of the confirmatory analysis.* The frozen plan document presupposes that the confirmatory analysis uses r1–r20 in the case of an extension, but did not state this in a single sentence. Before the results were seen, "confirmatory analysis = r1–r20; r1–r12 as a sensitivity analysis that is not pre-specified" was fixed in the lab notebook and committed to the repository.
+ *Results exposed during execution.* Immediately after the main experiment began, while checking the run status, the operating session saw output showing that the first two periods of C1 r1 had no trade. In subsequent progress checks, prices and volumes were removed and only progress and usage were checked. Because the extension decision followed a numerical usage rule, this information could not have influenced it.
+ *Automatic resume script.* An auxiliary script was added that, when the extension run stopped on usage, reran the same command after the window reset. No frozen file was modified.
+ *p-value computation.* The random-permutation p-value in the confirmatory analysis script (a frozen file) is computed as (exceedances)/(draws), so p = 0 results when there are 0 exceedances. The commonly used (exceedances + 1)/(draws + 1) rule is missing. Because it is a frozen file, it was not changed; the affected values are reported as "< 5×10⁻⁵ †" ("≤ 3×10⁻⁴ †" after Holm correction). Applying the correction does not change any judgement.
+ *Additional exploratory analysis.* While examining the C3 markets in which the secondary bubble flag was true, it was observed that early dividends had been high, and the correlation between dividends and RD (Section 4.5) was added. Because this analysis was chosen after seeing the results, it is reported only as exploratory.
+ *Notebook time errors.* Two early entries in the lab notebook were recorded with incorrect times; they were corrected by appended correction entries (past entries were not modified).
+ *Downgraded interpretation of C4−C3.* The frozen plan document defined C4−C3 as a test of the heterogeneity of beliefs. At the review of the draft paper, the researcher pointed out that this comparison also confounds an increase in dividend information, and the interpretation was accordingly lowered to "the effect of providing different private samples". The test procedure and numbers were not changed.

= Limitations

+ *Content that could not be removed.* Trader calls contained text attached by the CLI (the agent SDK sentence, an account e-mail notice, the working folder, OS, model name, knowledge cutoff and today's date) (Appendix B). Traders knew that they were Claude and knew the date. The effect of this content on behaviour cannot be isolated in this experiment.
+ *Confounding in the C4−C3 comparison.* C4 differs from C3 in both the heterogeneity of beliefs and the amount of dividend information. Without a condition in which all traders see the same samples, the effects of the two factors cannot be separated. This study therefore did not show that heterogeneity of beliefs is a cause (Section 5, future research).
+ *Recognition from structure.* Even without bubble-related words, the model recognised the SSW experiment from the structure of C1 alone. The structure was left unchanged because altering it would prevent comparison with SSW. Traders in all conditions may have implicitly known the identity of the experiment.
+ *One model, one setting.* Only Sonnet 5.5 with reasoning effort medium was used. The results cannot be generalised to other models or settings, or to markets mixing different models. Because mixing different models weakens the homogeneity of judgement, results there may differ.
+ *Market size.* With 5 traders and 10 periods, the market is smaller than human SSW experiments. With fewer traders there are fewer opportunities for bids and asks to cross. Each call provides the full history without state, which differs from the continuous experience of human subjects.
+ *Incentives.* Traders received no real payment; they were given only the goal of "ending with as many points as possible".
+ *Shared usage.* Because the trader calls and the operating session shared the usage limits of the subscription (Pro), the run was interrupted twice and resumed. Resumption reused recorded calls and was designed not to affect the results, but the timing of execution differs across markets.
+ *Test implementation.* There was an implementation problem that produced p-values of 0 (Section 6). It does not affect any judgement.
+ *Coding of notes.* The knowledge probe and the note analysis were coded with simple regular expressions. Some cases may have been missed or miscounted.
+ *Comparison with humans.* There are no human data under the same conditions, so the comparison with humans is qualitative.

= Conclusion

In SSW-type experimental markets made up of five identical state-of-the-art LLM traders, no transaction-price bubble appeared even once, whether the dividend distribution was disclosed or hidden and whether or not the identity of the experiment was revealed. The model knew about bubbles in human markets but did not reproduce them. In the baseline market, the traders computed the same fundamental value exactly and reached the same judgements, so that hardly any trade took place at all. The comparison that hid the information needed for the computation showed undervaluation and some trade, and the comparison that provided different private samples showed increased trade and prices approaching the fundamental value. Because the latter confounds the heterogeneity of beliefs with an increase in dividend information, however, the interpretation that homogeneity of judgement causes the absence of trade must be confirmed by future research that includes, for example, a condition in which all traders see the same samples. These results suggest that, in an "AI market" composed only of the same model, homogeneity of judgement may strongly shape market outcomes.

#heading(numbering: none)[AI use statement]

The draft design, code, execution, analysis, draft paper and revisions of this study were written and carried out by Anthropic's Claude. The work was done by a single Claude Code session (the operating session, model Claude Opus 5.5, `claude-opus-5-5`); part of the reading of web pages for the literature review was carried out by auxiliary agents launched by the operating session (Claude Haiku 5.5, `claude-haiku-5-5`). The model names were verified from the Claude Code session records and the co-author lines of the git commits. The researcher set the research questions and the principles for conducting the study (trader isolation, fixing the judgement criteria in advance, record-keeping, etc.) in an instruction document. The researcher also chose how to install the CLI used for trader calls and logged in personally, and approved the design (including 3 additional instructions) and the main experiment plan at two checkpoints. During the main experiment, the researcher approved recording the scope of the confirmatory analysis before the analysis, and, after reviewing the draft paper, requested the revision of the interpretation (Section 6, item 11), marking the no-trade theorem citation as requiring verification, and the clean-up of terminology and style. The model used as traders (Claude Sonnet 5.5, `claude-sonnet-5-5`) is the object of the experiment and was run in isolation, separately from the operating session (Section 3.2). The questions of the prompt-leading check and the knowledge probe were also put to Sonnet 5.5 under the same isolation settings (Section 3.8).

#heading(numbering: none)[References]

#set par(first-line-indent: 0em, hanging-indent: 1.2em)
#text(size: 9pt)[
Verification level: \[full text\] verified by reading the original; \[abstract\] verified from the abstract on an official bibliographic page; \[bibliographic\] only bibliographic details verified. For journal articles, only the verified bibliographic details (authors, year, journal, volume and issue, pages) are given, and titles are omitted.

Dufwenberg, M., Lindqvist, T., & Moore, E. (2005). _American Economic Review_, 95(5), 1731–1737. \[abstract\]

del Rio-Chanona, R. M., Pangallo, M., & Hommes, C. (2025). arXiv:2505.07457. \[abstract\]

Henning, T., Ojha, S., Spoon, R., Han, J., & Camerer, C. (2025). LLM agents do not replicate human market traders: Evidence from experimental finance. arXiv:2502.15800v3. \[full text, except some appendices\]

Hommes, C., Sonnemans, J., Tuinstra, J., & van de Velden, H. (2008). _Journal of Economic Behavior & Organization_, 67(1), 116–133. \[abstract\]

Kirchler, M., Huber, J., & Stöckl, T. (2012). _American Economic Review_, 102(2), 865–883. \[abstract\]

Lei, V., Noussair, C. N., & Plott, C. R. (2001). _Econometrica_, 69(4), 831–859. \[abstract\]

Lopez-Lira, A. (2025). Can large language models trade? arXiv:2504.10789v1. \[full text, except Appendix A.1\]

Lopez-Lira, A., Tang, Y., & Zhu, M. The memorization problem. arXiv:2504.14765. \[verification needed: search summary only\]

Milgrom, P., & Stokey, N. (1982). \[verification needed: widely cited as the source of the no-trade theorem, but neither the bibliographic details nor the content were verified in this study\]

Ouyang, & Sui (2026). Dissecting AI trading: Behavioral finance and market bubbles. arXiv:2604.18373v1. \[full text, except Appendices A and B\] \[verification needed: full author names\]

Palan, S. (2013). _Journal of Economic Surveys_, 27(3), 570–588. \[bibliographic\]

Saxena, Pangallo, Hommes, Caccioli, & del Rio-Chanona (2026). Machine spirits: Speculation and adaptation of LLM agents in asset markets. arXiv:2604.18602. \[partial full text; results tables and appendices from summaries only\] \[verification needed: author list and contamination check\]

Smith, V. L., Suchanek, G. L., & Williams, A. W. (1988). _Econometrica_, 56(5), 1119–1151. \[abstract\]

Stöckl, T., Huber, J., & Kirchler, M. (2010). _Experimental Economics_, 13(3), 284–298. \[abstract; measure definitions verified from Table 1 of the 2009 working paper\]

Take caution in using LLMs as human surrogates. arXiv:2410.19599. \[verification needed: search summary only\]
]
#set par(hanging-indent: 0em)

#pagebreak()
#heading(numbering: none)[Appendix A. Full trader prompts]

Below is `docs/trader_prompts.md`, generated automatically from `scripts/prompts.py`. The prompt text is in English and has not been modified; only the Korean annotation lines of the source document are given in English in this edition. For each condition, the system prompt of trader 1 is shown; the system prompt is identical across traders (the private samples in C4 appear in the user message). The histories in the example user messages are hypothetical values that illustrate the format.

#block(width: 100%, inset: 6pt, stroke: 0.4pt + luma(200), raw(read("generated/trader_prompts_en.md"), block: true))

#pagebreak()
#heading(numbering: none)[Appendix B. Content attached automatically by the CLI (original text)]

This is the record, made during the environment tests, of the requests actually sent as captured by the local relay server (`docs/attached_context.md`). The researcher's e-mail was masked in the original record, and the account name in the home folder path is also masked in the version reproduced in the paper. The Korean annotations are given in English, as in Appendix A.

#block(width: 100%, inset: 6pt, stroke: 0.4pt + luma(200), raw(read("generated/attached_context_en.md"), block: true))

#heading(numbering: none)[Appendix C. Pilot, prompt-leading check and sensitivity analysis tables]

#figure(include "generated/tbl_pilots_en.typ", caption: [Pilot markets (not included in the confirmatory analysis). disclosed_hidden is a condition not used in the main experiment.])

#figure(include "generated/tbl_leading_en.typ", caption: [Prompt-leading check: answers from a session unaware of the hypotheses, shown each condition's prompt and asked about the research aim and expected result, counted with the same regular expressions as the knowledge probe (descriptive).])

#figure(include "generated/tbl_tests_sens_en.typ", caption: [Sensitivity analysis (r1–r12, not pre-specified). With 12 pairs, exact permutation tests were used.])

#heading(numbering: none)[Appendix D. Reproduction]

All files are in the git repository of the project folder. The frozen plan document is `docs/PREREGISTRATION.md` (tag `prereg-v1`), the hashes of the frozen files are in `docs/FROZEN.json`, the fixing of the analysis scope is tagged `analysis-plan-v1`, and the lab notebook is `notes/NOTEBOOK.md`. The raw trader calls are in `logs/main/calls.jsonl`, the requests and responses actually sent in `logs/main/proxy_wire.jsonl`, and the market states in `runs/main/`. Over the whole process there were #val("all_calls"); model calls (main experiment #val("main_calls");, pilots #val("pilot_calls");, knowledge probe #val("probe_calls");, prompt-leading check #val("lead_calls");, environment tests #val("env_calls");, usage measurement #val("cal_calls");). The 7-day usage window was #val("sd_start"); at the first call of the main experiment and #val("sd_end"); at the last.

```
python3 scripts/run_market.py --phase main --conditions baseline disclosed div_hidden hidden_private --reps 12
scripts/auto_resume.sh main --conditions baseline disclosed div_hidden hidden_private --start-rep 13 --reps 8
python3 scripts/knowledge_probe.py run && python3 scripts/knowledge_probe.py code results/main
.venv/bin/python scripts/analyze.py runs/main results/main          # confirmatory analysis
.venv/bin/python scripts/sensitivity_r1_r12.py                      # sensitivity analysis
.venv/bin/python scripts/exploratory.py                             # exploratory analyses
.venv/bin/python scripts/make_figures_en.py && .venv/bin/python scripts/paper_values.py
.venv/bin/python scripts/build_paper_en.py                          # PDF (English edition)
```
