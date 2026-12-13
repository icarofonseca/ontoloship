"""
Build the ship physical ontology core (v0.1) as an OWL file for Protege.

Usage:
    pip install owlready2
    python build_ship_ontology.py
Output:
    ship_core.owl  (RDF/XML, opens directly in Protege)
"""
import re
import types

from owlready2 import (
    Thing, ObjectProperty, get_ontology, AllDisjoint,
)

# ---------------------------------------------------------------------------
# 1. Settings: change the IRI to your own namespace
# ---------------------------------------------------------------------------
BASE_IRI = "http://example.org/ship-core#"
OUTPUT_FILE = "ship_core.owl"
MAKE_SIBLINGS_DISJOINT = False   # set True if sibling classes should be disjoint

# ---------------------------------------------------------------------------
# 2. The class hierarchy from Figure 2, as nested dicts: {Class: {Subclass: {...}}}
#    Edit this tree to add, rename or move classes.
# ---------------------------------------------------------------------------
PHYSICAL_TREE = {
    "PhysicalEntity": {
        "MaterialObject": {
            "Ship": {},
            "StructuralItem": {
                "Plate": {},
                "Stiffener": {},
                "PrimarySupportingMember": {},
                "StructuralAssembly": {
                    "DeckStructure": {},
                    "BulkheadStructure": {},
                    "ShellStructure": {},
                    "Superstructure": {},
                    "Deckhouse": {},
                    "Foundation": {},
                },
            },
            "Equipment": {
                "Engine": {},
                "ElectricMachine": {},
                "Pump": {},
                "Propeller": {},
                "DeckMachine": {},
                "HatchCover": {},
            },
            "DistributedItem": {
                "Pipe": {},
                "Valve": {},
                "Duct": {},
                "Cable": {},
            },
        },
        "Space": {
            "ShipRegion": {},
            "Compartment": {
                "Tank": {},
                "CargoHold": {},
                "Void": {},
            },
        },
        "Interface": {
            "Port": {},
            "Connection": {},
        },
    },
}

DERIVATIVE_TREE = {
    "Derivative": {
        "System": {},
        "Function": {},
        "Requirement": {},
        "CharacteristicValue": {},
        "DesignItem": {},
        "DesignState": {},
        "Representation": {},
        "Document": {},
        "AnalysisResult": {},
    },
}


def camel_to_label(name: str) -> str:
    """'PrimarySupportingMember' -> 'primary supporting member'."""
    return re.sub(r"(?<!^)(?=[A-Z])", " ", name).lower()


def build_tree(tree: dict, parent, created: dict):
    """Recursively create classes from a nested dict under `parent`."""
    siblings = []
    for name, children in tree.items():
        cls = types.new_class(name, (parent,))
        cls.label = [camel_to_label(name)]
        created[name] = cls
        siblings.append(cls)
        build_tree(children, cls, created)
    if MAKE_SIBLINGS_DISJOINT and len(siblings) > 1:
        AllDisjoint(siblings)


def main():
    onto = get_ontology(BASE_IRI.rstrip("#"))
    prov = onto.get_namespace("http://www.w3.org/ns/prov#")
    created = {}

    with onto:
        # Physical side: PhysicalEntity and everything below it
        build_tree(PHYSICAL_TREE, Thing, created)

        # Derivative side: Derivative is a subclass of prov:Entity.
        # prov:Entity is only declared here (not imported); to import the
        # full PROV-O ontology, add it in Protege via Active ontology > Imports.
        with prov:
            ProvEntity = types.new_class("Entity", (Thing,))
        build_tree(DERIVATIVE_TREE, ProvEntity, created)

        # aboutPhysical: Derivative -> PhysicalEntity (dashed arrow in the figure)
        class aboutPhysical(ObjectProperty):
            domain = [created["Derivative"]]
            range = [created["PhysicalEntity"]]
            label = ["about physical"]

        # Sub-properties of aboutPhysical: the figure mentions them but does not
        # name them. Add yours here, e.g.:
        # class describes(aboutPhysical): pass
        # class specifies(aboutPhysical): pass

    onto.save(file=OUTPUT_FILE, format="rdfxml")
    print(f"Saved {len(created)} classes + aboutPhysical to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
