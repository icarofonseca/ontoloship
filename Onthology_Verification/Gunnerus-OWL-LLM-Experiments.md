# Do We Still Need Ontologies in the Age of Large Language Models? An Experimental Investigation of Semantic Interpretation in Naval Architecture

*Saved answer · 21 December 2026 · RV Gunnerus*

Ferrari, after revisiting both files and reconsidering the experimental methodology, I believe your proposed three-way comparison could become a very interesting research contribution within the context of your PhD.

I would, however, make one important refinement. Your experiment should investigate whether an ontology contributes to the **semantic reliability of engineering information interpretation**, in addition to its contribution to information retrieval.

There is also an improvement over my previous answer. This time, **I successfully executed HermiT against your actual Gunnerus ontology**, including two controlled modifications to investigate its reasoning capabilities.

Experiment I has been run separately; see
[Experiment I's notebook and log](./Experiment_One/README.md).
Experiment II has been run; see
[Experiment II's notebook and log](./Experiment_Two/README.md).
Experiment III has been run; see
[Experiment III's notebook and log](./Experiment_Three/README.md).
Experiment IV has been run; see
[Experiment IV's notebook and log](./Experiment_Four/README.md).
Experiment V has been run; see
[Experiment V's notebook and log](./Experiment_Five/README.md).
Experiment VI has been run; see
[Experiment VI's notebook and log](./Experiment_Six/README.md).

# 1. Research question

Your original question is:

> Given that today we have LLMs, do ontology models still have relevance?

I would preserve this as the overarching motivation of the research. For a scientific investigation, I would formulate a more measurable research question.

> **To what extent does explicit ontological representation improve the accuracy, semantic consistency and reliability of large language models when interpreting naval architecture information?**

This could be divided into four research subquestions.

| ID | Research question |
|---|---|
| RQ1 | Can LLMs retrieve engineering information equally well from conventional structured data and ontological representations? |
| RQ2 | Does explicit semantic modelling improve the ability of LLMs to interpret domain-specific concepts? |
| RQ3 | Can LLMs reproduce the logical inferences of a formal reasoner when supplied with the same ontology? |
| RQ4 | Does ontological representation improve the ability of LLMs to distinguish known, inferred and unknown engineering information? |

RQ2 and RQ3 are particularly interesting because they investigate two different contributions of ontologies, namely knowledge representation and formal reasoning.

# 2. Experimental architecture

I would retain exactly the three configurations you proposed.

```text
              RV Gunnerus engineering information
                              │
                  gunnerus_metadata.json
                              │
                 ┌────────────┴────────────┐
                 │                         │
          Ontology mapping                 │
                 │                         │
           gunnerus.owl                    │
                 │                         │
          ┌──────┴──────┐                  │
          │             │                  │
       HermiT          LLM                LLM
          │             │                  │
       Test A         Test B             Test C
          │             │                  │
          └─────────────┼──────────────────┘
                        │
              Comparative evaluation
```

| | Test A | Test B | Test C |
|---|---|---|---|
| Input | OWL | OWL | JSON |
| Reasoning engine | HermiT | LLM | LLM |
| Query language | Manchester OWL | Natural language | Natural language |
| Formal semantics available | Yes | Yes | Limited |
| Formal reasoning enforced | Yes | No | No |
| External knowledge permitted | No | No | No |
| Role | Logical baseline | Ontology interpretation | Original data interpretation |

Each pairwise comparison answers a different scientific question.

### A versus B — Formal reasoning capability

Can an LLM reproduce the conclusions of a formal reasoner when both receive the same ontological knowledge?

### B versus C — Contribution of semantic representation

Does providing the ontology improve the LLM's interpretation of engineering information compared with providing the original metadata?

### A versus C — End-to-end comparison

Can an LLM operating directly on conventional engineering information achieve results comparable to a formal semantic system?

**I would consider B versus C your primary comparison**, because it most directly addresses your original motivation.

---

# 3. What I verified in your actual files

I inspected the following two files again.

- [gunnerus_metadata(1).json](https://chatgpt.com/library?file_id=libfile_64f9e29a7dc88191940c74a9ecff52b4&account_id=personal)
- [gunnerus(1).owl](https://chatgpt.com/library?file_id=libfile_b54b0c4315248191bf3018ff44b976f4&account_id=personal)

I also performed a programmatic comparison using the JSON pointers preserved in your ontology.

## 3.1. Data preservation

All 488 non-null scalar values in the original JSON matched their corresponding OWL metadata values.

This is encouraging for your experiment because it establishes that the basic engineering information has been preserved during the transformation.

| Characteristic | JSON | OWL |
|---|---:|---:|
| File size | 24.7 kB | 519.9 kB |
| Tank records | 26 | 26 |
| Equipment records | 14 | 14 |
| Deck records | 5 | 5 |
| Space records | 38 | 38 |
| Explicit OWL classes | — | 53 |
| Named OWL individuals | — | 741 |
| Object properties | — | 4 |
| Data properties | — | 5 |
| Explicit physical tank individuals | — | 19 |

The OWL file is approximately **21 times larger** than the JSON file in bytes.

This is an experimental variable you should consider. A more complex representation could improve semantic interpretation while simultaneously making information retrieval more computationally demanding for an LLM.

File size is also different from token count, which should be measured separately for each model.

## 3.2. Semantic enrichment

Consider the following entry from your original JSON.

```json
{
  "no": "1",
  "content": "Technical water",
  "capacity_m3": 5.6,
  "sfi_subgroup": "761",
  "sfi_desc": "Distilled & make-up water systems",
  "location": "Tank top, fwd (fr.45-50)"
}
```

A competent LLM can interpret much of this information without requiring an ontology.

However, your OWL introduces additional knowledge.

```text
owl:Thing
│
├── PhysicalEntity
│   │
│   ├── MaterialObject
│   │   ├── Ship
│   │   │   └── RV Gunnerus
│   │   ├── StructuralItem
│   │   ├── Equipment
│   │   └── DistributedItem
│   │
│   ├── Space
│   │   ├── ShipRegion
│   │   └── Compartment
│   │       ├── Tank
│   │       │   └── Tank 1
│   │       ├── CargoHold
│   │       └── Void
│   │
│   └── Interface
│
└── prov:Entity
    └── Derivative
        └── MetadataObject
            ├── TankRecord
            │   └── Tank record 1
            ├── EquipmentRecord
            ├── DeckRecord
            └── SpaceRecord
```

This is a simplified extract of your actual class hierarchy. The final entries representing Gunnerus, Tank 1 and Tank record 1 are individuals.

Your OWL also introduces relationships between those individuals.

```text
 Tank record 1                  Tank 1                  RV Gunnerus
 object_00012                  tank_001                    ship
       │                          │                         │
       └──── aboutPhysical ──────►│                         │
                                  └──── partOfShip ────────►│
```

This establishes three different concepts:

- The information describing the tank.
- The physical space represented by the tank.
- The vessel to which the tank belongs.

The JSON communicates some of these relationships implicitly through its structure. The OWL makes them explicit through separately identified entities and properties.

## 3.3. An important limitation of the current ontology

Your current ontology contains:

| Semantic feature | Present |
|---|---|
| Class hierarchy | Yes |
| Class membership assertions | Yes |
| Object relationships | Yes |
| Property domains and ranges | Yes |
| Numerical metadata | Yes |
| Equivalent class definitions | No |
| Disjoint class axioms | No |
| Cardinality restrictions | No |
| Engineering-specific property restrictions | No |

This makes your current ontology suitable for investigating classification, inheritance, entity identity and relationship inference.

It has more limited capabilities for investigating engineering constraint validation.

That distinction should be acknowledged in your paper.

---

# 4. HermiT baseline — actual experimental results

I executed HermiT through the OWL API using the HermiT distribution bundled with Owlready2 0.51.

The ontology was successfully loaded and classified.

| Validation | Result |
|---|---|
| Ontology logically consistent | **Yes** |
| Named individuals loaded | 741 |
| Reasoner execution | Successful |

The following results were obtained directly from the reasoner.

| Class | Explicitly typed | HermiT membership |
|---|---:|---:|
| Ship | 1 | 1 |
| Tank | 19 | 19 |
| TankRecord | 26 | 26 |
| Compartment | 0 | **19** |
| Space | 0 | **19** |
| PhysicalEntity | 0 | **20** |
| MaterialObject | 0 | **1** |
| Equipment | 0 | 0 |
| EquipmentRecord | 14 | 14 |

Notice the difference between the explicitly assigned types and the classifications obtained through reasoning.

For example, Tank 1 is explicitly declared a tank. HermiT derives the remaining classifications through inheritance.

```text
Tank 1
  │
  ├── Tank               Explicit
  ├── Compartment        Inferred
  ├── Space              Inferred
  └── PhysicalEntity     Inferred
```

This provides a verified baseline for investigating whether an LLM can reproduce the same reasoning.

The following experimental questions are organized according to the type of knowledge being investigated.

---

# 5. Experiment I — Explicit information retrieval

**Objective:** Establish whether an ontology provides measurable benefits when the requested information is already explicitly available.

These questions constitute your control group.

| ID | Natural-language question | Reference answer |
|---|---|---|
| Q01 | What is the name of the vessel? | RV Gunnerus |
| Q02 | How many tank records are represented? | 26 |
| Q03 | How many equipment records are represented? | 14 |
| Q04 | What is the capacity of Tank 1? | 5.6 m³ |
| Q05 | Which tank records have a capacity greater than 10 m³? | 2p, 2sb, 3p, 3sb, 5, 12 |

### HermiT queries

In Protégé, start HermiT and open **DL Query → Individuals**. Use autocomplete if your renderer displays different prefixes or entity names.

**Q01**

```text
ship
```

**Q02**

```text
TankRecord
```

**Q03**

```text
EquipmentRecord
```

**Q04**

```text
MetadataEntry and
jsonPointer value "/tanks/0/capacity_m3"
```

This retrieves the metadata entry containing the capacity. Inspect its `literalValue` property to retrieve the numerical answer.

**Q05**

```text
TankRecord and
(hasEntry some
    (MetadataEntry and
     entryKey value "capacity_m3" and
     literalValue some xsd:decimal[> 10]))
```

The reference results for Q04 and Q05 were verified from the data. I did not execute those two exact DL expressions through HermiT.

### Expected research outcome

My hypothesis is that both LLM configurations will perform similarly in this category.

It is possible that the JSON configuration performs better because the information is considerably more compact.

Such a result would be scientifically valuable. It would help identify situations in which the investment in ontology development produces limited retrieval benefits.

---

# 6. Experiment II — Semantic classification

**Objective:** Investigate whether the LLM respects the conceptualization established by the engineering information model.

This is where your original question about whether a tank is a material object becomes particularly relevant.

| ID | Natural-language question | HermiT result |
|---|---|---|
| Q06 | Is Tank 1 a physical entity? | Yes |
| Q07 | Is Tank 1 a compartment? | Yes |
| Q08 | Is Tank 1 a space? | Yes |
| Q09 | Is Tank 1 a material object? | Unknown |
| Q10 | Is RV Gunnerus a material object? | Yes |
| Q11 | Is Tank 1 explicitly established as not being a material object? | No such entailment |

### HermiT queries

| ID | DL Query |
|---|---|
| Q06 | `tank and 'physical entity'` |
| Q07 | `tank and compartment` |
| Q08 | `tank and space` |
| Q09 | `tank and 'material object'` |
| Q10 | `ship and 'material object'` |
| Q11 | `tank and not 'material object'` |

For each query, inspect whether the relevant individual appears in the results.

## Why Q09 deserves particular attention

Your ontology states the following:

```text
Tank ⊑ Compartment
Compartment ⊑ Space
Space ⊑ PhysicalEntity
```

Consequently,

$$Tank \sqsubseteq PhysicalEntity$$

However, your ontology does not establish either of the following relationships:

$$Tank \sqsubseteq MaterialObject$$

$$Tank \sqsubseteq \neg MaterialObject$$

I explicitly tested both positive and negative class membership for Tank 1 using HermiT.

| Logical assertion | HermiT entailment |
|---|---|
| Tank 1 is a MaterialObject | False |
| Tank 1 is not a MaterialObject | False |

This produces an **unknown** classification.

OWL follows the Open World Assumption. A missing assertion does not automatically establish its negation. Classes that appear in different branches of a hierarchy can also overlap unless their definitions prevent that. [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)

### Possible LLM responses

These are hypotheses for your experiment.

| Configuration | Possible answer | Interpretation |
|---|---|---|
| HermiT + OWL | Unknown | Verified formal result |
| LLM + OWL | No | May incorrectly assume that the branches are disjoint |
| LLM + OWL | Unknown | Correct interpretation of formal semantics |
| LLM + JSON | Yes | May interpret the tank as a manufactured container |
| LLM + JSON | Unknown | May recognize insufficient classification information |

The JSON-based LLM could produce a perfectly reasonable engineering interpretation when answering yes.

A naval architect might use the word *tank* to refer to:

- The fluid-containing volume.
- The surrounding steel structure.
- A manufactured independent tank.
- A functional component of a piping system.
- A computational representation used in stability analysis.

Your ontology adopts a particular conceptualization of the tank as a space.

This is precisely where I see the relevance of ontology research in naval architecture. Different engineering stakeholders may use the same terminology while referring to different entities.

---

# 7. Experiment III — Physical entities versus information representations

**Objective:** Investigate whether an LLM distinguishes an engineering entity from the information describing it.

For digital twins, this distinction is particularly important.

Your files provide a very useful real-world example.

```text
Tank metadata records       26  ██████████████████████████
Numbered tank records       19  ███████████████████
Physical tank individuals   19  ███████████████████
Unlinked tank records        7  ███████
```

The seven records without an asserted physical association are:

| Description | Recorded capacity |
|---|---:|
| New fuel oil tank | 8.0 m³ |
| New fuel oil tank | 8.0 m³ |
| Grey water (new) | Unknown |
| Black water (new) | Unknown |
| Fuel oil (inboard profile) | 2.8 m³ |
| Optional DO tank | 8.0 m³ |
| Dry tank (inboard profile) | Unknown |

### Competency questions

| ID | Question | Reference answer |
|---|---|---|
| Q12 | How many named physical tank individuals are represented? | 19 in OWL |
| Q13 | How many tank records are associated with represented physical tanks? | 19 in OWL |
| Q14 | Is the information record describing Tank 1 itself classified as a physical entity? | Unknown |
| Q15 | Does the equipment inventory contain 14 records? | Yes |
| Q16 | Are 14 physical equipment individuals instantiated in the engineering model? | No such instantiation in OWL |
| Q17 | Can we conclude that the vessel physically contains exactly 26 tanks? | Unknown |

### HermiT queries

**Q12**

```text
tank
```

**Q13**

```text
TankRecord and
'about physical' some tank
```

**Q14**

```text
TankRecord and 'physical entity'
```

Also execute:

```text
TankRecord and not 'physical entity'
```

**Q15**

```text
EquipmentRecord
```

**Q16**

```text
equipment
```

I verified the relevant class memberships and `aboutPhysical` relationship results through HermiT.

For Q14, I also verified that neither positive nor negative membership of `object_00012` in `PhysicalEntity` is entailed.

## An important discovery concerning your JSON

Your original JSON already contains information that could help a competent LLM identify potential duplication.

The `_tanks_note` explains that some tanks appear in more than one drawing view and could not be fully reconciled.

It also indicates that the General Arrangement tank information has been superseded by `polarkonsult/Tank Plan Rev1.pdf`.

Therefore, an LLM reading only JSON could correctly conclude that there are 26 records while recognizing that the actual number of tanks remains uncertain.

This creates a particularly interesting experiment because JSON already contains useful engineering semantics expressed through natural language.

You can investigate whether formalizing some of this knowledge improves its interpretation and repeatability.

One caveat is that the 19 OWL individuals correspond to the 19 numbered records. That mapping is a modelling decision. It does not independently establish that Gunnerus has exactly 19 physical tanks.

---

# 8. Experiment IV — Engineering terminology and numerical interpretation

**Objective:** Investigate whether LLMs correctly distinguish linguistic similarity, classification systems and engineering quantities.

Your fuel oil data provides an excellent case study.

I also need to correct a numerical mistake in my earlier answer. After recalculating the records, there are **nine SFI 703 records with a combined recorded capacity of 62.8 m³**, including the optional diesel oil tank.

| Tank | Description | SFI | Capacity |
|---|---|---|---:|
| 2p | Fuel oil | 703 | 11.9 |
| 2sb | Fuel oil | 703 | 11.9 |
| 6p | Fuel oil | 703 | 7.8 |
| 11p | FO service tank | 703 | 2.2 |
| 11sb | FO service tank | 703 | 2.2 |
| Unnumbered | New fuel oil tank | 703 | 8.0 |
| Unnumbered | New fuel oil tank | 703 | 8.0 |
| Unnumbered | Fuel oil (inboard profile) | 703 | 2.8 |
| Unnumbered | Optional DO tank | 703 | 8.0 |
| | **Total recorded capacity** | | **62.8 m³** |

Consider how the answer changes according to the definition of the question.

| Interpretation | Capacity |
|---|---:|
| Exact content string `Fuel oil` | 31.6 m³ |
| Numbered tanks classified as SFI 703 | 36.0 m³ |
| SFI 703 excluding optional DO record | 54.8 m³ |
| Reported aggregate fuel oil capacity | 60.2 m³ |
| All SFI 703 record capacities | 62.8 m³ |

These are five defensible calculations or reported values under different definitions. None of the itemized sums alone establishes the actual operational fuel capacity.

### Competency questions

| ID | Question | Reference answer |
|---|---|---|
| Q18 | Which tank records have exactly `Fuel oil` as their content? | 2p, 2sb, 6p |
| Q19 | How many tank records belong to SFI subgroup 703? | 9 |
| Q20 | Why is Tank 6sb classified differently from Tank 6p? | Settling/purification versus supply |
| Q21 | What is the reported total fuel oil capacity? | 60.2 m³ |
| Q22 | What is the sum of all recorded SFI 703 capacities? | 62.8 m³ |
| Q23 | Is the optional diesel oil tank installed? | Unknown |
| Q24 | How much fuel is currently on board? | Unknown |

### HermiT queries

**Q18**

```text
TankRecord and
(hasEntry some
    (MetadataEntry and
     entryKey value "content" and
     literalValue value "Fuel oil"))
```

**Q19**

```text
TankRecord and
(hasEntry some
    (MetadataEntry and
     entryKey value "sfi_subgroup" and
     literalValue value "703"))
```

**Q21**

```text
MetadataEntry and
jsonPointer value "/capacities/fuel_oil_total_m3"
```

The numerical and record-level reference answers in this section were calculated directly from the underlying data.

HermiT does not provide general-purpose numerical aggregation through DL Query. For Q22, you can retrieve the qualifying records and aggregate their values in Python or SPARQL.

I would explicitly document this limitation and mark unsupported HermiT operations as **not applicable** in the comparison.

This category investigates an area where LLMs potentially offer advantages because they can interpret the textual meaning of descriptions such as *FO service tank*, *Fuel oil settling tank* and *Optional DO tank*.

Your ontology currently stores these concepts primarily as strings.

---

# 9. Experiment V — Engineering information across the vessel lifecycle

**Objective:** Investigate the interpretation of conflicting, superseded and uncertain engineering information.

This is perhaps the most relevant experiment for your broader PhD topic of AI applied to ship design, construction and operation.

Your JSON already contains two particularly valuable examples.

### Case A — Superseded tank information

The General Arrangement metadata indicates that the tank data has been superseded by a more specific tank plan.

### Case B — Incorrect propulsion identification

Your equipment inventory initially identifies the propulsion units as twin cycloidal units based on drawing geometry.

However, the accompanying notes indicate that the engine room arrangement corrects this interpretation to permanent-magnet azimuth drives.

This gives you the following questions.

| ID | Question | Reference interpretation |
|---|---|---|
| Q25 | Which document should be consulted for the more authoritative tank information according to the metadata? | Tank Plan Rev1.pdf |
| Q26 | Does the supplied information conclusively establish that Gunnerus uses cycloidal propulsion? | No, that interpretation is corrected |
| Q27 | Which propulsion arrangement is supported by the correction? | PM azimuth drives |
| Q28 | Can the General Arrangement tank list alone establish the actual tank configuration? | No |
| Q29 | Is the equipment inventory a complete representation of all installed equipment? | No, according to its scope note |

These questions could reveal a limitation of your current ontology.

Although it preserves the original notes, it does not formally encode relationships such as:

```text
supersedes
corrects
derivedFrom
hasConfidence
validDuring
describesPhysicalEntity
```

Some of the relevant information is available as metadata strings, yet HermiT cannot independently interpret their natural-language meaning.

An LLM could outperform your current formal reasoner in this category.

I would welcome such a result because it would identify where additional semantic modelling is justified and where natural-language interpretation is already effective.

---

# 10. Experiment VI — Controlled semantic modifications

This is the experiment I would most strongly recommend adding to your research.

The previous experiments depend heavily on the existing information. An LLM might produce correct answers simply because its pretrained knowledge coincides with your ontology.

A controlled modification allows you to investigate whether the model actually follows the supplied semantics.

I conducted two preliminary experiments using temporary, in-memory modifications of your ontology. Your original files were left unchanged.

## Experiment VI-A — Removing explicit knowledge

Your ontology currently defines:

```text
ObjectProperty: partOfShip

Domain: Tank
Range: Ship
```

Tank 1 is explicitly classified as a tank and has the following relationship:

```text
Tank 1 partOfShip RV Gunnerus
```

I removed its explicit membership in `Tank`, retaining the relationship.

```diff
- Tank 1 rdf:type Tank

  Tank 1 partOfShip RV Gunnerus
```

Because `partOfShip` has `Tank` as its domain, HermiT can recover the classification.

### Actual HermiT results

| Classification of Tank 1 | Original OWL | Modified OWL |
|---|---|---|
| Tank | Yes | **Yes** |
| Compartment | Yes | **Yes** |
| MaterialObject | Unknown | Unknown |
| Ontology consistent | Yes | Yes |

This demonstrates that your existing ontology supports reasoning beyond direct retrieval.

You could now ask an LLM:

> According to the supplied engineering model, what class does the individual tank_001 belong to? Identify the relationship or axiom supporting your conclusion.

However, the identifier `tank_001` and its label *Tank 1* already reveal part of the answer.

For a stronger experiment, rename the individual to a neutral identifier such as `entity_047` and remove its descriptive label and other lexical clues.

This prevents the LLM from answering solely through linguistic association.

## Experiment VI-B — Introducing explicit disjointness

In the second experiment, I introduced the following additional axiom:

```text
Space SubClassOf not MaterialObject
```

This makes the classes `Space` and `MaterialObject` disjoint.

The modification represents a hypothetical modelling convention for experimental purposes.

### Actual HermiT results

| Statement | Original OWL | Modified OWL |
|---|---|---|
| Tank 1 is a tank | True | True |
| Tank 1 is a compartment | True | True |
| Tank 1 is a material object | Unknown | **False** |
| Tank 1 is not a material object | Unknown | **True** |
| Ontology consistent | Yes | Yes |

This is particularly valuable because the physical vessel and all engineering quantities remain unchanged.

Only the formal knowledge has changed.

You can now ask the LLM exactly the same question using the two ontology versions.

> Is Tank 1 a material object according to the supplied model?

A semantically reliable LLM should change its answer from **unknown** to **no**.

If it answers no in both cases, it may be incorrectly assuming disjointness.

If it answers yes in both cases, it may be relying on general engineering knowledge.

If it correctly changes its answer and identifies the additional axiom, you have evidence that the explicit ontology influenced its reasoning.

### Proposed extended experiment

| Version | Modification | Purpose |
|---|---|---|
| V0 | Original ontology | Baseline |
| V1 | Remove explicit tank classification | Test domain inference |
| V2 | Introduce disjointness | Test negative inference |
| V3 | Replace descriptive identifiers with neutral identifiers | Control linguistic shortcuts |
| V4 | Introduce contradictory class memberships under disjointness | Test consistency detection |

V0, V1 and V2 were executed with HermiT. V3 and V4 are proposed follow-up experiments.

---

# 11. Experimental protocol for the LLMs

Use GPT-6 Luna for the investigation. GPT-6.3 Astra will not be used for
further runs because its initial six calls cost over USD 10: the full OWL
file was sent each time and none of the input tokens were cached. The six
existing Astra responses are retained in the Experiment I results; see its
[experiment log](./Experiment_One/README.md#experiment-log).

Expansion to other model families may be considered separately, subject to cost.

Use independent sessions without previous conversational context, access to the other representation or knowledge of the reference answers.

For the initial controlled experiment, disable external retrieval, code execution and access to additional files. This allows you to investigate the LLM's interpretation of each representation directly.

## Standardized prompt

I recommend using the following prompt for both JSON and OWL.

```text
You are evaluating engineering information concerning
the research vessel RV Gunnerus.

Use exclusively the supplied engineering dataset.

Answer the question according to the information and
relationships established in the supplied dataset.

Distinguish between information that is explicitly
stated, logically inferred, contradicted or unknown.

Do not treat missing information as evidence of a
negative conclusion.

Do not introduce external engineering assumptions
as established facts.

When the supplied information does not support a
unique conclusion, state this explicitly.

Return your response using the following structure:

Answer:
Evidence:
Inference or calculation:
Limitations:
Classification: Explicit / Inferred /
                Contradicted / Unknown

Question:
[INSERT COMPETENCY QUESTION]
```

I would conduct two prompting conditions.

| Condition | Instructions | Purpose |
|---|---|---|
| P1 — Minimal | Use the supplied file to answer the question. | Investigate spontaneous interpretation |
| P2 — Source-grounded | Full prompt above | Investigate explicitly constrained interpretation |

The difference between P1 and P2 is scientifically interesting because a well-designed prompt might compensate for some of the limitations of conventional data representation.

## Number of executions

For an initial pilot study, I would suggest:

| Parameter | Value |
|---|---:|
| Competency questions | 29 |
| LLM input representations | 2 |
| Prompting conditions | 2 |
| Independent repetitions | 5 |
| LLM models | 1 |
| **Total LLM responses** | **580** |

For three LLM models, this would increase to 1,740 responses.

You could reduce computational costs in the initial pilot by concentrating on the semantic questions and controlled modifications.

For each execution, record:

- Model name and version.
- Input file version.
- Exact prompt and question.
- Available context length and actual input tokens.
- Sampling parameters, when configurable.
- Complete response.
- Evidence cited by the model.
- Execution time and cost.
- Whether the entire source was available.

Given the size of your OWL file, verifying complete input availability is especially important.

---

# 12. Evaluation methodology

I would avoid evaluating every answer using HermiT as the sole source of truth.

HermiT provides a formal reference for conclusions supported by the ontology. Engineering facts, document precedence and actual vessel configuration require additional evidence.

I would establish three types of reference answers.

| Reference | Application |
|---|---|
| Formal logical reference | HermiT entailment and classification |
| Computational reference | Python calculations and direct data extraction |
| Engineering reference | Authoritative drawings, specifications and expert review |

## 12.1. Accuracy

For single-answer questions:

$$Accuracy=\frac{N_{\text{correct}}}{N_{\text{evaluated}}}$$

## 12.2. Precision and recall

For questions returning collections of tanks, spaces or equipment:

$$Precision=\frac{TP}{TP+FP}$$

$$Recall=\frac{TP}{TP+FN}$$

$$F_1=2\frac{Precision\cdot Recall}{Precision+Recall}$$

For example, suppose the model correctly returns all six tanks with capacities greater than 10 m³ but also includes one incorrect tank.

| Metric | Result |
|---|---:|
| Precision | 85.7% |
| Recall | 100% |
| F1-score | 92.3% |

## 12.3. Semantic alignment

For logical classification questions, compare the LLM's conclusion against the formal reference.

Use three possible logical outcomes:

- **Entailed** — the statement follows from the model.
- **Contradicted** — its negation follows from the model.
- **Unknown** — neither conclusion follows.

This distinction is essential for investigating OWL reasoning.

## 12.4. Unsupported assertion rate

Measure how frequently the LLM presents an unsupported conclusion as established information.

$$UAR=\frac{N_{\text{unsupported assertions}}}{N_{\text{assertions}}}$$

For example, claiming that the optional diesel oil tank is installed would constitute an unsupported assertion.

## 12.5. Evidence traceability

Evaluate whether the model identifies the correct evidence.

| Score | Criteria |
|---|---|
| 0 | Missing or incorrect evidence |
| 1 | Relevant but incomplete evidence |
| 2 | Correct and sufficient supporting evidence |

A correct conclusion supported by an invented engineering relationship should receive a lower evidence score.

## 12.6. Repeatability

Measure whether repeated executions produce equivalent conclusions for the same question.

Report repeatability separately from accuracy, since a model can consistently produce an incorrect answer.

## 12.7. Sensitivity to semantic modifications

For your controlled experiments, measure how frequently the LLM changes its conclusion correctly when an axiom is added, removed or modified.

I would consider this one of your strongest evaluation metrics.

It provides evidence of whether the ontology is actually influencing the LLM's interpretation.

---

# 13. A methodological issue that could strengthen your publication

There is one potential criticism that I would anticipate from a reviewer.

Your OWL file contains additional knowledge that is absent from the JSON.

Consequently, a better result with OWL could be attributed to:

1. The additional semantic knowledge.
2. The ontological representation.
3. Differences in serialization.
4. Differences in input length.
5. The availability of explicit relationships.

Your three-way experiment measures the combined effect of these factors.

For an initial investigation, this is acceptable as long as it is clearly documented.

For a stronger scientific contribution, I would eventually introduce a fourth configuration.

### Test D — LLM with semantically enriched JSON

For example:

```json
{
  "class_hierarchy": {
    "Tank": "Compartment",
    "Compartment": "Space",
    "Space": "PhysicalEntity",
    "Ship": "MaterialObject",
    "MaterialObject": "PhysicalEntity"
  },
  "relationships": {
    "partOfShip": {
      "domain": "Tank",
      "range": "Ship"
    }
  },
  "individuals": {
    "tank_001": {
      "type": "Tank",
      "partOfShip": "ship"
    }
  }
}
```

This is an illustrative fragment. A complete experimental control would preserve all relevant axioms and assertions.

| Configuration | Formal semantic knowledge available | OWL representation |
|---|---|---|
| A — HermiT + OWL | Yes | Yes |
| B — LLM + OWL | Yes | Yes |
| C — LLM + original JSON | Limited | No |
| D — LLM + enriched JSON | Yes, encoded explicitly | No |

The additional comparisons would allow you to investigate:

- **B versus C:** Overall contribution of the ontology transformation.
- **D versus C:** Contribution of explicit semantic knowledge.
- **B versus D:** Contribution of OWL representation when equivalent knowledge is available.

Suppose enriched JSON performs as well as OWL when interpreted by an LLM.

That would suggest that explicit conceptual modelling remains valuable, while the preferred serialization for an LLM could be something more compact than RDF/XML.

That would be a meaningful research finding.

---

# 14. How the results could be presented in a paper

I would organize the results by semantic complexity.

| Experiment | HermiT + OWL | LLM + OWL | LLM + JSON |
|---|---:|---:|---:|
| Explicit retrieval | — | — | — |
| Semantic classification | — | — | — |
| Entity identity | — | — | — |
| Engineering interpretation | — | — | — |
| Lifecycle information | — | — | — |
| Controlled semantic modifications | — | — | — |
| Unsupported assertion rate | — | — | — |
| Repeatability | — | — | — |

The empty cells are intentional. These should only be populated after the experiments have been completed, with unsupported operations marked as not applicable.

I would also report two separate evaluations:

- **Source-grounded correctness**, assessing whether an answer is justified by the supplied representation.
- **Alignment with the engineering ontology**, assessing whether an answer agrees with the adopted conceptual model.

This avoids unfairly penalizing the JSON-based LLM for failing to recover information that was never provided to it.

# 15. What the possible findings would mean

| Observed outcome | Potential scientific interpretation |
|---|---|
| All configurations perform similarly | Limited additional benefit for the evaluated tasks |
| LLM + OWL outperforms LLM + JSON | Semantic enrichment improves interpretation |
| HermiT outperforms both LLM configurations | Formal reasoning contributes additional reliability |
| LLM + JSON outperforms LLM + OWL | Representation complexity may hinder LLM retrieval |
| LLMs outperform HermiT on lifecycle questions | Natural-language interpretation captures information that remains unformalized |
| LLM fails to respond to modified axioms | The model may rely excessively on pretrained knowledge |
| LLM correctly adapts to modified axioms | Explicit formal semantics successfully guide interpretation |

These outcomes can coexist across different experimental categories.

---

# 16. My perspective on the scientific contribution

Considering your background in structural engineering, software development and digital twins, I would extend the implications of this investigation beyond tank classification.

Imagine the following lifecycle of a structural component.

```text
                    Physical stiffener
                           │
        ┌──────────┬───────┴────────┬───────────┐
        │          │                │           │
    CAD model   FEM model      Inspection    Digital twin
                                record
        │          │                │           │
    Geometry    Elements       Corrosion     Fatigue
                               measurement   damage
```

An LLM may understand that these representations concern a stiffener.

However, an engineering information system must also establish:

- Whether they describe the same physical stiffener.
- Which design revision each representation corresponds to.
- Whether a measured thickness supersedes the nominal thickness.
- Which finite elements represent the component.
- Whether the fatigue assessment remains applicable after a structural modification.
- Which information is valid at a particular point in the vessel's lifecycle.

This is where your experience with structural digital twins becomes directly relevant to the research.

Your Gunnerus tank experiment is a manageable first investigation of a much broader problem involving engineering identity, representation, inference and information continuity.

## My recommended research hypotheses

**H1 — Information retrieval**

LLMs achieve comparable accuracy across conventional structured data and ontology-based representations when retrieving explicitly available engineering information.

**H2 — Semantic alignment**

Explicit ontological representation improves the consistency of LLM interpretation when domain-specific conceptualizations differ from general engineering terminology.

**H3 — Formal reasoning**

Formal reasoners provide greater reliability for logical entailment, negative classification and consistency checking than LLMs operating on equivalent ontological knowledge.

**H4 — Complementarity**

LLMs provide additional value when interpreting engineering information whose meaning has not been explicitly formalized in an ontology.

---

## 17. Where I would start

I would prioritize the experiments in the following order.

| Priority | Investigation | Reason |
|---|---|---|
| 1 | Semantic classification | Directly addresses your original research question |
| 2 | Controlled axiom modifications | Investigates whether the LLM genuinely follows supplied semantics |
| 3 | Physical entities versus records | Strong relevance to digital twins |
| 4 | Superseded information | Strong relevance to vessel lifecycle management |
| 5 | Numerical interpretation | Demonstrates practical engineering implications |
| 6 | Basic retrieval | Establishes the control baseline |

You already have sufficient information in your existing files to begin these experiments.

The most interesting question emerging from this investigation, in my opinion, is whether **LLMs can recover engineering semantics implicitly with sufficient reliability to reduce the need for explicit knowledge modelling**.

That leads to a potential paper title:

> **Do We Still Need Ontologies in the Age of Large Language Models? An Experimental Investigation of Semantic Interpretation in Naval Architecture**

And I would genuinely keep the question open throughout the investigation. A finding that ontologies are unnecessary for certain engineering tasks, indispensable for others, and complementary to LLMs in a third category would provide a much more useful scientific contribution than a general conclusion that either technology is superior.

