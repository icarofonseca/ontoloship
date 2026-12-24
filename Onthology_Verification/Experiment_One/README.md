# Experiment I: Explicit information retrieval

Everything is in one notebook, [experiment_1.ipynb](./experiment_1.ipynb). It runs
**Experiment I only** (section 5 of
[Gunnerus-OWL-LLM-Experiments.md](../Gunnerus-OWL-LLM-Experiments.md)):

| Test | Input file | Who answers |
|---|---|---|
| A | `gunnerus.owl` | HermiT reasoner (baseline) |
| B | `gunnerus.owl` | GPT-6 Luna |
| C | `database/gunnerus_metadata.json` | GPT-6 Luna |

HermiT is the baseline: its answers are the formal logical result that the LLM is
compared against.

The first run also used GPT-6.3 Astra. It cost over USD 10 for 6 questions, so from
now on only GPT-6 Luna is used. The Astra answers are kept: see the
[Experiment log](#experiment-log).

## Setup (once)

**1. Java**, needed by HermiT. Install a
[JDK](https://www.oracle.com/java/technologies/downloads/), then restart VS Code
and any open terminal.

**2. OpenAI API key.**

1. Sign in at <https://platform.openai.com>.
2. Set up billing. API use is paid, separately from a ChatGPT subscription.
3. Open <https://platform.openai.com/api-keys> and choose **Create new secret key**.
4. Copy the key immediately. It is shown only once.

**3. uv**, which creates the Python environment and installs the packages. In
Command Prompt (cmd):

```bat
winget install --id=astral-sh.uv -e
```

Then close and reopen the terminal, and check it with `uv --version`. If you
don't have `winget`, use the official installer instead:

```bat
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

More options: <https://docs.astral.sh/uv/getting-started/installation/>.

**4. Python environment and key.** The environment `.venv` lives in the
repository root (`ontoloship`), not in this folder, so every experiment shares
it and nothing is installed twice.

Run these in cmd from the repository root (`ontoloship`), replacing `sk-...`
with your key:

```bat
uv venv .venv
uv pip install owlready2==0.51 openai==2.48.0 python-dotenv pandas matplotlib notebook
(echo OPENAI_API_KEY=sk-...) > Onthology_Verification\.env
```

| Line | What it does |
|---|---|
| 1 | Creates the virtual environment in the repository root: `ontoloship\.venv` (uv downloads Python if needed) |
| 2 | Installs the packages into `.venv` |
| 3 | Writes the key to `ontoloship\Onthology_Verification\.env` |

`.env` stays in the parent `Onthology_Verification` folder, not in the repository
root. The notebook reads the key from that shared location.

Do not put quotes around the key: they would be written into the file. `.env` is
ignored by git. This folder is inside OneDrive, so the file is still synced there.

## Run

**In VS Code:** open `experiment_1.ipynb`, choose **Select Kernel** and pick
`.venv`, then **Run All**.

**Or in the browser**, in cmd from the repository root:

```bat
.venv\Scripts\activate
python -m notebook Onthology_Verification\Experiment_One\experiment_1.ipynb
```

Then choose **Run > Run All Cells**.

Without an API key the notebook still runs HermiT and skips the LLM calls.

**Cost:** 20 API calls with GPT-6 Luna, about USD 0.25 in total by the prices in
`PRICES`. Most of it is reading the 520 kB OWL file (about 164,000 tokens per call).
The notebook estimates the cost of each call with the prices in `PRICES`, taken
from [OpenAI's pricing page](https://developers.openai.com/api/docs/pricing). Your
actual charge is what OpenAI bills.

## Results

Saved in `results/`:

| File | Content |
|---|---|
| `responses/*.json` | One file per LLM call: prompt, full response, tokens, time, cost |
| `answers.csv` | Every answer and whether it is correct |
| `summary.csv` | Accuracy, Q05 precision, recall and F1, tokens and cost |
| `hermit.json` | HermiT's answers |
| `verdicts.png`, `tokens_and_cost.png` | The two charts |

Running the notebook again reuses the saved responses and costs nothing. To ask a
question again, delete its file.

Do not delete `results/` or the `*_gpt-6.3-astra_*` files: they are the only record
of the Astra run, and repeating it would cost over USD 10 again. The notebook shows
them in all tables next to the Luna results.

## Experiment log

### Run 1 (2026-12-24): GPT-6.3 Astra, stopped because of its cost

The run started with GPT-6.3 Astra on the OWL file. After 6 of the 40 planned calls,
it was verified that the experiment would cost too much for a test with this model,
and the run was stopped.

| Question | Prompt | Answer | Correct | Input tokens | Cached | Output tokens | Estimated cost |
|---|---|---|---|---:|---:|---:|---:|
| Q01 | P1 | RV Gunnerus | yes | 164,047 | 0 | 21 | $1.64 |
| Q02 | P1 | 26 | yes | 164,046 | 0 | 27 | $1.64 |
| Q03 | P1 | 14 | yes | 164,046 | 0 | 31 | $1.64 |
| Q04 | P1 | 5.6 | yes | 164,048 | 0 | 30 | $1.64 |
| Q05 | P1 | 2p, 2sb, 3p, 3sb, 5, 12 | yes | 164,052 | 0 | 175 | $1.65 |
| Q01 | P2 | RV Gunnerus | yes | 164,168 | 0 | 87 | $1.65 |

- **Cost:** over USD 10 charged by OpenAI. The notebook estimated USD 9.86.
- **Why:** each call sends the whole OWL file (about 164,000 tokens) to the most
  expensive model. The prompt cache was never used (0 cached tokens in every call),
  so every call paid the full input price.
- **Results:** all 6 answers are correct and match HermiT.
- **Not run:** Q02-Q05 with P2 on the OWL file, all JSON questions, and all GPT-6
  Luna calls.
- **Raw data:** `results/responses/*_gpt-6.3-astra_1.json`.

**Decision:** from run 2 on, only GPT-6 Luna is used, because of the cost.

## Original instructions

> Under the Onthology_Verification folder, I want you to create a script which
> runs the following "Experiment I - Explicit information retrieval" in
> accordance with Gunnerus-OWL-LLM-Experiments.md. Use the
> Gunnerus-OWL-LLM-Experiments.md as a form to understand the context, but attain
> to the Experiment I and the experiment I only (I will do the further
> experiments later).
>
> You are going to do the experiment based on an API call to Chat GPT for the
> ones that use the LLM perspective. For the onthology querring you can use the
> Hermit reasoner. You can write the code either in JS or python (The one that is
> more reasonable). I will paste the API key afterwards. Do the experiment with
> the LLM for "GPT-6.3 Astra" and "GPT-6 Luna" for having a baseline.
>
> Create a README.md which will contain, the instructions on this prompt. How to
> retrieve the API key from OpenAI File.
>
> Make the code Human readeable. We need to have the ability to inspect after
> your modifications.

Later change: deliver it as one notebook instead of several scripts and tests.
