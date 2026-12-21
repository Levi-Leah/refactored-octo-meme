# Local UDM reference

This is a searchable schema reference, not a SecOps ingestion parser or
a source-to-UDM mapping. Existing production code is independent.

## Look up fields

```bash
grep 'availability_zone:' udm_schema.yaml
yq -r '."about.resource.attribute.cloud.availability_zone"' udm_schema.yaml
yq -r '.ResourceType' udm_enums.yaml
```

Each key is a full UDM field path, using the snake_case form for
configuration-based normalizers and YARA-L. `type` is the declared
upstream type, and `repeated: true` means the field or an ancestor is
a list. `deprecated` is inherited from parent fields. `enum` refers to
a named enum in `udm_enums.yaml`. `recursive: true` marks an edge
where following the record again would repeat a type already traversed
on that branch; valid deeper recursive paths are not enumerated.
Dynamically keyed maps and variants are not expanded.
Timestamp and other scalar types are left as the upstream declares them.
The default reference is compact; descriptions can be included at generation
time. This is a schema snapshot, not a replacement for event-specific
SecOps validation or parser testing.

## Filter deprecated fields

The examples below use the Python-based `yq` (a `jq` wrapper).
To display only non-deprecated fields:

```bash
yq 'with_entries(select(.value.deprecated != true))' udm_schema.yaml
```

To save a YAML reference containing only non-deprecated fields:

```bash
yq -y 'with_entries(select(.value.deprecated != true))' \
  udm_schema.yaml > udm_active_schema.yaml
```

To search non-deprecated field paths:

```bash
yq -r 'to_entries[] | select(.value.deprecated != true) | .key' \
  udm_schema.yaml | grep availability_zone
```

Fields without a `deprecated` property are included. Keep the original
schema for reference and compatibility with existing parsers.

## Search fields and enum values together

Use this single command instead of grepping field names and looking up
enums separately. Change the regular expression passed to `--arg pattern`
to search for another field or restrict the search to a particular UDM noun.

```bash
yq -y -s --arg pattern '^about\..*environment
Run from this directory:

```bash
python3 -m pip install PyYAML
git clone https://github.com/tenzir/skills.git tenzir-skills
git -C tenzir-skills checkout 6a7987f323dde3fa9a2baae3fed6451ec67a3995
python3 flatten_schema.py tenzir-skills/skills/tenzir-udm
python3 -m unittest -v
```

Use `--descriptions` to additionally retain field descriptions:

```bash
python3 flatten_schema.py tenzir-skills/skills/tenzir-udm --descriptions
```

## Source and limitations

The reference was transformed from the third-party Tenzir UDM schema at
https://github.com/tenzir/skills/tree/6a7987f323dde3fa9a2baae3fed6451ec67a3995/skills/tenzir-udm .
Tenzir's repository is Apache-2.0 licensed; the upstream license is included
as LICENSE-TENZIR. The upstream snapshot is pinned for reproducibility,
not asserted to be Google's latest authoritative schema.

The original schema can be used directly for descriptions, ingestion names
and record guidance. This project does not use Tenzir's runtime.
 '
  .[1] as $enums
  | .[0]
  | with_entries(
      select((.key | test($pattern)) and .value.deprecated != true)
      | if .value.enum then
          .value.enum_values = $enums[.value.enum]
        else . end
    )
' udm_schema.yaml udm_enums.yaml
```

For example, one of the matches is:

```yaml
about.resource.attribute.cloud.environment:
  type: CloudEnvironment
  repeated: true
  enum: CloudEnvironment
  enum_values:
    UNSPECIFIED_CLOUD_ENVIRONMENT: 0
    GOOGLE_CLOUD_PLATFORM: 1
    AMAZON_WEB_SERVICES: 2
    MICROSOFT_AZURE: 3
```

Fields without an enum retain their declared type and other metadata.
The enum values show whether a conversion is needed and help rule out
semantically incompatible fields. They do not guarantee that a mapping
is appropriate: check the field's meaning and event-specific UDM
requirements too. The original YAML files are not modified.

## Regenerate

Run from this directory:

```bash
python3 -m pip install PyYAML
git clone https://github.com/tenzir/skills.git tenzir-skills
git -C tenzir-skills checkout 6a7987f323dde3fa9a2baae3fed6451ec67a3995
python3 flatten_schema.py tenzir-skills/skills/tenzir-udm
python3 -m unittest -v
```

Use `--descriptions` to additionally retain field descriptions:

```bash
python3 flatten_schema.py tenzir-skills/skills/tenzir-udm --descriptions
```

## Source and limitations

The reference was transformed from the third-party Tenzir UDM schema at
https://github.com/tenzir/skills/tree/6a7987f323dde3fa9a2baae3fed6451ec67a3995/skills/tenzir-udm .
Tenzir's repository is Apache-2.0 licensed; the upstream license is included
as LICENSE-TENZIR. The upstream snapshot is pinned for reproducibility,
not asserted to be Google's latest authoritative schema.

The original schema can be used directly for descriptions, ingestion names
and record guidance. This project does not use Tenzir's runtime.
