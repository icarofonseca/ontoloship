import json
import tempfile
import unittest
from pathlib import Path

from owlready2 import World

from parse_gunnerus_metadata import CORE_IRI, DATA_IRI, ROOT, parse_metadata


def decode(node):
    entries = sorted(node.hasEntry, key=lambda entry: entry.entryIndex[0])
    values = []
    for entry in entries:
        kind = entry.jsonType[0]
        if kind in ("object", "array"):
            value = decode(entry.nestedValue[0])
        elif kind == "null":
            value = None
        else:
            value = entry.literalValue[0]
        values.append(value)
    if node.namespace.world[DATA_IRI + "MetadataArray"] in node.is_a:
        return values
    return {entry.entryKey[0]: value for entry, value in zip(entries, values)}


class ParseMetadataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.core = ROOT / "ship_core.owl"

    def convert_and_load(self, input_path):
        output = self.directory / "result.owl"
        parse_metadata(input_path, self.core, output)
        world = World()
        self.addCleanup(world.close)
        with output.open("rb") as file:
            world.get_ontology(CORE_IRI).load(fileobj=file)
        return world

    def test_sample_round_trips_and_links_numbered_tanks(self):
        input_path = ROOT / "database" / "gunnerus_metadata.json"
        expected = json.loads(input_path.read_text(encoding="utf-8"))
        world = self.convert_and_load(input_path)
        document = world[DATA_IRI + "object_00001"]
        self.assertEqual(decode(document), expected)

        ship = world[DATA_IRI + "ship"]
        self.assertEqual(ship.label, [expected["vessel_identity"]["name"]])
        self.assertIn(world[CORE_IRI + "#Ship"], ship.is_a)
        self.assertEqual(document.aboutPhysical, [ship])

        records = list(world[DATA_IRI + "TankRecord"].instances())
        self.assertEqual(len(records), len(expected["tanks"]))
        numbered = [tank for tank in expected["tanks"] if tank["no"] is not None]
        self.assertEqual(sum(bool(record.aboutPhysical) for record in records), len(numbered))
        self.assertEqual(len(list(world[DATA_IRI + "EquipmentRecord"].instances())), len(expected["equipment_inventory"]))

    def test_null_duplicates_and_scalar_types_round_trip(self):
        metadata = {
            "vessel_identity": {"name": "Example"},
            "tanks": [{"no": None}, {"no": None}],
            "values": [None, True, 1, 1.5, "", [], {}, "å", "å"],
        }
        input_path = self.directory / "input.json"
        input_path.write_text(json.dumps(metadata, ensure_ascii=False), encoding="utf-8")
        world = self.convert_and_load(input_path)
        decoded = decode(world[DATA_IRI + "object_00001"])
        self.assertEqual(decoded, metadata)
        self.assertEqual([type(value) for value in decoded["values"]], [type(value) for value in metadata["values"]])
        self.assertEqual(len(list(world[CORE_IRI + "#Tank"].instances())), 0)

    def test_rejects_duplicate_keys_and_unrepresentable_numbers(self):
        input_path = self.directory / "invalid.json"
        output = self.directory / "result.owl"
        for text in (
            '{"vessel_identity": {"name": "First", "name": "Second"}}',
            '{"vessel_identity": {"name": "Example"}, "value": 1e400}',
        ):
            with self.subTest(text=text):
                input_path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    parse_metadata(input_path, self.core, output)
                self.assertFalse(output.exists())

    def test_rejects_overwriting_inputs_or_existing_output(self):
        with self.assertRaises(ValueError):
            parse_metadata(self.core, self.core, self.core, force=True)
        existing = self.directory / "existing.owl"
        existing.write_text("unchanged", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            parse_metadata(ROOT / "database" / "gunnerus_metadata.json", self.core, existing)
        self.assertEqual(existing.read_text(encoding="utf-8"), "unchanged")


if __name__ == "__main__":
    unittest.main()
