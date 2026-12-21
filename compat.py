"""Supply missing config declarations consumed by upstream AutoRetainer 4.6.2.30."""
from pathlib import Path
import sys

target = Path(sys.argv[1])
target.mkdir(parents=True, exist_ok=True)
for name, fields in {
    "EntrustPlan": ["bool Forced = false", "List<uint> ExcludeItems = []"],
    "InventoryManagementSettings": ["bool CabinetOnlyNonGear = false"],
}.items():
    file = Path("Configuration") / (name + ".cs")
    source = file.read_text(encoding="utf-8-sig")
    start = source.index("{", source.index("class " + name)) + 1
    for field in fields:
        if field.split()[1] in source:
            raise ValueError("Review updated upstream API before applying compatibility fields")
        source = source[:start] + "\n    public " + field + ";" + source[start:]
    (target / file.name).write_text(source, encoding="utf-8")
