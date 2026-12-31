"""Report binary-only releases separately from mergeable source updates."""
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen

state = json.loads(Path(".github/cn-state.json").read_bytes())
ref = state["upstream"]
project = subprocess.check_output(["git", "show", ref + ":AutoRetainer/AutoRetainer.csproj"], text=True)
source = re.search(r"<Version>([0-9.]+)</Version>", project)[1]
try:
    request = Request("https://love.puni.sh/ment.json", headers={"User-Agent": "Dalamud"})
    with urlopen(request, timeout=12) as response:
        manifest = json.loads(response.read(4_000_000))
    binary, = [v["AssemblyVersion"] for v in manifest if v.get("InternalName") == "AutoRetainer"]
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", binary):
        raise ValueError("Invalid distribution version")
    note = "The binary release differs from the public project. Only open source changes are eligible." if source != binary else "Versions match."
except Exception as exc:
    binary = "unavailable"
    note = f"Optional distribution check unavailable ({type(exc).__name__}). The source check remains authoritative."
report = f"Public project **{source}** · Puni.sh **{binary}** · CN **{state['version']}**\n\n{note}"
print(report)
with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as f:
    print(report, file=f)
