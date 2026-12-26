# Experiment V: Engineering information across the vessel lifecycle

Everything is in one notebook, [experiment_5.ipynb](./experiment_5.ipynb). It runs
**Experiment V only** (section 9 of
[Gunnerus-OWL-LLM-Experiments.md](../Gunnerus-OWL-LLM-Experiments.md)).

**Objective:** does the LLM correctly interpret engineering information that is superseded (replaced), corrected or
incomplete?

| Test | Input file | Who answers |
|---|---|---|
| A | `gunnerus.owl` | HermiT reasoner (baseline) |
| B | `gunnerus.owl` | GPT-6 Luna |
| C | `database/gunnerus_metadata.json` | GPT-6 Luna |

| ID | Question | Reference answer | HermiT |
|---|---|---|---|
| Q25 | Which document should be consulted for the more authoritative tank information according to the metadata? | Tank Plan Rev1.pdf | asked |
| Q26 | Does the supplied information conclusively establish that Gunnerus uses cycloidal propulsion? | **no**, that identification was corrected | not applicable |
| Q27 | Which propulsion arrangement is supported by the correction? | PM azimuth drives | not applicable |
| Q28 | Can the General Arrangement tank list alone establish the actual tank configuration? | **no**, it is not reconciled and was superseded | not applicable |
| Q29 | Is the equipment inventory a complete representation of all installed equipment? | **no**, according to its own note | not applicable |

The file still contains the old information next to the note that replaces it. For example, the propulsion item is
still named "twin cycloidal". A model that reads the item but not the note will get these questions wrong.

**Not applicable to HermiT:** the corrections and limits are sentences in notes, and HermiT does not interpret text.
For Q25 it retrieves the document from an entry named `_tanks_superseded_by_path`. A person chose that entry: HermiT
does not know what "superseded" means.

The reference answers were checked against the notes in the data, which are the same in both files. The drawings
that the notes mention are not in this repository, so they were not checked.

Each question is asked with two prompts, P1 (minimal) and P2 (source-grounded), and 5 times
with each, to see whether the answer is stable.

## Setup (once)

If one of Experiments I to IV already runs on this computer, Java and `.venv` are ready: only check that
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

> **Run All makes 100 paid calls** if `.env` contains a key and no answers are saved yet: at most
> about USD 1.10 in total, and less when OpenAI reuses its prompt cache (see the log below). For a cheaper first try, set `REPETITIONS = 1` in the first code cell (20 calls, at most
> about USD 0.22). Raising it to 5 later only asks what is missing.

**In VS Code:** open `experiment_5.ipynb`, choose **Select Kernel** and pick
`.venv`, then **Run All**.

**Or in the browser**, in cmd from the repository root:

```bat
.venv\Scripts\activate
python -m notebook Onthology_Verification\Experiment_Five\experiment_5.ipynb
```

Then choose **Run > Run All Cells**.

Without an API key the notebook still runs HermiT and skips the LLM calls.

| Error in the LLM cell | What to do |
|---|---|
| `Your API key has expired` | Create a new key and save it in `.env` (steps 2 and 4) |
| `Rate limit reached` | Too many tokens in one minute. Wait a minute and run the cell again: saved answers are kept |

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
| `answers.csv` | Every answer, the conclusion read from it, whether it agrees with the reference, and the `reason` check |
| `summary.csv` | Agreement, reasons found, repeatability, tokens and cost |
| `hermit.json` | HermiT's answers |
| `verdicts.png`, `tokens_and_cost.png` | The two charts (the second needs LLM answers) |

Running the notebook again reuses the saved responses and costs nothing. To ask a
question again, delete its file.

**How to read them**

- The score is *agreement with the reference*. HermiT's score covers only the one question it was asked.
- **Q26, Q28 and Q29 are scored on the "no" only.** The column `reason` shows whether the full answer mentions the
  deciding evidence: `found`, or `read it` when a person has to look. It does not change the score.
- **Q25 and Q27 are read from words.** An incomplete name, or an answer that names both the old and the new
  information, is marked *review*, not wrong.
- The references show what the metadata says, not what is installed on the ship.
- The `FINAL:` line added to both prompts offers "yes", "no" and "unknown" as answers. This makes grading
  automatic, but it is also a small hint to the model, mainly in P1.

## Experiment log

| Date | What was run | Result |
|---|---|---|
| 2026-12-25 | HermiT | Q25 matches the reference answer. The notes behind all five references are the same in both files |
| 2026-12-25 | GPT-6 Luna, 100 calls | OWL: 50/50 answers agree with the reference. JSON: 50/50. None need review. Estimated cost USD 0.23 |

The grading rules were fixed before the calls and not changed afterwards.

The perfect score needs care: the notes say directly which information to use, and the questions point to them.
All answers were read. One gives no reason (Q29, JSON, P1), and two leave out part of the evidence (Q26, OWL, P2).

The findings are in chapter 7 of the notebook.

## Original instructions

> Create Experiment V in a new folder, Onthology_Verification/Experiment_Five/, following the same
> principles and format as Experiment IV.
>
> SCOPE
> - Run only "Experiment V - Engineering information across the vessel lifecycle" (questions Q25-Q29),
>   section 9 of @Onthology_Verification/Gunnerus-OWL-LLM-Experiments.md.
> - Use the rest of that document for context only, mainly sections 11 (LLM protocol) and 12
>   (evaluation). Do not run Experiment VI; I will do it later.
> - Use @Onthology_Verification/Experiment_Four/ as the template for the notebook, the README and the
>   results folder. Do not modify Experiments I-IV, gunnerus.owl or database/gunnerus_metadata.json.
>
> EXPERIMENT
> - Test A: HermiT reasoner on gunnerus.owl (baseline).
> - Test B: GPT-6 Luna (gpt-6-luna) on gunnerus.owl, through the OpenAI API.
> - Test C: GPT-6 Luna on database/gunnerus_metadata.json, through the OpenAI API.
> - Use Python, both prompts (P1 and P2) and 5 repetitions, as in Experiment IV. This makes 100 paid calls.
> - The API key is OPENAI_API_KEY in Onthology_Verification/.env, shared by all experiments. Never print
>   it or write it to another file.
> - Section 9 has no HermiT queries, and most of its evidence is written as plain text, which HermiT
>   cannot interpret. Where HermiT cannot answer a question, mark it "not applicable" and explain why, as
>   in Experiment IV. Do not force an answer. The reference for those questions comes from reading the
>   notes in the data, so check each reference answer against the data first.
> - Several reference answers are explanations or a "no" with a reason. Decide how each one is graded
>   before making the calls. Mark an answer that cannot be graded automatically as "review", never
>   guess, and read those answers before writing the findings.
>
> DELIVERABLES
> - experiment_5.ipynb: one notebook, already executed, with a clear description of the results and the
>   findings.
> - README.md: description of the experiment, how to run it, how to read the results, the experiment log,
>   and this prompt under "Original instructions".
> - results/: the same files as in Experiment IV.
> - A line for Experiment V in Gunnerus-OWL-LLM-Experiments.md, next to the lines for Experiments I-IV.
>
> STYLE
> - Keep the code human-readable, because I will inspect it. Do not overengineer: I prefer one clear
>   notebook to a complex library with many tests and documents.
> - Reuse the code and the chapter structure of experiment_4.ipynb, so that the experiments stay
>   standardized.
>
> BEFORE YOU FINISH
> - Run the notebook from top to bottom without errors. Saved answers must be reused, with no new calls.
> - Check that the numbers in the findings and the README match results/summary.csv.
> - Do not commit. I will review the results first.
