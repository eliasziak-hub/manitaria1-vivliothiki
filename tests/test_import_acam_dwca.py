import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.import_acam_dwca import parse_archive, write_outputs

META = """<?xml version="1.0" encoding="UTF-8"?>
<archive xmlns="http://rs.tdwg.org/dwc/text/">
  <core encoding="UTF-8" fieldsTerminatedBy="\\t" ignoreHeaderLines="0"
        rowType="http://rs.tdwg.org/dwc/terms/Occurrence">
    <files><location>occurrence.txt</location></files>
    <id index="0"/>
    <field index="0" term="http://rs.tdwg.org/dwc/terms/occurrenceID"/>
    <field index="1" term="http://rs.tdwg.org/dwc/terms/basisOfRecord"/>
    <field index="2" term="http://rs.tdwg.org/dwc/terms/scientificName"/>
    <field index="3" term="http://rs.tdwg.org/dwc/terms/eventDate"/>
    <field index="4" term="http://rs.tdwg.org/dwc/terms/countryCode"/>
    <field index="5" term="http://rs.tdwg.org/dwc/terms/decimalLatitude"/>
    <field index="6" term="http://rs.tdwg.org/dwc/terms/decimalLongitude"/>
    <field index="7" term="http://rs.tdwg.org/dwc/terms/coordinateUncertaintyInMeters"/>
    <field index="8" term="http://rs.tdwg.org/dwc/terms/catalogNumber"/>
  </core>
</archive>"""


class ImportTests(unittest.TestCase):
    def make_archive(self, folder, row):
        path = Path(folder) / "acam.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("meta.xml", META)
            archive.writestr("occurrence.txt", row)
        return path

    def test_reads_occurrence_core_and_preserves_verbatim_values(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(
                folder,
                "ACAM:1\\tPreservedSpecimen\\tBoletus edulis\\t2022-10-11\\tGR\\t39.1\\t22.2\\t100\\tACAM-F-1\\n"
            )
            result = parse_archive(str(path))
            rec = result["records"][0]
            self.assertEqual(result["recordCount"], 1)
            self.assertEqual(rec["decimalLatitude"], 39.1)
            self.assertEqual(rec["sourceFields"]["decimalLatitude"], "39.1")
            self.assertEqual(rec["catalogNumber"], "ACAM-F-1")
            self.assertEqual(rec["validationIssues"], [])

    def test_blank_coordinates_remain_null(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(
                folder,
                "ACAM:2\\tPreservedSpecimen\\tRussula sp.\\t2020\\tGR\\t\\t\\t\\tACAM-F-2\\n"
            )
            rec = parse_archive(str(path))["records"][0]
            self.assertIsNone(rec["decimalLatitude"])
            self.assertIsNone(rec["decimalLongitude"])
            self.assertEqual(rec["georeferenceStatus"], "G0_text_only_or_missing")

    def test_writes_json_csv_and_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(
                folder,
                "ACAM:3\\tPreservedSpecimen\\tRussula sp.\\t2020\\tGR\\t\\t\\t\\tACAM-F-3\\n"
            )
            result = parse_archive(str(path))
            out = Path(folder) / "out"
            write_outputs(result, str(out))
            for filename in ("acam-occurrences.json", "acam-occurrences.csv", "acam-import-report.json"):
                self.assertTrue((out / filename).exists())
            exported = json.loads((out / "acam-occurrences.json").read_text(encoding="utf-8"))
            self.assertEqual(exported["recordCount"], 1)


if __name__ == "__main__":
    unittest.main()
