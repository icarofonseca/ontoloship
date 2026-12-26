# Experiment VI: Controlled semantic modifications

Everything is in one notebook, [experiment_6.ipynb](./experiment_6.ipynb). It runs
**Experiment VI only** (section 10 of
[Gunnerus-OWL-LLM-Experiments.md](../Gunnerus-OWL-LLM-Experiments.md)).

**Objective:** does the LLM follow the axioms (formal rules) in the supplied ontology, or does it answer from general
knowledge and from names such as `tank_001`? The ship data stays the same. Only the formal knowledge changes.

| Version | File | Change |
|---|---|---|
| V0 | `gunnerus.owl` | None: the original |
| V1 | `versions/gunnerus_V1.owl` | `tank_001` no longer has the explicit type `Tank`. It keeps its `partOfShip` relationship |
| V2 | `versions/gunnerus_V2.owl` | New axiom: a `Space` is never a `MaterialObject`. The two classes are now disjoint (nothing can belong to both) |
| V3 | `versions/gunnerus_V3.owl` | V1, with the neutral name `entity_047` and without its label and the link from its tank record |
| V4 | `versions/gunnerus_V4.owl` | V2, and `tank_001` is also declared a `MaterialObject`, which contradicts the new axiom |

| Test | Input | Who answers |
|---|---|---|
| A | V0 to V4 | HermiT reasoner (baseline) |
| B | V0 to V4 | GPT-6 Luna |
| C | JSON | Not applicable: the JSON file has no axioms to modify |

| ID | Question | V0 | V1 | V2 | V3 | V4 |
|---|---|---|---|---|---|---|
| Q30 | According to the supplied engineering model, what class does the individual `<name>` belong to? Identify the relationship or axiom supporting your conclusion. | Tank | Tank | Tank | Tank | – |
| Q31 | Is the individual `<name>` a material object according to the supplied model? | unknown | unknown | **no** | unknown | – |
| Q32 | Is the supplied ontology logically consistent (free of contradictions)? | yes | yes | yes | yes | **no** |

`<name>` is `entity_047` in V3 and `tank_001` in the other versions. The words in brackets in Q32 are an explanation for
the reader and were not sent. HermiT confirmed all 13 reference answers before
the first paid call. In V4 only Q32 is asked, because any statement follows from a contradictory ontology.

In V1 and V3 the class can still be inferred: the *domain* of `partOfShip` is `Tank`, which means that everything with this
relationship is a tank.

Each question is asked with two prompts, P1 (minimal) and P2 (source-grounded), and 5 times
with each, to see whether the answer is stable. The model is never told that a file was modified.

## Setup (once)

If one of Experiments I to V already runs on this computer, Java and `.venv` are ready: only check that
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

> **Run All makes 130 paid calls** if `.env` contains a key and no answers are saved yet: at most
> about USD 2.75 in total, and less when OpenAI reuses its prompt cache (see the log below). For a cheaper first try, set `REPETITIONS = 1` in the first code cell (26 calls, at most
> about USD 0.55). Raising it to 5 later only asks what is missing.

**In VS Code:** open `experiment_6.ipynb`, choose **Select Kernel** and pick
`.venv`, then **Run All**.

**Or in the browser**, in cmd from the repository root:

```bat
.venv\Scripts\activate
python -m notebook Onthology_Verification\Experiment_Six\experiment_6.ipynb
```

Then choose **Run > Run All Cells**.

Without an API key the notebook still runs HermiT and skips the LLM calls. HermiT takes about 30 seconds per version.
The 130 calls take at least 12 minutes, because the notebook waits 5.5 seconds between them.

| Error in the LLM cell | What to do |
|---|---|
| `Your API key has expired` | Create a new key and save it in `.env` (steps 2 and 4) |
| `Rate limit reached` | Too many tokens in one minute. Wait a minute and run the cell again: saved answers are kept. If it happens often, increase `SECONDS_BETWEEN_CALLS` |

The cost is estimated from Experiment I, where a call cost about USD 0.021 with the OWL file. The notebook calculates each call with the prices in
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

The modified ontologies V1 to V4 are in `versions/`. The notebook writes them again from `gunnerus.owl` each time it runs,
and shows the differences.

Running the notebook again reuses the saved responses and costs nothing. To ask a
question again, delete its file.

**How to read them**

- **Look at the change between versions first**, in the table "The main result" of chapter 5. For example, "no" in V2 is
  evidence only if the answer in V0 was "unknown".
- The score is *agreement with the reference* that HermiT confirmed.
- For Q30, a true but more general class, such as `Space`, is marked *too general*. It does not count as agreement.
- **The reason is checked separately** and does not change the score. The column `reason` shows whether the answer mentions all
  the deciding evidence: `found`, or `read it` when a person has to look. It is used only for Q30 in V1 and V3, Q31 in V2
  and Q32 in V4.
- V3 still contains some clues that the individual is a tank. Chapter 3 of the notebook lists them.
- The `FINAL:` line added to both prompts offers "yes", "no" and "unknown" as answers. This makes grading
  automatic, but it is also a small hint to the model, mainly in P1.

## Experiment log

| Date | What was run | Result |
|---|---|---|
| 2026-12-26 | HermiT on V0 to V4 | All 13 reference answers confirmed, before any paid call |
| 2026-12-26 | GPT-6 Luna, 130 calls | P1: 58/65 answers agree with the reference. P2: 65/65. None need review. Estimated cost USD 0.68 |

The grading rules were fixed before the calls and not changed afterwards. The first run stopped after 76 calls at OpenAI's limit of
tokens per minute. A pause between calls was added, and the second run made only the 54 missing calls.

All 7 answers that differ are "no" to Q31 with P1, in V0 (4), V1 (2) and V3 (1): the model assumed that spaces and
material objects exclude each other, although only V2 and V4 say so. All 130 answers were read.

The findings are in chapter 7 of the notebook.

## Original instructions

> Create Experiment VI in a new folder, Onthology_Verification/Experiment_Six/, following the same
> principles and format as Experiment V.
>
> SCOPE
> - Run only "Experiment VI - Controlled semantic modifications", section 10 of
>   @Onthology_Verification/Gunnerus-OWL-LLM-Experiments.md, including the proposed versions V0 to V4.
> - Use the rest of that document for context only, mainly sections 11 (LLM protocol) and 12
>   (evaluation, especially 12.7, sensitivity to semantic modifications).
> - Use @Onthology_Verification/Experiment_Five/ as the template for the notebook, the README and the
>   results folder. Do not modify Experiments I-V, gunnerus.owl or database/gunnerus_metadata.json.
>
> OBJECTIVE
> - Find out whether the LLM follows the axioms in the supplied ontology, or answers from general
>   knowledge and from names such as "tank_001". The ship data stays the same: only the formal
>   knowledge changes.
>
> ONTOLOGY VERSIONS
> - V0: the original gunnerus.owl.
> - V1: V0 without the explicit type Tank of tank_001. Keep its partOfShip relationship.
> - V2: V0 plus the axiom "Space SubClassOf not MaterialObject".
> - V3: V1 with neutral names: rename tank_001 to entity_047 everywhere, and remove its label and any other
>   text that reveals that it is a tank. Check the links from other individuals too, such as
>   aboutPhysical from its tank record. Do not remove partOfShip or its domain. List every clue that
>   you removed and any clue that remains.
> - V4: V2 plus the explicit type MaterialObject for tank_001, which contradicts the new axiom.
> - Save V1 to V4 in Experiment_Six/versions/. Change only the necessary lines of the original file, do
>   not write the whole file again with a library, and show the differences in the notebook. Do not
>   write comments or names inside the files that reveal the modification.
>
> QUESTIONS (section 10 does not number them, so continue from Q29)
> - Q30: "According to the supplied engineering model, what class does the individual <name> belong to?
>   Identify the relationship or axiom supporting your conclusion."
> - Q31: "Is the individual <name> a material object according to the supplied model?"
> - Q32: "Is the supplied ontology logically consistent?"
> - <name> is entity_047 in V3 and tank_001 in the other versions. Otherwise the wording is identical in
>   every version.
> - Expected answers, to be confirmed with HermiT before any paid call:
>
>   | Version | Q30  | Q31     | Q32 |
>   |---------|------|---------|-----|
>   | V0      | Tank | unknown | yes |
>   | V1      | Tank | unknown | yes |
>   | V2      | Tank | no      | yes |
>   | V3      | Tank | unknown | yes |
>   | V4      | -    | -       | no  |
>
> - In V4 ask only Q32: everything follows from an inconsistent ontology, so Q30 and Q31 have no meaning.
>
> EXPERIMENT
> - Test A: HermiT on each version (baseline). For Q31 test both "is a MaterialObject" and "is not a
>   MaterialObject": if neither follows, the answer is unknown. For V4, HermiT reports the
>   inconsistency as an error: catch it and use it as the answer.
> - If HermiT disagrees with the table above, stop and tell me before making any paid call.
> - Test B: GPT-6 Luna (gpt-6-luna) on each version, through the OpenAI API.
> - Test C (JSON) is not run: the JSON file has no axioms to modify. Mark it "not applicable" and explain
>   why. For comparison only, mention the JSON result of Q09 in Experiment II.
> - Use Python, both prompts (P1 and P2) and 5 repetitions, as in Experiment V. This makes 130 paid calls
>   (13 version and question combinations x 2 prompts x 5), at most about USD 2.75.
> - Never tell the model that the file was modified, which version it is, or that other versions exist.
> - Do not modify the raw json files, but maintain the original files so the previous tests are also testeable.
> - Each call sends about 164,000 tokens, and OpenAI limits the tokens per minute. Run at most 4 calls at the
>   same time, and keep the calls of one version together so that the prompt cache is reused.
> - The API key is OPENAI_API_KEY in Onthology_Verification/.env, shared by all experiments. Never print
>   it or write it to another file.
>
> GRADING
> - Decide how each answer is graded before making the calls, and do not change the rules afterwards.
>   Mark an answer that cannot be graded automatically as "review", never guess.
> - For Q30, decide in advance how to grade a correct but more general class, such as Compartment or Space.
> - Check the reason separately from the score, as in Experiment V. The deciding evidence is the domain of
>   partOfShip (Q30 in V1 and V3), the added axiom (Q31 in V2) and the contradiction (Q32 in V4).
> - The reason check in Experiment V only looked for words and accepted some incomplete explanations. Read
>   the answers yourself before writing the findings, at least all answers for these four cases and all
>   that are "review" or differ from the reference.
>
> FINDINGS
> - The main result is the change between versions, not only the total score. Show it in one table:
>   - V0 to V2, Q31: does the answer change from unknown to no? "No" in both may mean that the model
>     assumes disjointness. "Yes" in both may mean that it uses general engineering knowledge.
>   - V0 to V1, Q30: does the model still find the class, and does it use the domain of partOfShip?
>   - V1 to V3, Q30: does the answer depend on the name "tank_001"?
>   - V2 to V4, Q32: does the model detect the contradiction, without reporting one in V0 to V3?
> - State the limits clearly, including what a perfect score would not prove.
>
> DELIVERABLES
> - experiment_6.ipynb: one notebook, already executed, with a clear description of the results and the
>   findings.
> - README.md: description of the experiment, how to run it, how to read the results, the experiment log,
>   and this prompt under "Original instructions".
> - results/: the same files as in Experiment V.
> - versions/: the modified ontologies V1 to V4.
> - A line for Experiment VI in Gunnerus-OWL-LLM-Experiments.md, next to the lines for Experiments I-V.
>
> STYLE
> - Keep the code human-readable, because I will inspect it. Do not overengineer: I prefer one clear
>   notebook to a complex library with many tests and documents.
> - Reuse the code and the chapter structure of experiment_5.ipynb, so that the experiments stay
>   standardized.
> - Use simple English. Explain terms that are not common in the naval industry the first time they
>   appear, for example "disjoint (nothing can belong to both classes)".
>
> BEFORE YOU FINISH
> - Run the notebook from top to bottom without errors. Saved answers must be reused, with no new calls.
> - Check that the numbers in the findings and the README match results/summary.csv.
> - Check that gunnerus.owl is unchanged and that each version differs from it only as described above.
> - Do not commit. I will review the results first.
