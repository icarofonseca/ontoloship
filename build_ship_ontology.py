"""
Ship physical ontology core, v0.2.

Builds, from Figure 2 and Tables 6 and 7 of the IMDC ontology paper:
  ship_core.owl          TBox: classes, definitions, SFI/OCX/STEP mappings,
                         object properties with characteristics, disjointness,
                         restrictions
  ship_core_shapes.ttl   SHACL shapes for the rules OWL cannot check
                         (open world): every derivative refers to a physical
                         entity, a connection joins at least two ports, ...
  ship_examples.owl      Small CBox + ABox with the Table 7 examples,
                         importing ship_core.owl (optional, for testing)
  catalog-v001.xml       Lets Protege find ship_core.owl when opening examples

Usage:
    pip install owlready2           (pyshacl too, if you want --check)
    python build_ship_ontology.py             # build the files
    python build_ship_ontology.py --check     # build, then run HermiT + SHACL
                                              # (HermiT needs Java installed)
"""
import re
import sys
import types

from owlready2 import (
    AllDisjoint, AnnotationProperty, DataProperty, FunctionalProperty,
    ObjectProperty, SymmetricProperty, Thing, TransitiveProperty,
    World, locstr,
)

# ---------------------------------------------------------------------------
# 1. Settings
# ---------------------------------------------------------------------------
BASE_IRI = "http://example.org/ship-core#"          # change to your namespace
EXAMPLES_IRI = "http://example.org/ship-examples#"
VERSION = "0.2"
CORE_FILE = "ship_core.owl"
SHAPES_FILE = "ship_core_shapes.ttl"
EXAMPLES_FILE = "ship_examples.owl"
BUILD_EXAMPLES = True

PROV = "http://www.w3.org/ns/prov#"
SKOS = "http://www.w3.org/2004/02/skos/core#"
DCT = "http://purl.org/dc/terms/"

# ---------------------------------------------------------------------------
# 2. Class hierarchy (Figure 2). Siblings in the physical tree are disjoint
#    (paper 6.1: "three disjoint kinds"; 6.2: Plate and Pump inconsistent).
# ---------------------------------------------------------------------------
PHYSICAL_TREE = {
    "PhysicalEntity": {
        "MaterialObject": {
            "Ship": {},
            "StructuralItem": {
                "Plate": {}, "Stiffener": {}, "PrimarySupportingMember": {},
                "StructuralAssembly": {
                    "DeckStructure": {}, "BulkheadStructure": {},
                    "ShellStructure": {}, "Superstructure": {},
                    "Deckhouse": {}, "Foundation": {},
                },
            },
            "Equipment": {
                "Engine": {}, "ElectricMachine": {}, "Pump": {},
                "Propeller": {}, "DeckMachine": {}, "HatchCover": {},
            },
            "DistributedItem": {"Pipe": {}, "Valve": {}, "Duct": {}, "Cable": {}},
        },
        "Space": {
            "ShipRegion": {},
            "Compartment": {"Tank": {}, "CargoHold": {}, "Void": {}},
        },
        "Interface": {"Port": {}, "Connection": {}},
    },
}

# Derivative subclasses are NOT made disjoint: e.g. a drawing can be both a
# Document and a Representation.
DERIVATIVE_TREE = {
    "Derivative": {
        "System": {}, "Function": {}, "Requirement": {},
        "CharacteristicValue": {}, "DesignItem": {}, "DesignState": {},
        "Representation": {}, "Document": {}, "AnalysisResult": {},
    },
}

# ---------------------------------------------------------------------------
# 3. Table 6: definitions and mapping targets.
#    class: (definition, SFI mapping, OCX/STEP mapping, source)
#    A row's values go on the group class; subclasses inherit the meaning.
# ---------------------------------------------------------------------------
T6 = "IMDC paper, Table 6"
T6_IACS = "IMDC paper, Table 6; paraphrased from IACS Common Structural Rules (2025)"
TXT = "IMDC paper, section 6.1"

CLASS_INFO = {
    "Ship": ("Complete floating unit composed of hull structure, equipment "
             "and distributed items", "N/A", "OCX Vessel; AP215, AP218", T6_IACS),
    "StructuralItem": ("Element of the load-carrying hull structure",
                       "Main group 2", "OCX Plate, Stiffener; AP218 plate, profile", T6_IACS),
    "StructuralAssembly": ("Plates, stiffeners and members acting together as "
                           "one load-carrying structure", "Main group 2",
                           "OCX Panel with function type; AP218 assembly", T6_IACS),
    "Equipment": ("Manufactured unit installed to perform work, not part of the "
                  "load-carrying structure", "Main groups 3 to 6",
                  "Outside OCX core; AP239 part", T6),
    "DistributedItem": ("Part of a pipe, duct or cable network running through "
                        "the ship", "Under the serving system, main groups 7 and 8",
                        "Vendor CAD; historical STEP piping and cableway protocols", T6),
    "Space": ("Bounded volume of the ship that contains no structure of its own",
              "Not coded as spaces", "OCX Compartment; AP215 compartment", T6_IACS),
    "Interface": ("Place or means of joining material objects", "None",
                  "AP239 interface; vendor connectors", T6),
    "Derivative": ("Thing derived from, or existing only as a description of, "
                   "the physical ship", "Classifies System and DesignItem",
                   "PLM Item, Part, Document; OCX metadata", T6),
    # Not in Table 6; worded from the text of section 6.1
    "MaterialObject": ("Physical entity that consists of matter and has mass",
                       None, None, TXT),
    "Port": ("Interface on a material object at which it can be joined",
             None, None, TXT),
    "Connection": ("Interface that joins two or more ports", None, None, TXT),
}

# ---------------------------------------------------------------------------
# 4. Table 7: relations.
#    name: dict(domain, range, inverse, chars, inverse_chars, parent, example)
#    "skos:Concept" ranges point into the CBox (SFI codes, phases, grades).
# ---------------------------------------------------------------------------
RELATIONS = {
    "aboutPhysical": dict(domain="Derivative", range="PhysicalEntity",
                          example="Super-property of every derivative-to-physical link (Figure 2)"),
    "partOf": dict(domain="PhysicalEntity", range="PhysicalEntity", inverse="hasPart",
                   chars=["transitive"], inverse_chars=["transitive"],
                   example="Plate partOf DeckStructure"),
    "locatedIn": dict(domain="MaterialObject", range="Space", inverse="contains",
                      example="BallastPump locatedIn EngineRoom"),
    "boundedBy": dict(domain="Space", range="MaterialObject", inverse="bounds",
                      example="WBT-3P boundedBy BulkheadStructure"),
    "adjacentTo": dict(domain="Space", range="Space", chars=["symmetric"],
                       example="WBT-3P adjacentTo CargoHold-3"),
    "hasPort": dict(domain="MaterialObject", range="Port", inverse="portOf",
                    inverse_chars=["functional"],
                    example="BallastPump hasPort Suction-1"),
    "connectsPort": dict(domain="Connection", range="Port",
                         example="Flange-12 connectsPort Suction-1 (at least two ports)"),
    "mountedOn": dict(domain="Equipment", range="StructuralItem",
                      example="MainEngine mountedOn EngineSeating"),
    "groups": dict(domain="System", range="PhysicalEntity", parent="aboutPhysical",
                   example="BallastSystem groups BallastPump"),
    "performsFunction": dict(domain="System", range="Function",
                             example="BallastSystem performsFunction BallastWaterTransfer"),
    "constrains": dict(domain="Requirement", range="PhysicalEntity", parent="aboutPhysical",
                       example="Req-17 constrains WBT-3P"),
    "characterises": dict(domain="CharacteristicValue", range="PhysicalEntity",
                          parent="aboutPhysical", example="Volume-1 characterises WBT-3P"),
    "describes": dict(domain="Representation", range="PhysicalEntity", parent="aboutPhysical",
                      example="WBT-3P-geometry describes WBT-3P"),
    "stateOf": dict(domain="DesignState", range="DesignItem",
                    example="ME-state-3 stateOf ME-item"),
    "inPhase": dict(domain="DesignState", range="skos:Concept", chars=["functional"],
                    example="ME-state-3 inPhase BasicDesign"),
    "classifiedAs": dict(domain=None, range="skos:Concept",
                         example="BallastSystem classifiedAs SFI 801"),
    "madeOf": dict(domain="MaterialObject", range="skos:Concept",
                   example="Plate-101 madeOf AH36 (material grade)"),
}

# Attributes (datatype properties). Section 6.2: "each [design state] in one
# phase and revision".
ATTRIBUTES = {
    "revision": dict(domain="DesignState", range=str, functional=True,
                     definition="Revision identifier of a design state",
                     source="IMDC paper, section 6.2"),
}


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------
def camel_to_label(name):
    return re.sub(r"(?<!^)(?=[A-Z])", " ", name).lower()


def build_core(world):
    onto = world.get_ontology(BASE_IRI.rstrip("#"))
    prov = onto.get_namespace(PROV)
    skos = onto.get_namespace(SKOS)
    dct = onto.get_namespace(DCT)
    C = {}

    with onto:
        # --- annotation properties -------------------------------------
        with skos:
            class definition(AnnotationProperty): pass
            class example(AnnotationProperty): pass
            Concept = types.new_class("Concept", (Thing,))
        with dct:
            class source(AnnotationProperty): pass

        class sfiMapping(AnnotationProperty):
            label = [locstr("SFI mapping", "en")]
            comment = ["Corresponding SFI group(s), as text (Table 6)."]

        class ocxStepMapping(AnnotationProperty):
            label = [locstr("OCX or STEP mapping", "en")]
            comment = ["Corresponding OCX element or STEP AP concept, as text (Table 6)."]

        onto.metadata.versionInfo.append(VERSION)
        onto.metadata.comment.append(
            "Ship physical ontology core: classes (Figure 2), definitions and "
            "mappings (Table 6), relations (Table 7).")

        # --- classes ---------------------------------------------------
        def build_tree(tree, parent, disjoint):
            siblings = []
            for name, children in tree.items():
                cls = types.new_class(name, (parent,))
                cls.label = [locstr(camel_to_label(name), "en")]
                C[name] = cls
                siblings.append(cls)
                build_tree(children, cls, disjoint)
            if disjoint and len(siblings) > 1:
                AllDisjoint(siblings)

        build_tree(PHYSICAL_TREE, Thing, disjoint=True)
        with prov:
            ProvEntity = types.new_class("Entity", (Thing,))
        build_tree(DERIVATIVE_TREE, ProvEntity, disjoint=False)
        AllDisjoint([C["PhysicalEntity"], C["Derivative"]])

        for name, (defn, sfi, ocx, src) in CLASS_INFO.items():
            cls = C[name]
            cls.definition = [locstr(defn, "en")]
            cls.source = [src]
            if sfi:
                cls.sfiMapping = [sfi]
            if ocx:
                cls.ocxStepMapping = [ocx]

        # --- object properties ----------------------------------------
        def resolve(n):
            return Concept if n == "skos:Concept" else C[n]

        char_map = {"transitive": TransitiveProperty, "symmetric": SymmetricProperty,
                    "functional": FunctionalProperty}
        P = {}
        for name, r in RELATIONS.items():
            bases = [P[r["parent"]] if r.get("parent") else ObjectProperty]
            bases += [char_map[c] for c in r.get("chars", [])]
            prop = types.new_class(name, tuple(bases))
            prop.label = [locstr(camel_to_label(name), "en")]
            if r.get("domain"):
                prop.domain = [resolve(r["domain"])]
            prop.range = [resolve(r["range"])]
            prop.example = [r["example"]]
            prop.source = ["IMDC paper, Table 7"]
            P[name] = prop

            if r.get("inverse"):
                ibases = [ObjectProperty] + [char_map[c] for c in r.get("inverse_chars", [])]
                inv = types.new_class(r["inverse"], tuple(ibases))
                inv.label = [locstr(camel_to_label(r["inverse"]), "en")]
                inv.domain = [resolve(r["range"])]
                inv.range = [resolve(r["domain"])]
                inv.source = ["IMDC paper, Table 7"]
                prop.inverse_property = inv
                P[r["inverse"]] = inv

        # --- datatype properties (attributes) -------------------------
        for name, a in ATTRIBUTES.items():
            bases = (DataProperty, FunctionalProperty) if a["functional"] else (DataProperty,)
            prop = types.new_class(name, bases)
            prop.label = [locstr(camel_to_label(name), "en")]
            prop.domain = [C[a["domain"]]]
            prop.range = [a["range"]]
            prop.definition = [locstr(a["definition"], "en")]
            prop.source = [a["source"]]

        # --- class restrictions ---------------------------------------
        # Table 7: a connection joins at least two ports
        C["Connection"].is_a.append(P["connectsPort"].min(2, C["Port"]))
        # Section 5.4: every derivative refers to at least one physical entity
        C["Derivative"].is_a.append(P["aboutPhysical"].some(C["PhysicalEntity"]))

    return onto, C, P


def write_shapes():
    """SHACL: the closed-world checks the paper assigns to SHACL (section 6.2)."""
    ttl = f"""@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix sc:   <{BASE_IRI}> .
@prefix sch:  <{BASE_IRI.rstrip('#')}/shapes#> .

# Validate with RDFS inference on, so that groups / constrains / characterises /
# describes count as aboutPhysical (they are its subproperties).

sch:DerivativeShape a sh:NodeShape ;
    sh:targetClass sc:Derivative ;
    sh:property [
        sh:path sc:aboutPhysical ;
        sh:class sc:PhysicalEntity ;
        sh:minCount 1 ;
        sh:message "A derivative must refer to at least one physical entity." ;
    ] .

sch:ConnectionShape a sh:NodeShape ;
    sh:targetClass sc:Connection ;
    sh:property [
        sh:path sc:connectsPort ;
        sh:class sc:Port ;
        sh:minCount 2 ;
        sh:message "A connection must join at least two ports." ;
    ] .

sch:PortShape a sh:NodeShape ;
    sh:targetClass sc:Port ;
    sh:property [
        sh:path sc:portOf ;
        sh:maxCount 1 ;
        sh:message "A port belongs to at most one material object." ;
    ] .

sch:DesignStateShape a sh:NodeShape ;
    sh:targetClass sc:DesignState ;
    sh:property [
        sh:path sc:stateOf ; sh:class sc:DesignItem ;
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:message "A design state belongs to exactly one design item." ;
    ] ;
    sh:property [
        sh:path sc:inPhase ; sh:minCount 1 ; sh:maxCount 1 ;
        sh:message "A design state is in exactly one phase." ;
    ] ;
    sh:property [
        sh:path sc:revision ; sh:datatype xsd:string ;
        sh:minCount 1 ; sh:maxCount 1 ;
        sh:message "A design state has exactly one revision." ;
    ] .
"""
    with open(SHAPES_FILE, "w", encoding="utf-8") as f:
        f.write(ttl)


def build_examples(world, core, C, P):
    """CBox (SKOS concept schemes) + ABox with the examples of Table 7."""
    ex = world.get_ontology(EXAMPLES_IRI.rstrip("#"))
    ex.imported_ontologies.append(core)
    skos = ex.get_namespace(SKOS)
    Concept = skos.Concept

    with ex:
        with skos:
            ConceptScheme = types.new_class("ConceptScheme", (Thing,))
            class inScheme(ObjectProperty): pass
            class prefLabel(AnnotationProperty): pass
            class notation(DataProperty): pass

        def concept(name, label, scheme, notation_=None):
            c = Concept(name)
            c.prefLabel = [locstr(label, "en")]
            c.inScheme = [scheme]
            if notation_:
                c.notation = [notation_]
            return c

        # CBox
        phases = ConceptScheme("DesignPhaseScheme")
        grades = ConceptScheme("MaterialGradeScheme")
        sfi = ConceptScheme("SFICodeScheme")
        basic = concept("BasicDesign", "basic design", phases)
        ah36 = concept("AH36", "AH36 higher-strength hull steel", grades)
        sfi801 = concept("SFI-801", "Ballast systems, solid ballast", sfi, "801")

        # ABox, one line per Table 7 example
        I = lambda cls, name: C[cls](name)
        plate = I("Plate", "Plate-101")
        deck = I("DeckStructure", "Deck-2")
        pump = I("Pump", "BallastPump-BP01")
        er = I("Compartment", "EngineRoom")
        wbt = I("Tank", "WBT-3P")
        bhd = I("BulkheadStructure", "Bulkhead-Fr45")
        hold = I("CargoHold", "CargoHold-3")
        suction = I("Port", "Suction-1")
        pipe = I("Pipe", "Pipe-SP07")
        pipe_end = I("Port", "SP07-End-A")
        flange = I("Connection", "Flange-12")
        me = I("Engine", "MainEngine")
        seat = I("Foundation", "EngineSeating")
        system = I("System", "BallastSystem")
        func = I("Function", "BallastWaterTransfer")
        vol = I("CharacteristicValue", "Volume-1")
        me_item = I("DesignItem", "ME-item")
        me_state = I("DesignState", "ME-state-3")

        plate.partOf = [deck]
        pump.locatedIn = [er]
        wbt.boundedBy = [bhd]
        wbt.adjacentTo = [hold]
        pump.hasPort = [suction]
        pipe.hasPort = [pipe_end]
        flange.connectsPort = [suction, pipe_end]
        me.mountedOn = [seat]
        system.groups = [pump, pipe]
        system.performsFunction = [func]
        system.classifiedAs = [sfi801]
        vol.characterises = [wbt]
        func.aboutPhysical = [pump]
        me_item.aboutPhysical = [me]
        me_state.aboutPhysical = [me]
        me_state.stateOf = [me_item]
        me_state.inPhase = basic
        me_state.revision = "C"
        plate.madeOf = [ah36]

    return ex


def write_catalog():
    with open("catalog-v001.xml", "w", encoding="utf-8") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<catalog prefer="public" xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
    <uri name="{BASE_IRI.rstrip('#')}" uri="{CORE_FILE}"/>
</catalog>
""")


def check(world):
    """Consistency with HermiT, a disjointness test, then SHACL on the examples."""
    from owlready2 import sync_reasoner, OwlReadyInconsistentOntologyError
    with world.get_ontology(EXAMPLES_IRI.rstrip("#")):
        sync_reasoner(world, infer_property_values=True, debug=0)
    print("HermiT: core + examples are consistent")
    print("  inferred: Deck-2 hasPart",
          [i.name for i in world[EXAMPLES_IRI + "Deck-2"].hasPart])

    # Negative test in a throwaway world: Plate and Pump at once must fail
    w2 = World()
    core2, C2, _ = build_core(w2)
    with core2:
        bad = C2["Plate"]("Bad-1")
        bad.is_a.append(C2["Pump"])
    try:
        sync_reasoner(w2, debug=0)
        print("Disjointness test: FAILED (no inconsistency found)")
    except OwlReadyInconsistentOntologyError:
        print("Disjointness test: Plate + Pump correctly reported inconsistent")

    try:
        from pyshacl import validate
        from rdflib import Graph
    except ImportError:
        print("pyshacl not installed; skipping SHACL")
        return
    g = Graph()
    g.parse(CORE_FILE)
    g.parse(EXAMPLES_FILE)
    conforms, _, text = validate(g, shacl_graph=Graph().parse(SHAPES_FILE),
                                 inference="rdfs")
    print("SHACL on examples:", "conforms" if conforms else "VIOLATIONS\n" + text)


def main():
    world = World()
    core, C, P = build_core(world)
    core.save(file=CORE_FILE, format="rdfxml")
    write_shapes()
    print(f"Saved {CORE_FILE}: {len(C)} classes, "
          f"{len(list(core.object_properties()))} object properties, "
          f"{len(list(core.data_properties()))} data properties")
    print(f"Saved {SHAPES_FILE}")
    if BUILD_EXAMPLES:
        ex = build_examples(world, core, C, P)
        ex.save(file=EXAMPLES_FILE, format="rdfxml")
        write_catalog()
        print(f"Saved {EXAMPLES_FILE} and catalog-v001.xml")
    if "--check" in sys.argv:
        check(world)


if __name__ == "__main__":
    main()
