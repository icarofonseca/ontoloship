"""
Convert Gunnerus JSON metadata into a self-contained OWL file.

The original JSON structure is retained as metadata records so that uncertain
or superseded observations are not silently treated as current vessel facts.
"""
import argparse
import json
import math
from pathlib import Path

from owlready2 import DataProperty, ObjectProperty, World


ROOT = Path(__file__).resolve().parent
CORE_IRI = "http://example.org/ship-core"
DATA_IRI = "http://example.org/gunnerus#"


def validate_output_path(input_path: Path, core_path: Path, output_path: Path, force: bool):
    protected_paths = (input_path, core_path, Path(__file__), ROOT / "build_ship_ontology.py")
    if any(output_path.resolve() == path.resolve() for path in protected_paths):
        raise ValueError("The output must not overwrite an input or a parser script")
    if output_path.exists() and not force:
        raise FileExistsError(f"Output already exists: {output_path}. Use --force to replace it.")


def reject_invalid_number(value):
    raise ValueError(f"Invalid JSON number: {value}")


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load_metadata(input_path: Path):
    """Read the JSON and check the fields needed to identify the ship."""
    with input_path.open(encoding="utf-8") as file:
        metadata = json.load(
            file,
            parse_constant=reject_invalid_number,
            object_pairs_hook=reject_duplicate_keys,
        )
    if not isinstance(metadata, dict):
        raise ValueError("The metadata root must be a JSON object")

    identity = metadata.get("vessel_identity")
    if not isinstance(identity, dict):
        raise ValueError("vessel_identity.name must be a non-empty string")
    name = identity.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("vessel_identity.name must be a non-empty string")
    if "tanks" in metadata and not isinstance(metadata["tanks"], list):
        raise ValueError("tanks must be an array")
    return metadata


def define_metadata_schema(ontology):
    """Add classes and properties for preserving JSON in the core ontology."""
    namespace = ontology.get_namespace(DATA_IRI)
    with namespace:
        class MetadataObject(ontology.Derivative):
            pass

        class MetadataArray(ontology.Derivative):
            pass

        class MetadataEntry(ontology.Derivative):
            pass

        class TankRecord(MetadataObject):
            pass

        class EquipmentRecord(MetadataObject):
            pass

        class DeckRecord(MetadataObject):
            pass

        class SpaceRecord(MetadataObject):
            pass

        class hasEntry(ObjectProperty):
            pass

        class nestedValue(ObjectProperty):
            pass

        class partOfShip(ObjectProperty):
            domain = [ontology.Tank]
            range = [ontology.Ship]

        class entryKey(DataProperty):
            pass

        class entryIndex(DataProperty):
            pass

        class jsonType(DataProperty):
            pass

        class literalValue(DataProperty):
            pass

        class jsonPointer(DataProperty):
            pass

    return namespace


def json_pointer(path):
    """Convert JSON keys and array indexes to an escaped JSON Pointer."""
    return "".join("/" + str(part).replace("~", "~0").replace("/", "~1") for part in path)


def json_value_type(value, path):
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"JSON number is outside the supported range at {json_pointer(path)}")
        return "number"
    raise TypeError(f"Unsupported JSON value at {json_pointer(path)}: {type(value).__name__}")


class MetadataEncoder:
    """Represent JSON objects, arrays, and their entries as OWL individuals."""

    def __init__(self, ontology, namespace, ship):
        self.ontology = ontology
        self.namespace = namespace
        self.ship = ship
        self.object_count = 0
        self.entry_count = 0
        self.tanks_by_number = {}

    def record_type_for(self, path):
        if len(path) == 2 and path[0] == "tanks" and isinstance(path[1], int):
            return self.namespace.TankRecord
        if len(path) == 2 and path[0] == "equipment_inventory" and isinstance(path[1], int):
            return self.namespace.EquipmentRecord
        if len(path) == 3 and path[:2] == ("general_arrangement", "decks"):
            return self.namespace.DeckRecord
        if len(path) == 5 and path[:2] == ("general_arrangement", "decks") and path[3] == "spaces":
            return self.namespace.SpaceRecord
        return self.namespace.MetadataObject

    def describe_tank(self, record, value, path):
        number = value.get("no")
        if number is not None:
            if not isinstance(number, str) or not number.strip():
                raise ValueError(f"Tank number at {json_pointer(path)} must be a non-empty string or null")
            if number not in self.tanks_by_number:
                tank = self.ontology.Tank(
                    f"tank_{len(self.tanks_by_number) + 1:03d}",
                    namespace=self.namespace,
                )
                tank.label = [f"Tank {number}"]
                tank.partOfShip = [self.ship]
                self.tanks_by_number[number] = tank
            record.aboutPhysical = [self.tanks_by_number[number]]
        record.label = [f"Tank record {number}" if number is not None else "Unnumbered tank record"]

    def create_object(self, value, path):
        record_type = self.record_type_for(path)
        record = record_type(f"object_{self.object_count:05d}")
        if record_type is self.namespace.TankRecord:
            self.describe_tank(record, value, path)
        else:
            label_fields = {
                self.namespace.EquipmentRecord: "item",
                self.namespace.DeckRecord: "deck_name",
                self.namespace.SpaceRecord: "name",
            }
            label_field = label_fields.get(record_type)
            if label_field and isinstance(value.get(label_field), str):
                record.label = [value[label_field]]
        return record

    def add_entry(self, node, key, value, index, path, is_object):
        self.entry_count += 1
        entry = self.namespace.MetadataEntry(f"entry_{self.entry_count:05d}")
        entry.entryIndex = [index]
        child_path = path + (key,)
        entry.jsonPointer = [json_pointer(child_path)]
        if is_object:
            entry.entryKey = [key]

        value_type = json_value_type(value, child_path)
        entry.jsonType = [value_type]
        if value_type in ("object", "array"):
            entry.nestedValue = [self.encode(value, child_path)]
        elif value_type != "null":
            entry.literalValue = [value]
        node.hasEntry.append(entry)

    def encode(self, value, path=()):
        """Create a node for a JSON object or array and recursively add its entries."""
        self.object_count += 1
        is_object = isinstance(value, dict)
        if is_object:
            node = self.create_object(value, path)
            children = value.items()
        else:
            node = self.namespace.MetadataArray(f"array_{self.object_count:05d}")
            children = enumerate(value)
        node.jsonPointer = [json_pointer(path)]

        for index, (key, child) in enumerate(children):
            self.add_entry(node, key, child, index, path, is_object)
        return node


def parse_metadata(input_path: Path, core_path: Path, output_path: Path, *, force=False):
    """Write a copy of the core ontology containing the supplied metadata."""
    input_path = Path(input_path)
    core_path = Path(core_path)
    output_path = Path(output_path)
    validate_output_path(input_path, core_path, output_path, force)
    metadata = load_metadata(input_path)

    world = World()
    with core_path.open("rb") as file:
        ontology = world.get_ontology(CORE_IRI).load(fileobj=file)
    if not ontology.Ship or not ontology.Tank or not ontology.Derivative or not ontology.aboutPhysical:
        raise ValueError("Core ontology must define Ship, Tank, Derivative and aboutPhysical")

    namespace = define_metadata_schema(ontology)
    with namespace:
        ship = ontology.Ship("ship", namespace=namespace)
        ship.label = [metadata["vessel_identity"]["name"]]
        encoder = MetadataEncoder(ontology, namespace, ship)
        document = encoder.encode(metadata)
        document.label = ["Gunnerus metadata"]
        document.aboutPhysical = [ship]

    ontology.save(file=str(output_path), format="rdfxml")
    world.close()
    return len(encoder.tanks_by_number)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "database" / "gunnerus_metadata.json")
    parser.add_argument("--core", type=Path, default=ROOT / "ship_core.owl")
    parser.add_argument("--output", type=Path, default=ROOT / "gunnerus.owl")
    parser.add_argument("--force", action="store_true", help="Replace an existing output file")
    args = parser.parse_args()
    tank_count = parse_metadata(args.input, args.core, args.output, force=args.force)
    print(f"Saved metadata, ship, and {tank_count} numbered tanks to {args.output}")


if __name__ == "__main__":
    main()
