"""Reproduce una muestra fija sin ejecutar scripts de adquisición ajenos."""
from pathlib import Path
import subprocess
import tempfile

REV = "14ce7ca3ed15100558aa08bd305fc2b5774129d6"
REPO = Path(".cache/dvns").resolve()
SAMPLE = {
    "Abrogati": ["S00001"],
    "Regioni": ["R00065"],
    "StatoVigente": ["E00001"],
    "Testo": ["E00773", "D001", "E00801", "RR019"],
}


def run(*args: str) -> str:
    return subprocess.check_output(args, cwd=REPO, encoding="utf-8")


def main() -> None:
    if run("git", "rev-parse", "HEAD").strip() != REV or run(
        "git", "status", "--porcelain", "--untracked-files=normal"
    ).strip():
        raise SystemExit("Se requiere la revisión limpia indicada en REPRODUCE.md")
    print(run("lake", "build", "DvnsLean.Storico", "DvnsLean.Testo"))
    code = ["import DvnsLean.Storico", "import DvnsLean.Testo",
            "namespace Dvns.Reperti", "open Dvns Dvns.Testo"]
    for module, ids in SAMPLE.items():
        lines = run("git", "show", f"{REV}:DvnsLean/Reperti/{module}.lean").splitlines()
        for key in ids:
            line, = [s for s in lines if s.startswith(f"theorem r_{key} ")]
            if not line.endswith(":= by decide +kernel"):
                raise ValueError(key)
            code.extend([line, f"#print axioms r_{key}"])
    code.append("end Dvns.Reperti")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "Sample.lean"
        path.write_text("\n".join(code), encoding="utf-8")
        print(run("lake", "env", "lean", str(path)))


if __name__ == "__main__":
    main()
