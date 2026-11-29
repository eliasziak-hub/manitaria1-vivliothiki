import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.import_acam_dwca import parse_archive, write_outputs

META = """<?xml version="1.0" encoding="UTF-8"?>
<archive xmlns="http://rs.tdwg.org/dwc/text/">
  <core encoding="UTF-8" fieldsTerminatedBy="\\t" ignoreHeaderLines="1"
        rowType="http://rs.tdwg.org/dwc/terms/Occurrence">
    <files><location>occurrence.txt</location></files>
    <id index="0"/>
    <field index="1" term="http://rs.tdwg.org/dwc/terms/occurrenceID"/>
    <field index="2" term="http://rs.tdwg.org/dwc/terms/basisOfRecord"/>
    <field index="3" term="http://rs.tdwg.org/dwc/terms/scientificName"/>
    <field index="4" term="http://rs.tdwg.org/dwc/terms/eventDate"/>
    <field index="5" term="http://rs.tdwg.org/dwc/terms/decimalLatitude"/>
    <field index="6" term="http://rs.tdwg.org/dwc/terms/decimalLongitude"/>
    <field index="7" term="http://rs.tdwg.org/dwc/terms/coordinateUncertaintyInMeters"/>
    <field index="8" term="http://rs.tdwg.org/dwc/terms/catalogNumber"/>
  </core>
  <extension encoding="UTF-8" fieldsTerminatedBy="\\t" ignoreHeaderLines="1"
        rowType="http://rs.gbif.org/terms/1.0/Multimedia">
    <files><location>media.txt</location></files>
    <coreid index="0"/>
    <field index="1" term="http://purl.org/dc/terms/type"/>
    <field index="2" term="http://purl.org/dc/terms/identifier"/>
  </extension>
</archive>"""


class ImportTests(unittest.TestCase):
    def make_archive(self, folder, occurrence_rows, media_rows=""):
        path = Path(folder) / "acam.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("meta.xml", META)
            archive.writestr("occurrence.txt", "ID\\toccurrenceID\\tbasisOfRecord\\tscientificName\\teventDate\\tdecimalLatitude\\tdecimalLongitude\\tcoordinateUncertaintyInMeters\\tcatalogNumber\\n" + occurrence_rows)
            archive.writestr("media.txt", "Core ID\\ttype\\tidentifier\\n" + media_rows)
        return path

    def test_reads_occurrence_and_links_extension_by_core_id(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(
                folder,
                "SPE1\\tACAM:1\\tPreservedSpecimen\\tBoletus edulis\\t2022-10-11\\t39.1\\t22.2\\t100\\tACAM-F-1\\n",
                "SPE1\\tImage\\thttps://example.org/a.jpg\\n"
            )
            result = parse_archive(str(path))
            rec = result["records"][0]
            self.assertEqual(result["recordCount"], 1)
            self.assertEqual(rec["sourceCoreID"], "SPE1")
            self.assertEqual(rec["decimalLatitude"], 39.1)
            self.assertEqual(rec["sourceFields"]["decimalLatitude"], "39.1")
            self.assertEqual(rec["catalogNumber"], "ACAM-F-1")
            self.assertEqual(len(rec["extensions"]["media"]), 1)
            self.assertEqual(result["extensionCounts"]["media"], 1)
            self.assertEqual(result["extensionOrphanCount"], 0)

    def test_blank_coordinates_remain_null_and_orphans_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(
                folder,
                "SPE2\\tACAM:2\\tPreservedSpecimen\\tRussula sp.\\t2020\\t\\t\\t\\tACAM-F-2\\n",
                "SPE-NOT-FOUND\\tImage\\thttps://example.org/orphan.jpg\\n"
            )
            result = parse_archive(str(path))
            rec = result["records"][0]
            self.assertIsNone(rec["decimalLatitude"])
            self.assertIsNone(rec["decimalLongitude"])
            self.assertEqual(result["extensionOrphanCount"], 1)
            self.assertEqual(result["recordsWithCoordinateUncertainty"], 0)

    def test_writes_occurrence_geojson_and_extension_exports(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_archive(
                folder,
                "SPE3\\tACAM:3\\tPreservedSpecimen\\tRussula sp.\\t2020\\t38.0\\t23.0\\t\\tACAM-F-3\\n",
                "SPE3\\tImage\\thttps://example.org/image.jpg\\n"
            )
            result = parse_archive(str(path))
            out = Path(folder) / "out"
            write_outputs(result, str(out))
            for filename in ("acam-occurrences.json", "acam-occurrences.csv",
                             "acam-occurrences.geojson", "acam-media.csv",
                             "acam-measurements.csv", "acam-dna_data.csv",
                             "acam-import-report.json"):
                self.assertTrue((out / filename).exists())
            exported = json.loads((out / "acam-occurrences.json").read_text(encoding="utf-8"))
            self.assertEqual(exported["recordCount"], 1)
            geo = json.loads((out / "acam-occurrences.geojson").read_text(encoding="utf-8"))
            self.assertEqual(len(geo["features"]), 1)


if __name__ == "__main__":
    unittest.main()
