from pathlib import Path
import re,subprocess,tempfile
# Compile the actual assignments against the pinned FCData model with synthetic records.
source = Path("AutoRetainer/Modules/OfflineDataManager.cs").read_text(encoding="utf-8-sig")
match = re.search(r"data\.FCID = fc->Id;.*?(?=var numArray =)",source,re.S)
assert match, "Review offline FC data update"
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    (root/"Test.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net10.0</TargetFramework><OutputType>Exe</OutputType><ImplicitUsings>enable</ImplicitUsings></PropertyGroup></Project>')
    model = Path("AutoRetainerAPI/AutoRetainerAPI/Configuration/FCData.cs").read_bytes()
    (root/"FCData.cs").write_bytes(model)
    code = """
using AutoRetainerAPI.Configuration;
var data = new Character();
var C = new Config();
void Write(Company fc) {
    UPDATE
}
var a = new Company(0x8877665544332211UL, "青空");
Write(a);
if (C.FCData[a.Id].ID != a.Id || data.FCID != a.Id) throw new Exception("new ID");
C.FCData[a.Id].ID = 0;
C.FCData[a.Id].Gil = 123;
Write(a with { NameString = "新名" });
Write(new Company(22, "第二部队"));
if (C.FCData[a.Id].ID != a.Id || C.FCData[a.Id].Name != "新名" || C.FCData[a.Id].Gil != 123 ||
    C.FCData[22].ID != 22 || data.FCID != 22 || C.FCData.Count != 2) throw new Exception("existing ID");
Console.WriteLine("FC ID regression passed: new, existing, rename, balance, multiple companies.");
record Company(ulong Id, string NameString);
class Character { public ulong FCID; }
class Config { public Dictionary<ulong,FCData> FCData = new(); }
"""
    (root/"Program.cs").write_text(code.replace("UPDATE",match[0].replace("fc->","fc.")),encoding="utf8")
    subprocess.run(["dotnet","run","--project",str(root/"Test.csproj"),"-c","Release"],check=True)
