"""Compila y audita cada teorema declarado en el núcleo y sus instantáneas."""
import re
import subprocess
import tempfile
from pathlib import Path

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
BANNED = re.compile(r"\b(sorry|admit|sorryAx|axiom|native_decide|unsafe|extern)\b")


def main() -> None:
    names: list[str] = []
    root = Path("ConstitutionEC.lean")
    for path in [root, *sorted(Path("ConstitutionEC").rglob("*.lean"))]:
        text = path.read_text(encoding="utf-8")
        if BANNED.search(text):
            raise SystemExit(f"Declaración prohibida en {path}")
        namespace = re.findall(r"^namespace ([\w.]+)$", text, re.M)
        for name in re.findall(r"^theorem (\w+)", text, re.M):
            prefix, = namespace
            names.append(f"{prefix}.{name}")
    if not names or len(set(names)) != len(names):
        raise SystemExit("Inventario de teoremas vacío o ambiguo")
    subprocess.run(["lake", "build"], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        audit = Path(tmp) / "Audit.lean"
        audit.write_text("import ConstitutionEC\n" +
                         "".join(f"#print axioms {n}\n" for n in names), encoding="utf-8")
        out = subprocess.check_output(["lake", "env", "lean", str(audit)], encoding="utf-8")
    print(out, end="")
    for name in names:
        prefix = re.escape(f"'{name}' ")
        match = re.search("^" + prefix + r"(?:does not depend on any axioms|"
                          r"depends on axioms: \[([^\]]+)\])$", out, re.M)
        if not match or (match[1] and set(match[1].split(", ")) - ALLOWED):
            raise SystemExit(f"Auditoría fallida para {name}")


if __name__ == "__main__":
    main()
