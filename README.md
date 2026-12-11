# CONSTITUTION.EC

**Verificación formal de la Constitución ecuatoriana.**
Investigación experimental en derecho, lógica matemática e ingeniería de software.

[![Verificación](https://github.com/kaijin7/constitution-ec/actions/workflows/check.yml/badge.svg)](https://github.com/kaijin7/constitution-ec/actions/workflows/check.yml)

[Metodología](METHODOLOGY.md) · [Resultados](results/) · [Reproducir](REPRODUCE.md) · [Ruta de investigación](ROADMAP.md)

---

## La pregunta

**¿Qué inconsistencias, ambigüedades y problemas de trazabilidad normativa pueden identificarse mediante modelos matemáticos verificables?**

CONSTITUTION.EC explora la auditoría computacional de la Constitución del Ecuador mediante Lean 4, Python, evidencia documental y reconstrucción histórica de las reformas. No parte de la premisa de que existan errores: un resultado negativo o indeterminado también es científicamente válido.

La primera versión (V1) se limita al corpus constitucional y a los instrumentos externos indispensables para interpretarlo. No es una base oficial del derecho vigente ni un sustituto del análisis jurídico.

## Estado de la investigación

Corte de investigación: **10 de diciembre de 2026 · Iteración XXXI**.

| Indicador | Estado local |
| :--- | ---: |
| Teoremas auditados en Lean 4 | **289** |
| Pruebas automatizadas | **126** |
| Fuentes PDF verificadas por SHA-256 (locales) | **45** |
| Rutas originales de subdivisiones revisadas | **304** |
| Operaciones históricas documentadas | **67** |
| Familias de detección con mecanismos acotados | **17** |
| Casos sintéticos con resultado esperado | **54/54** |
| Errores constitucionales certificados | **0** |

El [índice de madurez de V1](research/progress-estimate-v1.json) estima un avance cercano al 45 % según una ponderación de ingeniería explícita; no mide cobertura jurídica. Los recuentos de pruebas locales incluyen controles que requieren fuentes no distribuidas en el repositorio.

## Cómo funciona

```mermaid
flowchart LR
    A["Fuentes primarias y ediciones"] --> B["Extracción y localizadores"]
    B --> C["Identidades y versiones"]
    C --> D["Modelos y detectores"]
    D --> E["Pruebas Lean 4"]
    D --> F["Controles Python"]
    E --> G["Resultados reproducibles"]
    F --> G
    G --> H["Revisión jurídica pendiente"]
```

Cada resultado distingue evidencia documental, extracción, interpretación, hipótesis matemáticas, demostración y revisión jurídica. Si una identidad, una fecha de vigencia o una condición de aplicación no está acreditada, el sistema conserva la incertidumbre.

## Tres líneas de investigación

| Caso | Qué se comprueba |
| :--- | :--- |
| [Historia de enmiendas 2014–2018](results/procedure-2015-evidence.json) | Correspondencia entre 17 propuestas y 15 enmiendas; umbral de aprobación frente al control de votación en bloque. |
| [Representación electoral](research/apportionment-census-2009.md) | Conservación de escaños bajo redondeo independiente, contraejemplos matemáticos y contraste documental de 221 asignaciones previstas. |
| [Identidad de subdivisiones](results/competence-history.json) | Rótulos, rutas y diferencias entre ediciones; una estructura idéntica no garantiza equivalencia normativa. |

Estos son estudios acotados. Una inconsistencia del modelo no equivale a un error jurídico demostrado.

## Motor de auditoría

Las [17 familias](research/detector-coverage.json) abarcan referencias inexistentes o temporalmente incompatibles, fechas y plazos, estructura, anomalías textuales, conflictos deónticos y competenciales, dependencias, jerarquía, mandatos, procedimientos, jurisprudencia, impacto de reformas y controles cuantitativos y preventivos.

El [benchmark sintético](results/mutation-benchmark.json) contiene 18 controles positivos, 24 negativos y 12 de incertidumbre. Los 54 resultados coinciden con las etiquetas esperadas; esto **no** es una estimación de precisión o recall sobre el derecho ecuatoriano.

## Reproduce el núcleo

Requisitos: Git, Python 3, elan y la versión de Lean indicada en [lean-toolchain](lean-toolchain). No requiere Mathlib.

**Linux / macOS**

```bash
git clone https://github.com/kaijin7/constitution-ec.git
cd constitution-ec
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.txt
lake build
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/verify.py
.venv/bin/python -m scripts.mutation_benchmark --check
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/kaijin7/constitution-ec.git
cd constitution-ec
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
lake build
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/verify.py
.\.venv\Scripts\python.exe -m scripts.mutation_benchmark --check
```

Consulta el historial de una disposición sin descargar los PDF:

```bash
python scripts/history_ledger.py --check --target EC.CRE.2008.ART.115 --at 2025-09-11
```

Usa el intérprete del entorno virtual. La reconstrucción desde los documentos requiere fuentes originales verificadas y cachés locales; consulta [REPRODUCE.md](REPRODUCE.md). Los controles que requieren esos archivos se omiten explícitamente en una copia sin ellos.

## Explora el repositorio

| Ruta | Contenido |
| :--- | :--- |
| [ConstitutionEC/](ConstitutionEC/) | Definiciones y demostraciones en Lean 4 |
| [scripts/](scripts/) | Extracción, auditoría y reproducción |
| [tests/](tests/) · [benchmarks/](benchmarks/) | Controles automatizados y casos adversariales |
| [data/manifests/](data/manifests/) | Identidad, procedencia y huellas de fuentes |
| [research/](research/) · [results/](results/) | Evidencia estructurada, experimentos y resultados |
| [BASE.md](BASE.md) · [CHECKPOINT.md](CHECKPOINT.md) | Mandato de investigación y diario de continuidad |

## Límites y revisión

La investigación está en desarrollo. No existe una revisión jurídica independiente concluida, ni cobertura exhaustiva de versiones y referencias, ni una certificación de errores constitucionales. Consulta [LIMITATIONS.md](LIMITATIONS.md) y [SOURCES.md](SOURCES.md).

No se incluyen los PDF originales, extracciones integrales ni archivos de trabajo privados. Los resultados publicados contienen metadatos, observaciones y fragmentos puntuales necesarios para reproducir controles. Las fuentes de terceros conservan sus derechos y condiciones; no se ha adoptado una licencia general del proyecto.

Las observaciones técnicas y jurídicas documentadas son bienvenidas mediante [Issues](https://github.com/kaijin7/constitution-ec/issues). Para reportar un caso, indica el instrumento, artículo, versión, localizador documental, hipótesis y resultado reproducible.

---

**CONSTITUTION.EC** · Investigación independiente · Ecuador
*Evidencia antes que interpretación. Demostración antes que conclusión.*
