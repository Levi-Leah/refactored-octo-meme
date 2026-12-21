"""Generate a searchable UDM field reference from Tenzir's schema records."""

import argparse
import re
from pathlib import Path

import yaml


SCALAR_TYPES = {
    "string", "bool", "bytes", "float", "double", "int32", "int64",
    "uint32", "uint64", "timestamp", "duration", "interval", "latLng",
    "variant",
}


def load_index(schema_dir, index_name, folder, extension):
    index = (schema_dir / index_name).read_text(encoding="utf-8")
    pattern = rf"^\s*- \[([^\]]+)\]\(({folder}/[^)]+\.{extension})\)"
    entries = re.findall(pattern, index, re.MULTILINE)
    if not entries:
        raise ValueError(f"No entries in {index_name}")

    indexed_files = {}
    for name, path in entries:
        if name in indexed_files:
            raise ValueError(f"Duplicate schema type: {name}")
        indexed_files[name] = schema_dir / path
    return indexed_files


def load_records(schema_dir):
    records = {}
    for name, path in load_index(schema_dir, "records.md", "records", "yaml").items():
        with path.open(encoding="utf-8") as file:
            record = yaml.safe_load(file)
        if not isinstance(record, dict) or not isinstance(record.get("fields"), dict):
            raise ValueError(f"Invalid record: {path}")
        records[name] = record
    return records


def load_enums(schema_dir):
    enums = {}
    for name, path in load_index(schema_dir, "enums.md", "enums", "md").items():
        content = path.read_text(encoding="utf-8")
        values = re.findall(r"^\s*- `([^`]+)`\s*\((-?\d+)\)", content, re.MULTILINE)
        if not values:
            raise ValueError(f"No enum values in {path}")
        enums[name] = {value: int(number) for value, number in values}
    return enums


def unwrap_type(field_type):
    repeated = False
    while field_type.startswith(("list<", "optional<")) and field_type.endswith(">"):
        repeated |= field_type.startswith("list<")
        field_type = field_type.split("<", 1)[1][:-1]
    return field_type, repeated


def flatten_record(record_name, records, enums, prefix="", ancestors=(),
                   repeated_paths=(), deprecated=False, descriptions=False):
    if record_name not in records:
        raise ValueError(f"Unknown record: {record_name}")

    fields = {}
    for name, field in records[record_name]["fields"].items():
        path = f"{prefix}.{name}" if prefix else name
        field_type = field["type"]
        base_type, repeated = unwrap_type(field_type)
        current_repeated = repeated_paths + ((path,) if repeated else ())
        is_deprecated = deprecated or field.get("deprecated", False)

        info = {"type": field_type}
        if current_repeated:
            info["repeated"] = True
        if is_deprecated:
            info["deprecated"] = True
        if descriptions and field.get("description"):
            info["description"] = field["description"]
        if field.get("union"):
            info["union"] = field["union"]

        if base_type in records:
            if base_type in ancestors + (record_name,):
                info["recursive"] = True
                fields[path] = info
                continue
            fields[path] = info
            fields.update(flatten_record(
                base_type, records, enums, prefix=path,
                ancestors=ancestors + (record_name,),
                repeated_paths=current_repeated, deprecated=is_deprecated,
                descriptions=descriptions,
            ))
        elif base_type in enums:
            info["enum"] = base_type
            fields[path] = info
        elif base_type in SCALAR_TYPES or base_type.startswith("map<"):
            fields[path] = info
        else:
            raise ValueError(f"Unknown type {field_type!r} at {path}")

    return fields


def write_reference(fields, output_file):
    output_file.parent.mkdir(parents=True, exist_ok=True)
    # One line per field for easy grep and a compact YAML file.
    with output_file.open("w", encoding="utf-8") as file:
        file.write("# Generated from Tenzir's UDM records; see README.md.\n")
        for path, info in fields.items():
            line = yaml.safe_dump(
                {path: info}, default_flow_style=None, sort_keys=False,
                width=100000, allow_unicode=True,
            )
            file.write(line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema_dir", type=Path, help="Path to skills/tenzir-udm")
    parser.add_argument("--output", type=Path, default=Path("udm_schema.yaml"))
    parser.add_argument("--descriptions", action="store_true")
    args = parser.parse_args()

    records = load_records(args.schema_dir)
    enums = load_enums(args.schema_dir)
    fields = flatten_record("UDM", records, enums, descriptions=args.descriptions)
    write_reference(fields, args.output)
    enum_file = args.output.with_name("udm_enums.yaml")
    with enum_file.open("w", encoding="utf-8") as file:
        yaml.safe_dump(enums, file, sort_keys=False, allow_unicode=True)
    print(f"Exported {len(fields):,} paths to {args.output}")
    print(f"Exported {len(enums):,} enums to {enum_file}")


if __name__ == "__main__":
    main()
