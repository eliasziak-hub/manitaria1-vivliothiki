#!/usr/bin/env python3
"""Parse a Darwin Core Archive Occurrence core and linked extensions, preserving source values."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

DATASET_KEY = "6b625ef7-24d6-471b-9f97-b88e43b4b367"
DATASET_DOI = "10.15468/fqkbkf"
DATASET_NAME = "Agricultural University of Athens Mycological Collections"
DWC_NS = {"dwc": "http://rs.tdwg.org/dwc/text/"}
NUMERIC_TERMS = {
    "decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters",
    "minimumElevationInMeters", "maximumElevationInMeters"
}


def local_name(uri: str) -> str:
    return uri.rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def safe_archive_path(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe archive path in meta.xml: {value!r}")
    return str(path)


def parse_delimiter(value: str) -> str:
    return value.replace("\\t", "\t").replace("\\n", "\n").replace("\\r", "\r")


def parse_table_config(node: ET.Element, is_core: bool) -> dict[str, Any]:
    files = [x.text.strip() for x in node.findall("dwc:files/dwc:location", DWC_NS)
             if x.text and x.text.strip()]
    if not files:
        raise ValueError("A core/extension table has no file location")
    mapping = []
    for field in node.findall("dwc:field", DWC_NS):
        if "index" in field.attrib and "term" in field.attrib:
            mapping.append({
                "index": int(field.attrib["index"]),
                "term": field.attrib["term"],
                "name": local_name(field.attrib["term"])
            })
    if not mapping:
        raise ValueError("A core/extension table defines no field mappings")
    id_node = node.find("dwc:id", DWC_NS) if is_core else node.find("dwc:coreid", DWC_NS)
    if id_node is None:
        raise ValueError("Missing dwc:id/dwc:coreid mapping")
    return {
        "rowType": node.attrib.get("rowType", ""),
        "locations": [safe_archive_path(x) for x in files],
        "idIndex": int(id_node.attrib["index"]),
        "fields": mapping,
        "delimiter": parse_delimiter(node.attrib.get("fieldsTerminatedBy", "\\t")),
        "quotechar": node.attrib.get("fieldsEnclosedBy", '"') or '"',
        "encoding": node.attrib.get("encoding", "UTF-8"),
        "ignoreHeaderLines": int(node.attrib.get("ignoreHeaderLines", "0"))
    }


def parse_meta(meta_bytes: bytes) -> dict[str, Any]:
    root = ET.fromstring(meta_bytes)
    core_node = root.find("dwc:core", DWC_NS)
    if core_node is None:
        raise ValueError("meta.xml has no Darwin Core core element")
    core = parse_table_config(core_node, True)
    if not core["rowType"].endswith(("/Occurrence", "#Occurrence")):
        raise ValueError(f"Expected Occurrence core, got {core['rowType']!r}")
    extensions = []
    for node in root.findall("dwc:extension", DWC_NS):
        config = parse_table_config(node, False)
        row_type = config["rowType"]
        if row_type.endswith("/Multimedia"):
            config["name"] = "media"
        elif row_type.endswith("/MeasurementOrFact"):
            config["name"] = "measurements"
        elif row_type.endswith("/DNADerivedData"):
            config["name"] = "dna_data"
        else:
            config["name"] = "extension_" + str(len(extensions) + 1)
        extensions.append(config)
    return {"core": core, "extensions": extensions}


def read_rows(archive: zipfile.ZipFile, config: dict[str, Any]):
    for filename in config["locations"]:
        try:
            raw = archive.read(filename)
        except KeyError as exc:
            raise ValueError(f"Archive member missing: {filename}") from exc
        decoded = raw.decode(config["encoding"], errors="strict")
        reader = csv.reader(io.StringIO(decoded, newline=""), delimiter=config["delimiter"],
                            quotechar=config["quotechar"], strict=True)
        for _ in range(config["ignoreHeaderLines"]):
            next(reader, None)
        for row_number, row in enumerate(reader, start=config["ignoreHeaderLines"] + 1):
            if not row or all(cell == "" for cell in row):
                continue
            fields = {
                item["name"]: row[item["index"]] if item["index"] < len(row) else ""
                for item in config["fields"]
            }
            core_id = row[config["idIndex"]] if config["idIndex"] < len(row) else ""
            yield filename, row_number, core_id, fields


def as_number(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def validate(record: dict[str, Any]) -> list[str]:
    issues = []
    for field in ("occurrenceID", "basisOfRecord", "scientificName"):
        if not record.get(field):
            issues.append("missing_" + field)
    lat, lon, uncertainty = record["decimalLatitude"], record["decimalLongitude"], record["coordinateUncertaintyInMeters"]
    if (lat is None) != (lon is None):
        issues.append("incomplete_coordinate_pair")
    if lat is not None and not -90 <= lat <= 90:
        issues.append("decimalLatitude_out_of_range")
    if lon is not None and not -180 <= lon <= 180:
        issues.append("decimalLongitude_out_of_range")
    if uncertainty is not None and uncertainty < 0:
        issues.append("negative_coordinate_uncertainty")
    if uncertainty is not None and (lat is None or lon is None):
        issues.append("uncertainty_without_complete_coordinates")
    return issues


def parse_archive(archive_path: str) -> dict[str, Any]:
    digest = hashlib.sha256()
    with open(archive_path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    with zipfile.ZipFile(archive_path) as archive:
        if "meta.xml" not in archive.namelist():
            raise ValueError("Archive is missing meta.xml")
        config = parse_meta(archive.read("meta.xml"))
        core_records = []
        by_core_id = {}
        for filename, row_number, core_id, fields in read_rows(archive, config["core"]):
            fields["ID"] = core_id
            record = {
                "sourceCoreID": core_id,
                "sourceRecord": {"archiveFile": filename, "rowNumber": row_number},
                "sourceFields": fields,
                "extensions": {"media": [], "measurements": [], "dna_data": []}
            }
            for key, value in fields.items():
                record[key] = value or None
            for key in NUMERIC_TERMS:
                record[key] = as_number(record.get(key))
            record["validationIssues"] = validate(record)
            record["coordinateStatus"] = (
                "present_in_source" if record.get("decimalLatitude") is not None and
                record.get("decimalLongitude") is not None else "not_supplied_or_incomplete"
            )
            record["coordinateUncertaintyStatus"] = (
                "source_value_present" if record.get("coordinateUncertaintyInMeters") is not None
                else "not_supplied"
            )
            if core_id in by_core_id:
                record["validationIssues"].append("duplicate_source_core_id")
            by_core_id[core_id] = record
            core_records.append(record)

        extension_counts = {}
        orphan_rows = []
        extension_exports = defaultdict(list)
        for ext in config["extensions"]:
            count = 0
            for filename, row_number, core_id, fields in read_rows(archive, ext):
                count += 1
                item = dict(fields)
                item["sourceCoreID"] = core_id
                item["sourceRecord"] = {"archiveFile": filename, "rowNumber": row_number}
                extension_exports[ext["name"]].append(item)
                if core_id in by_core_id:
                    by_core_id[core_id]["extensions"].setdefault(ext["name"], []).append(item)
                else:
                    orphan_rows.append({
                        "extension": ext["name"], "sourceCoreID": core_id,
                        "archiveFile": filename, "rowNumber": row_number
                    })
            extension_counts[ext["name"]] = count

        file_list = [{"name": x.filename, "sizeBytes": x.file_size} for x in archive.infolist()]

    coordinate_records = sum(
        r.get("decimalLatitude") is not None and r.get("decimalLongitude") is not None
        for r in core_records
    )
    uncertainty_records = sum(r.get("coordinateUncertaintyInMeters") is not None for r in core_records)
    return {
        "datasetName": DATASET_NAME,
        "datasetKey": DATASET_KEY,
        "doi": DATASET_DOI,
        "sourceArchive": Path(archive_path).name,
        "archiveSha256": digest.hexdigest(),
        "retrievedAtUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "archiveFiles": file_list,
        "recordCount": len(core_records),
        "recordsWithCoordinates": coordinate_records,
        "recordsWithCoordinateUncertainty": uncertainty_records,
        "recordsWithoutCoordinateUncertainty": len(core_records) - uncertainty_records,
        "extensionCounts": dict(extension_counts),
        "extensionOrphanCount": len(orphan_rows),
        "extensionOrphans": orphan_rows,
        "extensionExports": dict(extension_exports),
        "records": core_records
    }


def write_outputs(result: dict[str, Any], out_dir: str) -> None:
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    records = result["records"]
    (target / "acam-occurrences.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    columns = [
        "sourceCoreID", "occurrenceID", "basisOfRecord", "scientificName", "family",
        "eventDate", "country", "countryCode", "stateProvince", "county", "municipality",
        "locality", "decimalLatitude", "decimalLongitude", "geodeticDatum",
        "coordinateUncertaintyInMeters", "institutionCode", "collectionCode",
        "catalogNumber", "recordedBy", "identifiedBy", "identificationQualifier",
        "coordinateStatus", "coordinateUncertaintyStatus"
    ]
    with (target / "acam-occurrences.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    for name in ("media", "measurements", "dna_data"):
        items = result["extensionExports"].get(name, [])
        keys = sorted({key for item in items for key in item})
        if "sourceCoreID" not in keys:
            keys.insert(0, "sourceCoreID")
        with (target / f"acam-{name}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(items)
    geo_features = []
    for record in records:
        lat, lon = record.get("decimalLatitude"), record.get("decimalLongitude")
        if lat is None or lon is None:
            continue
        props = {key: record.get(key) for key in (
            "sourceCoreID", "occurrenceID", "catalogNumber", "scientificName", "family",
            "eventDate", "country", "stateProvince", "county", "municipality", "locality",
            "coordinateUncertaintyInMeters", "identificationQualifier", "collectionCode"
        )}
        geo_features.append({
            "type": "Feature", "id": record.get("occurrenceID"),
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": props
        })
    geo = {
        "type": "FeatureCollection", "name": "ACAM Greek fungal occurrences",
        "metadata": {"datasetKey": result["datasetKey"], "doi": result["doi"],
                     "sourceArchiveSha256": result["archiveSha256"],
                     "coordinateNote": "Source coordinates copied unchanged; no georeferencing inferred."},
        "features": geo_features
    }
    (target / "acam-occurrences.geojson").write_text(
        json.dumps(geo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    report = {key: value for key, value in result.items() if key not in ("records", "extensionExports")}
    report["outputFiles"] = [
        "acam-occurrences.json", "acam-occurrences.csv", "acam-occurrences.geojson",
        "acam-media.csv", "acam-measurements.csv", "acam-dna_data.csv"
    ]
    (target / "acam-import-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Path to the ACAM Darwin Core Archive ZIP")
    parser.add_argument("--out-dir", default="build/acam")
    args = parser.parse_args(argv)
    try:
        result = parse_archive(args.archive)
        write_outputs(result, args.out_dir)
    except (OSError, zipfile.BadZipFile, ET.ParseError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "parsed",
        "occurrences": result["recordCount"],
        "recordsWithCoordinates": result["recordsWithCoordinates"],
        "recordsWithCoordinateUncertainty": result["recordsWithCoordinateUncertainty"],
        "extensionCounts": result["extensionCounts"],
        "extensionOrphanCount": result["extensionOrphanCount"],
        "sha256": result["archiveSha256"],
        "outDir": args.out_dir
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
