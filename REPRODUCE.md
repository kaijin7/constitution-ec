# Reproducción

Desde la raíz del repositorio. Entorno probado en Windows con PowerShell, Git, Python 3.14.7, pypdf 7.1.1, elan y Lean 4.36.0. No se requiere Mathlib. La primera instalación necesita conexión. Los comandos de verificación posteriores pueden ejecutarse sin red con el entorno ya preparado.

```powershell
$env:Path = "$HOME\.elan\bin;$env:Path"
elan toolchain install leanprover/lean4:v4.36.0
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/verify.py
```

En Linux, usar python3 y .venv/bin/python. En el equipo original también funciona python directamente si conserva la dependencia fijada. verify.py ejecuta lake build y después lake env lean con #print axioms. La auditoría descubre dinámicamente los teoremas; el último estado verificado antes del relevo contiene 177. El flujo de CI coteja metadatos y pruebas conservadas sin depender de servidores jurídicos.

## Rehacer el inventario

```powershell
.\.venv\Scripts\python.exe scripts/corpus.py --download
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/verify.py
git diff --exit-code -- ConstitutionEC/Snapshots.lean results
```

Omitir --download si ya existen los cuatro PDF bajo data/raw. El programa comprueba SHA-256 antes de aceptar archivos y rechaza sustituciones. Una nueva edición requiere su propia evaluación y su propio identificador. Los datos normalizados incluyen páginas con notas y rótulos localizables por línea, contada desde uno en la salida de pypdf. Las páginas se cuentan desde la portada del PDF. El facsímil solo se usa para contraste visual.

Para repetir el contraste, abrir RO 449 en las páginas PDF 32, 65, 78 y 79 y comparar con CNC 31, 64, 77 y 78. Verificar en particular los rótulos 380 y 11. Comparar también el cierre del art. 444 en Presidencia p. 153 y Defensoría p. 146.

## Muestra italiana opcional

Usar una copia limpia de la revisión revisada. La reproducción toma siete enunciados y demostraciones literalmente de Git. Compila los módulos de base y una unidad temporal. No ejecuta el pipeline de descarga italiano.

```powershell
git clone --no-checkout https://github.com/dg996/dvns-law.git .cache/dvns
git -C .cache/dvns checkout --detach 14ce7ca3ed15100558aa08bd305fc2b5774129d6
python -X utf8 scripts/dvns.py
```

Si ya está presente la copia fijada, ejecutar solo la última línea. El objetivo completo DvnsLeanReperti es opcional y consumió demasiada memoria en el equipo de referencia. Ver [bitácora](research/dvns.md).

## Reproducción de extracciones y auditoría de casos

Con los PDF originales en data/raw, desde raíz:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/reference_scan.py --check
.\.venv\Scripts\python.exe -X utf8 scripts/scan_extended.py --check
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -X utf8 scripts/verify.py
```

El registro results/case-register.json mantiene observaciones, candidatos y casos externos separados de errores certificados. La suite comprueba los identificadores, páginas, nombres de pruebas y datos numéricos; no sustituye la revisión documental y jurídica independiente.

## Prueba de auditoría preventiva (F17)

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/preventive.py research/preventive-example.json
```

El ejemplo compara umbrales bajo capacidad común hipotética; no acredita comparabilidad jurídica ni ejecuta Lean desde Python. Ver research/reform-preventive.md. La suite comprueba casos sintéticos, guardas y el vínculo con el registro.

## Revisión textual (F07) e impacto de referencias (F15)

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/text_audit.py --check
.\.venv\Scripts\python.exe -X utf8 scripts/reference_impact.py
```

El primer control requiere los PDF locales verificados. El segundo usa solo la arista piloto y el evento acotado de 2011. No se acredita cobertura exhaustiva. Ver research/text-priority-impact.md.

## Perfil geométrico CNC (experimental)

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/column_audit.py --check
```

Requiere el PDF CNC local con el hash del manifiesto. Regenera texto local ignorado por Git y contrasta los perfiles y controles. No sustituye las extracciones anteriores ni certifica el orden de lectura completo.

## Piloto de subdivisiones

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/subdivision_audit.py --check
```

Requiere extracciones locales regeneradas con corpus.py y column_audit.py. El cotejo visual de tres artículos del original es un registro separado, no una extracción certificada.

## Identidad de disposiciones y referéndum de 2018

Tras corpus y column_audit, ejecutar python scripts/provisions.py --check desde la raíz con el entorno del proyecto. Se usan solo los perfiles de edición fijados. El manifiesto ro180.json documenta el archivo local adicional. Repetir suite y scripts/verify.py.

## Revisión geométrica puntual del CNC

Tras column_audit.py --check ejecutar python scripts/geometry_review.py --check. Añadir --render si se dispone de pdftoppm en PATH para ver los recortes en tmp/pdfs. Solo lectura visual de RO449, sin redistribución. Coordenadas CNC en puntos desde abajo, columna e índice de línea desde 1, fragmentos desde 0. El testigo comprueba una palabra, sin validar todo el contexto.

## Subdivisiones del original y separación de ediciones

Ejecutar python scripts/subdivision_audit.py --check tras generar la extracción local. Esperar 42 registros por fuente y seis destinos en notas. Consultar research/subdivision-original-review.json. El piloto anterior de 25 numerales es histórico.

## Traspaso de Codex a GPT y RDC · cierre local

python scripts/check_sources.py desde raíz con los PDF locales. Exige correspondencia entre IDs de manifiestos y archivos PDF, cabecera y SHA-256. Excluye descargas parciales .part. No valida firmas ni vigencia. En CI solo se prueba el control con archivos sintéticos.

## Referéndum 2018 y alcance de decisión 16-22-IN/24

Ejecutar python scripts/check_sources.py, python -m unittest discover -s tests y python scripts/verify.py. Los dos PDF nuevos están en el manifiesto reelection-2022-2024.json. research/referendum-2018.json conserva las fechas de hitos por separado y no asigna una frontera jurídica. El RO181 y la convocatoria CNE cotejados vía web no forman parte de los PDF locales; no atribuirles hash. La desestimación no constituye pronunciamiento de fondo de CRE114 o DG1/DG2.

## Cotejo de ventanas dañadas y referéndum 2011

Tras generar cnc-geometric.json:
    python scripts/geometry_overlay.py
    python scripts/geometry_overlay.py --check

La salida es una proyección separada de dos ventanas, no un corpus reindexado. Coordenadas originales en research/geometry-overlays.json. research/referendum-2011.json y Reform2011.lean contrastan resultados, operaciones y escenarios aritméticos; suite y verify.py comprueban reproducibilidad.

## Impacto estructural F15 del referéndum de 2011

    python scripts/historical_impact.py --check

Consulta results/historical-impact-2011.json. El filtro compara raíces y rutas; un origen o destino listado no demuestra ruptura ni validez. Las notas editoriales permanecen fuera del piloto y la frontera jurídica sigue desconocida.

## Historial unificado y selección temporal

    python scripts/history_ledger.py --check
    python scripts/history_ledger.py --check --target EC.CRE.2008.ART.114 --at 2017-05-23 --as-of 2026-12-10
    python scripts/history_ledger.py --check --target EC.CRE.2008.ART.229
    python -m unittest discover -s tests -v
    python scripts/verify.py

Las consultas conservan observaciones documentales directas e indirectas, pero el estado jurídico es desconocido sin fronteras y cobertura revisadas. No convertir la fecha declarada en vigencia automáticamente. Ver research/unified-history.md.

## Piloto de fronteras temporales (F02/F03)

    python -m scripts.boundary_audit --check
    python -m scripts.boundary_audit --check --version EC.ENM.2015-12-21.RO653.ART.8@RO653 --at 2018-08-02 --as-of 2026-12-10
    python scripts/history_ledger.py --check
    python scripts/check_sources.py
    python -m unittest discover -s tests -v
    python scripts/verify.py

La consulta compara fechas documentales; no promueve automáticamente una frontera a revisión jurídica. Ver research/temporal-boundaries.md.

## Mandato judicial y voto individual

    python -m scripts.mandate_audit --check

Compara el registro de evidencia del mandato, la respuesta LOFL73 y los escenarios condicionales. No sustituye la revisión jurídica del plazo. Ver research/mandate-2018.md.

## Control de identidad de votación y auditoría local

    python -m unittest discover -s tests -v
    python scripts/verify.py
    python scripts/check_sources.py

Ver research/vote-identity.md y research/local-release-audit.md. La prueba aislada sin PDF fue una exportación local, no CI remota. A partir de la orden del usuario del 10-12-2026, no ejecutar git add, git commit ni git push hasta autorización explícita.

## F17 — sensibilidad de votación y procedimiento

    python -m scripts.preventive_procedure --check

El piloto distingue resultados bajo hipótesis enumeradas de una conclusión robusta sobre la ley aplicable. Leer research/preventive-procedure.md; no equiparar escenarios con calificación jurídica. Se mantiene prohibición de stage/commit/push.

## Alcance de convocatoria 2025
    python -m scripts.consultation_scope --check

Ver research/consultation-scope-2025.md. Las dos fuentes del CNE se cotejaron visualmente vía web pero no se recuperaron como PDF locales; la reproducción del snapshot no equivale a repetir el cotejo. No ejecutar stage/commit/push.

## Historial de propuestas
    python scripts/history_ledger.py --check
    python scripts/history_ledger.py --check --target EC.CRE.2008.ART.115 --at 2025-09-11 --as-of 2026-12-10
    python scripts/history_ledger.py --check --target EC.CRE.2008.ART.110 --at 2025-12-01
    python -m unittest discover -s tests -q
    python scripts/verify.py

Ver research/proposal-history.md. La sección proposal_traces no contiene versiones jurídicas acreditadas; los estados pertenecen al procedimiento identificado. La evidencia electoral web previa sigue sin PDF local. La auditoría acepta listas de dependencias estándar con saltos de línea, pero no dependencias nuevas ni informes incompletos. Mantener prohibición de stage/commit/push.

## Evaluación de detectores y mutaciones

    python -m scripts.mutation_benchmark --check
    python scripts/scan_extended.py --check
    python -m unittest discover -s tests -q
    python scripts/verify.py
    python scripts/check_sources.py

El primer comando ejecuta los casos Lean y Python; las pruebas Python por sí solas no reejecutan todos los casos Lean. Ver research/detector-evaluation.md y research/detector-coverage.json. Las métricas son exclusivamente sintéticas y no acreditan recall constitucional. No stage/commit/push.

## Descubrimiento y grafo documental de referencias

    python scripts/column_audit.py --check
    python scripts/reference_discovery.py --check
    python -m scripts.reference_graph --check
    python -m scripts.mutation_benchmark --check
    python scripts/check_sources.py
    python -m unittest discover -s tests -q
    python scripts/verify.py

El descubrimiento utiliza las cachés locales generadas por corpus.py y column_audit.py. El cotejo visual es una declaración registrada, no reproducido automáticamente por ejecutar los scripts. Ver research/reference-graph.md. No stage/commit/push.

## Transición electoral 2009

    python -m scripts.electoral_transition --check
    python -m scripts.reference_graph --check

Ver research/electoral-transition-2009.md. Los artículos externos están presentes en copias textuales, no se acredita versión exacta a la fecha de referencia; los disparadores y las fórmulas son condicionales. No stage/commit/push.

## Rutas y reparto de escaños 2009

    python scripts/reference_routes.py --check
    python -m scripts.reference_graph --check
    python -m scripts.apportionment_2009 --check
    python -m unittest discover -s tests -q
    python scripts/verify.py
    python scripts/check_sources.py

Ver research/reference-routes.md y research/apportionment-2009.md. La malla sintética no valida cantones ni demuestra incidencia jurídica. No stage/commit/push.

## Cuadro cantonal CNE y contraste censal 2009
```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.ro515_table --check
.\.venv\Scripts\python.exe -X utf8 -m scripts.apportionment_census --check --check-local
```
Los controles locales requieren RO515 y tres fascículos INEC con sus hashes. El cuadro de asignaciones previstas no constituye resultados definitivos, y las hipótesis de circunscripción no son datos de entrada oficiales recuperados.

## Fronteras poblacionales

    python -m scripts.population_boundaries --check

Modelo literal, no resolución de prioridades legales; fuentes web 2026 sin PDF local. Ver research/population-boundaries.md y research/progress-estimate-v1.json. No stage/commit/push.

## Inventario de subdivisiones y cruce de reformas
    python -m scripts.subdivision_inventory --check
    python -m scripts.subdivision_history --check

El primer comando requiere cachés de corpus y PDF locales, y reproduce adiciones de rótulos, no los cotejos visuales. El segundo usa instantáneas y manifiestos; las coincidencias estructurales no son versiones jurídicas. Ver research/subdivision-inventory-history.md.

### Iteración XXXI — reproducción local
- `python -m scripts.competence_history --check`
- `python -m scripts.procedure_2015_evidence --check`
- `python scripts/check_sources.py`
- `python -m unittest discover -s tests -q`
- `python scripts/verify.py`
- `python -m scripts.mutation_benchmark --check`
- `python scripts/history_ledger.py --check`
