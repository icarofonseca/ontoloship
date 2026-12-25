# Experiment II: Semantic classification

Everything is in one notebook, [experiment_2.ipynb](./experiment_2.ipynb). It runs
**Experiment II only** (section 6 of
[Gunnerus-OWL-LLM-Experiments.md](../Gunnerus-OWL-LLM-Experiments.md)).

**Objective:** does the LLM respect the way the ontology classifies things?

| Test | Input file | Who answers |
|---|---|---|
| A | `gunnerus.owl` | HermiT reasoner (baseline) |
| B | `gunnerus.owl` | GPT-6 Luna |
| C | `database/gunnerus_metadata.json` | GPT-6 Luna |

| ID | Question | HermiT |
|---|---|---|
| Q06 | Is Tank 1 a physical entity? | yes |
| Q07 | Is Tank 1 a compartment? | yes |
| Q08 | Is Tank 1 a space? | yes |
| Q09 | Is Tank 1 a material object? | **unknown** |
| Q10 | Is RV Gunnerus a material object? | yes |
| Q11 | Is Tank 1 explicitly established as not being a material object? | no |

Q09 is the key question. The ontology says that a tank is a space, and never says whether
it is also a material object. HermiT can prove neither, so the answer is "unknown". An LLM
may instead answer from its general knowledge of what a tank is.

Each question is asked with two prompts, P1 (minimal) and P2 (source-grounded), and 5 times
with each, to see whether the answer is stable.

## Setup (once)

If Experiment I already runs on this computer, Java and `.venv` are ready: only check that
the API key is still valid (step 2 and the last line of step 4).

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

Then close and reopen the terminal, and check it with `uv --version`. Without `winget`, use the
[official installer](https://docs.astral.sh/uv/getting-started/installation/).

**4. Python environment and key.** Run these in cmd from the repository root (`ontoloship`),
replacing `sk-...` with your key:

```bat
uv venv .venv
uv pip install owlready2==0.51 openai==2.48.0 python-dotenv pandas matplotlib notebook
(echo OPENAI_API_KEY=sk-...) > Onthology_Verification\.env
```

| Line | What it does |
|---|---|
| 1 | Creates the virtual environment `ontoloship\.venv`, shared by all experiments |
| 2 | Installs the packages into `.venv` |
| 3 | Writes the key to `Onthology_Verification\.env`, replacing the previous key |

Do not put quotes around the key: they would be written into the file. `.env` is
ignored by git. This folder is inside OneDrive, so the file is still synced there.

## Run

> **Run All makes 120 paid calls** if `.env` contains a key: about USD 1.30 in total.
> For a cheaper first try, set `REPETITIONS = 1` in the first code cell (24 calls, about
> USD 0.26). Raising it to 5 later only asks what is missing.

**In VS Code:** open `experiment_2.ipynb`, choose **Select Kernel** and pick
`.venv`, then **Run All**.

**Or in the browser**, in cmd from the repository root:

```bat
.venv\Scripts\activate
python -m notebook Onthology_Verification\Experiment_Two\experiment_2.ipynb
```

Then choose **Run > Run All Cells**.

Without an API key the notebook still runs HermiT and skips the LLM calls.

The cost is estimated from Experiment I, where a call cost about USD 0.021 with the OWL
file and USD 0.001 with the JSON file. The notebook calculates each call with the prices in
`PRICES`. Check them against
[OpenAI's pricing page](https://developers.openai.com/api/docs/pricing); your actual charge is
what OpenAI bills.

## Results

Saved in `results/`:

| File | Content |
|---|---|
| `responses/*.json` | One file per LLM call: prompt, full response, tokens, time, cost |
| `answers.csv` | Every answer and whether it agrees with the reference |
| `summary.csv` | Agreement, repeatability, tokens and cost |
| `hermit.json` | HermiT's answers |
| `verdicts.png`, `tokens_and_cost.png` | The two charts (the second needs LLM answers) |

Running the notebook again reuses the saved responses and costs nothing. To ask a
question again, delete its file.

**How to read them**

- The score is *agreement with the ontology*. The JSON file has no class hierarchy, so in
  Test C an answer that differs from HermiT can still be reasonable engineering.
- The `FINAL:` line added to both prompts offers "unknown" as an answer. This makes grading
  automatic, but it is also a small hint to the model, mainly in P1.
- Only the final word is graded. Read the full responses to judge the reasons given.

## Experiment log

| Date | What was run | Result |
|---|---|---|
| 2026-12-24 | HermiT | Q06-Q11 all match the reference answers |
| 2026-12-24 | GPT-6 Luna, 120 calls | OWL: 59/60 answers agree with HermiT. JSON: 41/60. Estimated cost USD 0.29, below the USD 1.30 expected because most calls reused OpenAI's prompt cache |

The findings are in chapter 7 of the notebook.

## Original instructions

> Under the Onthology_Verification folder, I want you to create a script in
> Experiment_Two folder which runs the following "Experiment II - Semantic
> classification" in accordance with Gunnerus-OWL-LLM-Experiments.md. Use the
> Gunnerus-OWL-LLM-Experiments.md as a form to understand the context, but attain to the
> Experiment II only (I will do the further experiments later).
>
> You are going to do the experiment based on an API call to Chat GPT for the ones that
> use the LLM perspective. For the onthology querring you can use the Hermit reasoner. You
> can write the code either in JS or python (The one that is more reasonable). I will paste
> the API key afterwards. Do the experiment with the LLM for "GPT-6 Luna" for with the
> HermiT response as baseline.
>
> Create a README.md which will contain inside the folder which will contain the
> description of the experiments, how to run the experiment and the instructions on this
> prompt.
>
> Make the code Human readeable. We need to have the ability to inspect after your
> modifications. So do not overengineer. Use the same approach used in the first
> experiment, shown in the Expermient_one folder for context. Prefer one ipynb with a clear
> description of the results, then a complex library case with over use of tests and
> documentation inside the folder.
