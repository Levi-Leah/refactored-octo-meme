import unittest
from pathlib import Path

import yaml

from flatten_schema import flatten_record, load_enums, load_records


class FlattenSchemaTest(unittest.TestCase):
    def test_repeated_deprecated_and_recursive_fields(self):
        records = {
            "UDM": {"fields": {"about": {"type": "list<Noun>"}}},
            "Noun": {"fields": {
                "resource": {"type": "Resource", "deprecated": True},
                "parent": {"type": "Noun"},
            }},
            "Resource": {"fields": {
                "name": {"type": "string"},
                "resource_type": {"type": "ResourceType"},
            }},
        }
        fields = flatten_record("UDM", records, {"ResourceType": {"CONTAINER": 22}})
        self.assertEqual(fields["about.resource.name"], {
            "type": "string", "repeated": True, "deprecated": True,
        })
        self.assertEqual(fields["about.resource.resource_type"]["enum"], "ResourceType")
        self.assertTrue(fields["about.parent"]["recursive"])
        self.assertNotIn("about.parent.parent", fields)

    def test_unknown_type_raises(self):
        records = {"UDM": {"fields": {"typo": {"type": "Typo"}}}}
        with self.assertRaisesRegex(ValueError, "Unknown type"):
            flatten_record("UDM", records, {})

    def test_generated_reference(self):
        directory = Path(__file__).resolve().parent
        fields = yaml.safe_load((directory / "udm_schema.yaml").read_text())
        enums = yaml.safe_load((directory / "udm_enums.yaml").read_text())
        self.assertEqual(fields["metadata.event_timestamp"]["type"], "timestamp")
        zone = fields["about.resource.attribute.cloud.availability_zone"]
        self.assertEqual(zone["type"], "string")
        self.assertTrue(zone["repeated"])
        self.assertEqual(fields["target.resource.resource_type"]["enum"], "ResourceType")
        self.assertIn("CONTAINER", enums["ResourceType"])
        self.assertIn("POD", enums["ResourceType"])
        self.assertNotIn("metadata.availability_zone", fields)


if __name__ == "__main__":
    unittest.main()
