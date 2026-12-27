# ontoloship

![Alt text](./figure_2.png)

## How to build the ontology

The Python script builds the ship ontology as an OWL file. It requires
[uv](https://docs.astral.sh/uv/getting-started/installation/) and the
`owlready2` Python package.

From the repository directory, create a virtual environment and activate it:

**Windows (PowerShell):**

```powershell
uv venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```sh
uv venv .venv
source .venv/bin/activate
```

Install the dependency into the virtual environment and run the script:

```sh
uv pip install owlready2
python build_ship_ontology.py
```

The script writes `ship_core.owl` in the current directory as RDF/XML, which
can be opened in Protégé. Running it from the repository directory overwrites
the existing `ship_core.owl`, so save any changes to that file first.

When finished, run `deactivate` to leave the virtual environment.

## Convert Gunnerus metadata to OWL

After building the core ontology and installing `owlready2`, run:

```sh
python parse_gunnerus_metadata.py
```

This reads `database/gunnerus_metadata.json` and `ship_core.owl`, and creates
`gunnerus.owl`. The output is a self-contained copy of the core ontology with
a ship individual, numbered tank individuals, and metadata records. The core
file and builder are not changed. Use `--input`, `--core`, and `--output` to
choose other paths; use `--force` to replace an existing output file.

The metadata records preserve the complete JSON structure, including array
order, repeated entries, nulls, source notes, and correction or supersession
warnings. Each record has a JSON Pointer; `MetadataEntry` individuals carry
keys, indexes, types, literal values, and links to nested records. Tank, deck,
space, and equipment entries have specific record classes. Numbered tank
records link to `Tank` individuals; unnumbered tank and equipment entries
remain records because some refer to duplicates, optional items, groups, or
corrected identifications. The source says the tank data is superseded, so the
generated individuals should not be assumed to describe the vessel's current
state. The output retains the core ontology IRI and is an extended copy, not a
separate ontology to import alongside the original.

## Interactive report of the experiments

[docs/index.html](./docs/index.html) summarises the six experiments in
`Onthology_Verification/`. Open it with a double-click, or publish it with GitHub Pages:
**Settings > Pages > Deploy from a branch**, then choose the branch and the folder `/docs`.

All scores come from the saved results. After a new run, update them from the
repository root (Python only, no packages and no API calls):

```sh
python docs/build_data.py
```

The text in `docs/index.html` is written by hand, so check it after a new run.

![Alt text](./table_6.1.png)

![Alt text](./table_6.2.png)

![Alt text](./table_7.png)
