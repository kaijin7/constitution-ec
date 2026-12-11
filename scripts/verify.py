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
    audit_output(names, out)


def audit_output(names: list[str], out: str) -> None:
    """Accept wrapped lists, but reject absent, repeated or unapproved reports."""
    for name in names:
        prefix = re.escape(f"'{name}' ")
        matches = list(re.finditer("^" + prefix + r"(?:does not depend on any axioms|"
                     r"depends on axioms: \[([^\]]+)\])[ \t]*$", out, re.M))
        if len(matches) != 1:
            raise SystemExit(f"Auditoría fallida para {name}")
        reported = matches[0][1]
        if reported is not None:
            dependencies = [part.strip() for part in reported.split(",")]
            if (not all(dependencies) or len(set(dependencies)) != len(dependencies)
                    or set(dependencies) - ALLOWED):
                raise SystemExit(f"Auditoría fallida para {name}")


if __name__ == "__main__":
    main()
