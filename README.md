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
