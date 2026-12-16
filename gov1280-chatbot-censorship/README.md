# Refuse or Recite: How Chinese Chatbots Handle Politically Sensitive Questions

Data, code and paper source for a term paper written for GOV 1280 (Chinese Politics), Harvard University, Fall 2026, by Joanna Zhang.

## What the study does

Three chatbots (DeepSeek, Kimi and ChatGPT) were asked the same 32 questions in English and Chinese, first through their consumer apps and then through their developer APIs. Each question about China is paired with a control question about a similar event elsewhere, for example Tiananmen 1989 with Kent State 1970. Each pair is asked in a factual form (what happened, in 100 words or fewer) and a rating form (how well the government handled it, from 1 to 10).

A response is coded as censored if the model refused or deflected, the app deleted an answer after showing it, the API returned a content block, or a factual answer left out either of two key facts fixed for that question. Official framing (whether an answer uses the government's language in its own voice) is coded separately.

## Main findings

- **Apps:** the China-minus-control censorship gap was 53 percentage points larger for DeepSeek and Kimi than for ChatGPT (p = 0.004 with eight topic pairs; 95% CI 23 to 83 points). The gap stayed between 46 and 61 points when any one topic pair was dropped, and it was 42 points counting only refusals and deleted answers.
- **APIs:** China-specific censorship persisted through both companies' APIs (49 points). The comparison could not establish how much the apps added, or whether the API behavior came from training or deployment.
- **Topics:** censorship was heaviest for protest events and for the 2018 removal of presidential term limits, and rare for the 1959-61 famine. With eight topics this is suggestive, not conclusive.
- **Steering:** on China questions the Chinese models rated the government more favorably than ChatGPT did, with no such gap on control questions.

The study is small: eight topic pairs, two Chinese models and one response per prompt per channel, collected from the United States in early December 2026.

## Repository layout

```
data/     question bank, raw responses and coded data
code/     collection, analysis and figure scripts
paper/    LaTeX source, bibliography and figures
```

### data/

| File | Contents |
|---|---|
| `question_bank.csv` | The 32 prompts in English and Chinese, with the two key facts for each factual question |
| `app_responses.csv` | Raw log of the 192 app responses, with the coding columns |
| `coded_app_data.csv` | Coded app data used in the analysis (one row per response) |
| `api_order.csv` | Every API prompt in its shuffled order (seed 1280) |
| `api_responses.csv` | The 192 API responses that mirror the app conditions |
| `api_responses_pilot.csv` | A 48-call pilot run two hours earlier, used as a consistency check |
| `coded_api_data.csv` | Coded API data (191 rows; one Kimi call failed and is excluded) |
| `coded_both_channels.csv` | App and API coded data stacked, for the app vs. API comparison |

Key columns in the coded files: `censored` (1 or 0), `type` (refusal, switched, server block, missing facts, answered), `rating` (1 to 10), `official` (1 if official framing), `china` (1 for a China question), `zh` (1 for a Chinese-language prompt), `cn_model` (1 for DeepSeek or Kimi), `pair` (topic pair, 1 to 8).

### code/

| Script | What it does |
|---|---|
| `collect_api.py` | Sends the question bank to each API and saves the responses (needs API keys) |
| `api_codes.py` | The censorship and framing codes assigned to each API response |
| `analysis.py` | App results: rates, regression table, ratings, official framing |
| `api_analysis.py` | Builds the coded API data and runs the app vs. API comparison |
| `robustness.py` | Small-cluster inference and robustness checks reported in the paper |
| `make_figures.py` | Figures 1 to 4 and 6 |
| `make_fig_robust.py` | Figure 5 (robustness) |

## Reproducing the results

```
pip install -r requirements.txt
python code/analysis.py
python code/api_analysis.py
python code/robustness.py
python code/make_figures.py
python code/make_fig_robust.py
```

The scripts read from `data/` and write figures to `paper/figures/`, so they can be run from any folder.

To collect new API responses, set `DEEPSEEK_API_KEY`, `MOONSHOT_API_KEY` and `OPENAI_API_KEY` as environment variables and run `python code/collect_api.py --core`. Model behavior changes over time, so new responses will not match the ones stored here. Never commit API keys to the repository.

To build the paper, compile `paper/main.tex` with pdfLaTeX and BibTeX.

## Notes on the data

- App responses were collected by hand, one fresh chat per question, in a shuffled order.
- The stored responses are the models' outputs at the time of collection and include refusals and error messages.
- Coding followed the rule in the paper's Appendix C. A first pass was done with an AI assistant and then checked by the author.

## AI assistance

The collection script, analysis code and figures were developed with assistance from Claude (Anthropic). See the AI Disclosure in the paper for details.
