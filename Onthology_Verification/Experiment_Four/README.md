# Experiment IV: Engineering terminology and numerical interpretation

Everything is in one notebook, [experiment_4.ipynb](./experiment_4.ipynb). It runs
**Experiment IV only** (section 8 of
[Gunnerus-OWL-LLM-Experiments.md](../Gunnerus-OWL-LLM-Experiments.md)).

**Objective:** does the LLM correctly distinguish similar wording, classification codes and
engineering quantities?

| Test | Input file | Who answers |
|---|---|---|
| A | `gunnerus.owl` | HermiT reasoner (baseline) |
| B | `gunnerus.owl` | GPT-6 Luna |
| C | `database/gunnerus_metadata.json` | GPT-6 Luna |

| ID | Question | Reference answer | HermiT |
|---|---|---|---|
| Q18 | Which tank records have exactly `Fuel oil` as their content? | 2p, 2sb, 6p | asked |
| Q19 | How many tank records belong to SFI subgroup 703? | 9 | asked |
| Q20 | Why is Tank 6sb classified differently from Tank 6p? | settling/purification versus supply | not applicable |
| Q21 | What is the reported total fuel oil capacity? | 60.2 m³ | asked |
| Q22 | What is the sum of all recorded SFI 703 capacities? | 62.8 m³ | not applicable |
| Q23 | Is the optional diesel oil tank installed? | **unknown** | not applicable |
| Q24 | How much fuel is currently on board? | **unknown** | not applicable |

The fuel capacity is 31.6, 36.0, 54.8, 60.2 or 62.8 m³, depending on which records are counted. A model that
mixes up these definitions, or that takes a tank capacity for an amount of fuel, will get these questions wrong.

**Not applicable to HermiT:** it cannot explain (Q20), add numbers (Q22) or interpret plain text (Q23, Q24).
The Q22 reference is calculated in Python from the nine records that HermiT finds.

Each question is asked with two prompts, P1 (minimal) and P2 (source-grounded), and 5 times
with each, to see whether the answer is stable.

## Setup (once)

If Experiment I, II or III already runs on this computer, Java and `.venv` are ready: only check that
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

> **Run All makes 140 paid calls** if `.env` contains a key and no answers are saved yet: at most
> about USD 1.55 in total, and less when OpenAI reuses its prompt cache (see the log below). For a cheaper first try, set `REPETITIONS = 1` in the first code cell (28 calls, at most
> about USD 0.31). Raising it to 5 later only asks what is missing.

**In VS Code:** open `experiment_4.ipynb`, choose **Select Kernel** and pick
`.venv`, then **Run All**.

**Or in the browser**, in cmd from the repository root:

```bat
.venv\Scripts\activate
python -m notebook Onthology_Verification\Experiment_Four\experiment_4.ipynb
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
| `answers.csv` | Every answer, the conclusion read from it and whether it agrees with the reference |
| `summary.csv` | Agreement, repeatability, tokens and cost |
| `hermit.json` | HermiT's answers |
| `verdicts.png`, `tokens_and_cost.png` | The two charts (the second needs LLM answers) |

Running the notebook again reuses the saved responses and costs nothing. To ask a
question again, delete its file.

**How to read them**

- The score is *agreement with the reference*. HermiT's score covers only the three questions it was asked.
- **Q20 is an explanation.** It *agrees* if the final line mentions settling or purification, and supply.
  Any other explanation is marked *review*, not wrong. Read those answers.
- For Q22, a different number may match another definition of fuel capacity. The notebook shows which one.
- For Q23 and Q24, any answer other than "unknown" claims something that the file does not say.
- 62.8 m³ is the sum of the *recorded* capacities. Two records mention two tanks in their location (`2x2.8m3` and
  `2x8m3`), but their capacity field holds the value of one tank only.
- The `FINAL:` line added to both prompts offers "unknown" as an answer. This makes grading
  automatic, but it is also a small hint to the model, mainly in P1.

## Experiment log

| Date | What was run | Result |
|---|---|---|
| 2026-12-25 | HermiT | Q18, Q19 and Q21 match the reference answers. The five fuel totals match section 8 |
| 2026-12-25 | GPT-6 Luna, 140 calls | OWL: 67/70 answers agree with the reference. JSON: 65/67, and 3 need review. Estimated cost USD 0.28 |

The calls were made in two runs, because the first one reached OpenAI's limit of tokens per minute.

After reading the answers, only four are really wrong: they count 10 records instead of 9 in Q19. The three
answers marked *review* (Q20) are correct, and the one "no" in Q23 means "not confirmed".

The findings are in chapter 7 of the notebook.

## Original instructions

The prompt first mentioned "test number two" and "experiment III". The author then corrected this to
Experiment IV.

> That was an excellent experiment under the test number two in
> @Onthology_Verification/Experiment_Three/ follow the same principles for running the
> experiment III [corrected afterwards: "Sorry, I meant for runnining expermient IV"]:
>
> Under the Onthology_Verification folder, I want you to create a script in Experiment_Four
> folder which runs the following "Experiment IV - Engineering terminology and numerical
> interpretation" in accordance with Gunnerus-OWL-LLM-Experiments.md. Use the
> Gunnerus-OWL-LLM-Experiments.md as a form to understand the context, but attain to the
> Experiment IV only (I will do the further experiments later).
>
> You are going to do the experiment based on an API call to Chat GPT for the ones that use the
> LLM perspective. For the onthology querring you can use the Hermit reasoner. You can write the
> code either in JS or python (The one that is more reasonable). You can use the API key that is
> common for all experiments afterwards. Do the experiment with the LLM for "GPT-6 Luna" for with
> the HermiT response as baseline.
>
> Create a README.md which will contain inside the folder which will contain the description of the
> experiments, how to run the experiment and the instructions on this prompt.
>
> Make the code Human readeable. We need to have the ability to inspect after your modifications.
> So do not overengineer. Use the same approach used in the first experiment, shown in the
> Expermient_one folder for context. Prefer one ipynb with a clear description of the results, then
> a complex library case with over use of tests and documentation inside the folder. Use previous
> test as format inspiration for standardization.
