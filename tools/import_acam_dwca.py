#!/usr/bin/env python3
"""Offline importer for the ACAM Darwin Core Archive (Occurrence core)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

DATASET_KEY = "6b625ef7-24d6-471b-9f97-b88e43b4b367"
DATASET_DOI = "10.15468/fqkbkf"
DATASET_NAME = "Agricultural University of Athens Mycological Collections (ACAM)"
DWC_NS = {"dwc": "http://rs.tdwg.org/dwc/text/"}
NUMERIC_TERMS = {"decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters",
                 "minimumElevationInMeters", "maximumElevationInMeters"}


def local_name(uri: str) -> str:
    return uri.rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def safe_archive_path(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe archive path in meta.xml: {value!r}")
    return str(path)


def parse_meta(meta_bytes: bytes) -> dict[str, Any]:
    root = ET.fromstring(meta_bytes)
    core = root.find("dwc:core", DWC_NS)
    if core is None:
        raise ValueError("meta.xml has no Darwin Core core element")
    row_type = core.attrib.get("rowType", "")
    if not (row_type.endswith("/Occurrence") or row_type.endswith("#Occurrence")):
        raise ValueError(f"Expected Occurrence core, got {row_type!r}")
    locations = [n.text.strip() for n in core.findall("dwc:files/dwc:location", DWC_NS)
                 if n.text and n.text.strip()]
    if not locations:
        raise ValueError("Occurrence core has no file location")
    fields = []
    for node in core.findall("dwc:field", DWC_NS):
        if "index" in node.attrib and "term" in node.attrib:
            fields.append({"index": int(node.attrib["index"]),
                           "term": node.attrib["term"],
                           "name": local_name(node.attrib["term"])})
    if not fields:
        raise ValueError("Occurrence core defines no field mappings")
    id_node = core.find("dwc:id", DWC_NS)
    return {
        "rowType": row_type,
        "locations": [safe_archive_path(x) for x in locations],
        "fields": fields,
        "delimiter": core.attrib.get("fieldsTerminatedBy", "\\t").replace("\\t", "\t")
                     .replace("\\n", "\n").replace("\\r", "\r"),
        "quotechar": core.attrib.get("fieldsEnclosedBy", '"') or '"',
        "encoding": core.attrib.get("encoding", "UTF-8"),
        "ignoreHeaderLines": int(core.attrib.get("ignoreHeaderLines", "0")),
        "idIndex": int(id_node.attrib["index"]) if id_node is not None else None,
    }


def to_number(value: Any) -> float | None:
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
            issues.append(f"missing_{field}")
    lat, lon = record["decimalLatitude"], record["decimalLongitude"]
    uncertainty = record["coordinateUncertaintyInMeters"]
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
        try:
            config = parse_meta(archive.read("meta.xml"))
        except KeyError as exc:
            raise ValueError("Archive is missing meta.xml") from exc

        records = []
        for filename in config["locations"]:
            try:
                raw = archive.read(filename)
            except KeyError as exc:
                raise ValueError(f"Occurrence core file missing: {filename}") from exc
            decoded = raw.decode(config["encoding"], errors="strict")
            reader = csv.reader(io.StringIO(decoded, newline=""),
                                delimiter=config["delimiter"],
                                quotechar=config["quotechar"], strict=True)
            for _ in range(config["ignoreHeaderLines"]):
                next(reader, None)
            for row_number, row in enumerate(reader, start=config["ignoreHeaderLines"] + 1):
                if not row or all(cell == "" for cell in row):
                    continue
                source_fields = {
                    field["name"]: row[field["index"]] if field["index"] < len(row) else ""
                    for field in config["fields"]
                }
                record = {key: (source_fields.get(key) or None) for key in (
                    "occurrenceID", "basisOfRecord", "occurrenceStatus", "scientificName",
                    "scientificNameID", "taxonID", "kingdom", "phylum", "class", "order",
                    "family", "genus", "specificEpithet", "taxonRank", "identifiedBy",
                    "dateIdentified", "recordedBy", "recordNumber", "eventDate", "year",
                    "month", "day", "country", "countryCode", "stateProvince", "county",
                    "municipality", "locality", "verbatimLocality", "decimalLatitude",
                    "decimalLongitude", "geodeticDatum", "coordinateUncertaintyInMeters",
                    "minimumElevationInMeters", "maximumElevationInMeters", "habitat",
                    "substrate", "associatedTaxa", "institutionCode", "collectionCode",
                    "catalogNumber", "otherCatalogNumbers", "preparations", "disposition",
                    "occurrenceRemarks", "eventRemarks", "dynamicProperties", "references",
                    "datasetID", "datasetName", "license", "rightsHolder", "associatedMedia"
                )}
                for term in NUMERIC_TERMS:
                    record[term] = to_number(record.get(term))
                record["sourceFields"] = source_fields
                record["sourceRecord"] = {"archiveFile": filename, "rowNumber": row_number}
                record["sourceDataset"] = {
                    "datasetKey": DATASET_KEY, "doi": DATASET_DOI, "datasetName": DATASET_NAME
                }
                coords = record["decimalLatitude"] is not None and record["decimalLongitude"] is not None
                record["coordinateStatus"] = "present_in_source" if coords else "not_supplied_or_incomplete"
                record["georeferenceStatus"] = "needs_validation" if coords else "G0_text_only_or_missing"
                record["validationIssues"] = validate(record)
                records.append(record)

    issue_counts: dict[str, int] = {}
    for record in records:
        for issue in record["validationIssues"]:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
    return {
        "datasetName": DATASET_NAME, "datasetKey": DATASET_KEY, "doi": DATASET_DOI,
        "sourceArchive": str(archive_path), "archiveSha256": digest.hexdigest(),
        "retrievedAtUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "archiveCore": {
            "rowType": config["rowType"], "files": config["locations"],
            "delimiter": "\\t" if config["delimiter"] == "\t" else config["delimiter"],
            "fields": config["fields"]
        },
        "recordCount": len(records),
        "recordsWithCoordinates": sum(
            r["decimalLatitude"] is not None and r["decimalLongitude"] is not None for r in records
        ),
        "validationIssueCounts": issue_counts, "records": records
    }


def write_outputs(result: dict[str, Any], out_dir: str) -> None:
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    (target / "acam-occurrences.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    columns = [
        "occurrenceID", "basisOfRecord", "scientificName", "eventDate", "countryCode",
        "stateProvince", "county", "locality", "decimalLatitude", "decimalLongitude",
        "coordinateUncertaintyInMeters", "geodeticDatum", "minimumElevationInMeters",
        "maximumElevationInMeters", "institutionCode", "collectionCode", "catalogNumber",
        "recordedBy", "identifiedBy", "coordinateStatus", "georeferenceStatus",
        "sourceArchive", "sourceRowNumber", "validationIssues"
    ]
    with (target / "acam-occurrences.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for rec in result["records"]:
            row = {key: rec.get(key) for key in columns}
            row["sourceArchive"] = rec["sourceRecord"]["archiveFile"]
            row["sourceRowNumber"] = rec["sourceRecord"]["rowNumber"]
            row["validationIssues"] = ";".join(rec["validationIssues"])
            writer.writerow(row)
    report = {key: value for key, value in result.items() if key != "records"}
    report["outputFiles"] = [
        "acam-occurrences.json", "acam-occurrences.csv", "acam-import-report.json"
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
        "status": "parsed", "records": result["recordCount"],
        "recordsWithCoordinates": result["recordsWithCoordinates"],
        "validationIssueCounts": result["validationIssueCounts"],
        "sha256": result["archiveSha256"], "outDir": args.out_dir
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
