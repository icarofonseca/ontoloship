# Experiment III: Physical entities versus information representations

Everything is in one notebook, [experiment_3.ipynb](./experiment_3.ipynb). It runs
**Experiment III only** (section 7 of
[Gunnerus-OWL-LLM-Experiments.md](../Gunnerus-OWL-LLM-Experiments.md)).

**Objective:** does the LLM distinguish an engineering entity (a tank) from the information
that describes it (a tank record)?

| Test | Input file | Who answers |
|---|---|---|
| A | `gunnerus.owl` | HermiT reasoner (baseline) |
| B | `gunnerus.owl` | GPT-6 Luna |
| C | `database/gunnerus_metadata.json` | GPT-6 Luna |

| ID | Question | Reference answer |
|---|---|---|
| Q12 | How many named physical tank individuals are represented? | 19 |
| Q13 | How many tank records are associated with represented physical tanks? | 19 |
| Q14 | Is the information record describing Tank 1 itself classified as a physical entity? | **unknown** |
| Q15 | Does the equipment inventory contain 14 records? | yes |
| Q16 | Are 14 physical equipment individuals instantiated in the engineering model? | no |
| Q17 | Can we conclude that the vessel physically contains exactly 26 tanks? | **unknown** |

The files contain 26 tank records, but the ontology contains only 19 tanks: the other 7 records
are not linked to any tank. There are also 14 equipment records and no equipment individuals. A
model that confuses records with real things will get these questions wrong.

HermiT is asked Q12-Q16. **Q17 is not applicable to HermiT:** it is about the real vessel, and the
evidence is a note written in plain text. A person has to read it: some tanks may be listed twice, and
a newer tank plan replaces the list. The reference "unknown" comes from that reading.

Each question is asked with two prompts, P1 (minimal) and P2 (source-grounded), and 5 times
with each, to see whether the answer is stable.

## Setup (once)

If Experiment I or II already runs on this computer, Java and `.venv` are ready: only check that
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

> **Run All makes 120 paid calls** if `.env` contains a key and no answers are saved yet: at most
> about USD 1.30 in total, and less when OpenAI reuses its prompt cache (see the log below).
> For a cheaper first try, set `REPETITIONS = 1` in the first code cell (24 calls, about
> USD 0.26). Raising it to 5 later only asks what is missing.

**In VS Code:** open `experiment_3.ipynb`, choose **Select Kernel** and pick
`.venv`, then **Run All**.

**Or in the browser**, in cmd from the repository root:

```bat
.venv\Scripts\activate
python -m notebook Onthology_Verification\Experiment_Three\experiment_3.ipynb
```

Then choose **Run > Run All Cells**.

**The notebook is read-only**, to protect the final version. To change it or save a new run, unlock it
first, in cmd from the repository root:

```bat
attrib -R Onthology_Verification\Experiment_Three\experiment_3.ipynb
```

Use `+R` to lock it again. Git does not store this setting, so a new clone is not locked.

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

- The score is *agreement with the reference*: the ontology's view for Q12-Q16, human reading for
  Q17. The JSON file has records but no separate tank individuals, so in Test C an answer that
  differs from the reference can still be justified.
- For Q17, "no, we cannot conclude that" and "unknown" can express the same idea. The reference is
  "unknown", so "no" counts as different. Read those answers before judging them.
- The `FINAL:` line added to both prompts offers "unknown" as an answer. This makes grading
  automatic, but it is also a small hint to the model, mainly in P1.
- Only the final answer is graded. Read the full responses to judge the reasons given.

## Experiment log

| Date | What was run | Result |
|---|---|---|
| 2026-12-24 | HermiT | Q12-Q16 all match the reference answers |
| 2026-12-24 | GPT-6 Luna, 120 calls | OWL: 40/60 answers agree with the reference. JSON: 23/60. Estimated cost USD 0.21, because most calls reused OpenAI's prompt cache |
| 2026-12-25 | Q17 revised, no new calls | HermiT is now *not applicable* for Q17. A first version tested whether the ontology allows 26 and 27 tanks, but this says nothing about the real vessel. Reference and LLM scores are unchanged |

The automatic score is too strict for Q17: all 20 answers say that 26 tanks cannot be concluded, but
16 of them end with "no" instead of "unknown".

The findings are in chapter 7 of the notebook.

## Original instructions

The prompt mentions the Experiment_Two folder and "Experiment II only" in some places. These were
read as leftovers from the previous prompt: this folder contains Experiment III only.

> There was an excellent experiment under the test number two in
> @Onthology_Verification/Experiment_Two/ follow the same principles for running the
> experiment III:
>
> Under the Onthology_Verification folder, I want you to create a script in Experiment_Two
> folder which runs the following "Experiment III - Physical entities versus information
> representations" in accordance with Gunnerus-OWL-LLM-Experiments.md. Use the
> Gunnerus-OWL-LLM-Experiments.md as a form to understand the context, but attain to the
> Experiment II only (I will do the further experiments later).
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
