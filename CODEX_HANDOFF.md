# CONSTITUTION.EC — relevo consolidado GPT/RDC → Codex

## Retorno a GPT con RDC · 10 de diciembre de 2026

**Leer primero [CHECKPOINT.md](CHECKPOINT.md)**, desde su cabecera hasta las cuatro entradas más recientes. El anexo contiene el mandato íntegro. La base local verificada es `6b15192`. Los recuentos y las prioridades de la entrega inicial que sigue son históricos.

- Continuar en la carpeta local existente, rama main. El remoto carece de los avances locales. No hacer pull, push, despliegue ni redistribución de PDF. No sobrescribir cambios del usuario.
- Se verificaron 22 PDF, 57 pruebas y 180 teoremas. Se mantienen siete casos y cero errores constitucionales certificados. Se revisaron ventanas concretas en 19 páginas con alertas y cinco de control. Se registraron 42 numerales por copia en el piloto.
- El suplemento RO 180 ya está en el inventario. La primera tarea pendiente es obtener y cotejar el anexo 2 del suplemento RO 181 de 2018. Registrar por separado el resultado de la votación, el texto y la fecha de efectos. No deducir vigencia a partir de una compilación.

En PowerShell, desde la raíz local, comprobar el estado antes de modificarlo.

```powershell
git status -sb
git log -2 --oneline
$env:Path = "$HOME\.elan\bin;$env:Path"
$env:TEMP = (Resolve-Path tmp).Path
$env:TMP = $env:TEMP
$py = '.\.venv\Scripts\python.exe'
& $py -X utf8 scripts/check_sources.py
& $py -X utf8 -m unittest discover -s tests
& $py -X utf8 scripts/verify.py
```

## Entrega histórica de GPT/RDC a Codex
Fecha de corte y traspaso: 2026-12-10, America/Guayaquil.
El usuario solicita explícitamente retomar en Codex la conversación «Desarrollar CONSTITUTION.EC» (ID 01a260b7-c6e1-79f2-97a5-b70273fa021b). Esta instrucción supersede la restricción temporal anterior de no usar Codex; NO supersede las restricciones de privacidad, despliegue, remoto o alcance científico.

## 0. Estado de reanudación
- Raíz: C:\Users\saint\OneDrive\Escritorio\constitucion; rama main; remoto privado kaijin7/constitution-ec.
- Último commit de desarrollo: 0ade241 (14 commits locales desde 9e67445, base recibida de Codex; el commit de este relevo añade documentación). No push, no despliegue, no cambios en otros proyectos.
- Base inicial: 14 teoremas, 12 tests, 5 PDF. Estado final GPT/RDC: 177 teoremas auditados, 51/51 pruebas Python, 21 PDF locales; 7 casos estructurados, 8 falsos positivos de extracción descartados (2 estructurales y 6 textuales), 3 controles F09, 0 errores constitucionales certificados, 0 revisión jurídica humana independiente. 17 familias abordadas con alcance desigual, NO 17 detectores completos ni porcentaje de formalización integral.
- Lean 4.36.0, sin Mathlib; Python 3.14.7/pypdf 7.1.1, .venv existente; no reinstalar ni repetir compilación DVNS completa (presión de RAM). Mantener arquitectura minimalista y tipada.
- CHECKPOINT.md es diario cronológico inverso y termina exactamente con BASE.md (SHA-256 3e519b0684aaceb587161abad996ca70adec11e5f53a0744c91ce88945bda7d3). Leer AGENTS.md, este documento, CHECKPOINT.md y BASE.md. Las entradas antiguas con números «esperados» no prevalecen sobre auditorías actuales.
- RESEARCH.md, REPRODUCE.md, research/*.md, data/manifests/*.json, results/*.json/csv, pruebas y código constituyen la evidencia detallada; no inventar fuentes ni sustituirlas por resúmenes. data/raw y data/normalized son locales e ignorados por git; no publicar ni redistribuir PDF/textos. Evitar tocar otros repos, sesiones o datos.

## 1. Historial completo del trabajo de este chat (orden cronológico)
| Commit | Trabajo y resultado |
|---|---|
| a71e90f | Art138Application: fórmula LOFL mitad más uno redondeada, diferencia par/impar, 126250 comparaciones acotadas; Acta 931/RO584/RO326/dictamen 4-20-RC/20. 22 teoremas, 14 tests, 9 PDF. |
| 21e0a84 | Temporal: cobertura, inicio opcional, comparación condicional de umbrales y testigos 70..91 (137) y 77..100 (151). Compilación LOFL 2025, candidato EC-CRE-QUANT-CAND-0001 PROBABLE/UNRESOLVED. 33 teoremas, 16 tests, 10 PDF. |
| fe0fb9c | Referendum y References: resultados A-E 2024, guardas publicación/anexo; RO508/554/610/142; F01 edición/ámbito, piloto RT20→179. 46 teoremas, 19 tests, 14 PDF. |
| 8ee3539 | Versions: cobertura bitemporal, publicación/conocimiento/efectos separados, cinco eventos 2011–2025; RO490/653/377, sent018 y sent12_25. 57 teoremas, 21 tests, 19 PDF. |
| 47a9e29 | Amendments2015: rutas de cese por referéndum (2/4) y decisión judicial/notificación (resto del instrumento); expediente 11-16-CN/19, 20 PDF; F01 siete referencias iniciales, 5 notas y 2 copias RT20→179. 64 teoremas, 25 tests. |
| 366026d | Calendar/CalendarSnapshot y scan_extended: 93 fechas, 19 tuplas distintas, 0 imposibles; 24 referencias candidatas (22 notas marcadas, 2 copias RT20→179), 3 multilínea, 12 listas, 4 ocurrencias con numerales; 184800 combinaciones gregorianas contra datetime. 74 teoremas. |
| caab709 | ReferenceTime, Deadlines, DeadlineSet: F02/F03 con identidad/cobertura/frontera/excepciones; F05 ventanas inclusivas y equivalencia de factibilidad conjunta y por pares. 94 teoremas, 29 tests. |
| c24cb36 | CaseAudit/Suspension: detector lineal equivalente al cuadrático, 4369 listas sintéticas; Acta 930 (PDF 21), suspensión 2023, seis casos estructurados. 106 teoremas, 33 tests. |
| 18a0f45 | ReformProcedure/Preventive: F13 trazas parciales 441.2/442, fracciones y plazos normalizados; F17 CLI JSON comparación exacta de umbrales, 2197 casos exhaustivos; iniciativa 46/137 y aprobación 94/36; 7 casos. 130 teoremas, 37 tests. |
| 7be0a4f | Normative/NormativeImpact: F08 obligación/prohibición, F09 titularidades exclusivas, guardas de equivalencia/excepciones, 981 combinaciones, 3 controles de competencias, cambios de candidato F17. 147 teoremas, 40 tests. |
| 4471ac6 | Dependencies/Complement: F10 bloqueo de derivabilidad sin semilla, cierre Python y 4096 grafos/semillas contra oráculo; F12 omisión condicionada a mandato/exigibilidad/cobertura/ausencia. 157 teoremas, 42 tests. |
| 689b47e | Priority/Precedent/ReferenceImpact: F11 jerarquía ordinaria con guardas, F14 roles jurisprudenciales, F15 revisión de origen no modificado; F07 seis I I que son numerales 11; RO490 añade art.180. 171 teoremas, 45 tests. |
| b6066c3 | column_audit: reconstrucción geométrica CNC hash-específica 72 páginas, 8088 fragmentos (7942 cuerpo/146 pie), 19 páginas ambiguas, 652 numerales candidatos, 474 rótulos preservados, 6/6 controles previos; corrección art.77 frente a 82. 171 teoremas, 48 tests. |
| 0ade241 | Subdivision: rutas tipadas, evidencia por edición, 25 numerales visualmente cotejados RO449 (120:13,436:10,441:2) y 75 observaciones en tres copias, 100 registros, seis destinos de notas. 177 teoremas, 51 tests. |

## 2. Inventario de evidencia, límites y modelos
### Corpus y fuentes
Cuatro fuentes constitucionales (manifiesto cre.json): RO449 facsímil 82p (solo visual), CNC 80p digitalización, Presidencia 170p y Defensoría 163p consolidaciones Ediciones Legales, ambas declaran última reforma 30-05-2024, no independientes. 444 artículos principales y 30 del régimen de transición por copia textual, 1422 rótulos en index.csv, no exhaustividad de subdivisiones ni vigencia al corte. RO449 PDF p32/65/78/79 y CNC p31/64/77/78 para casos estructurales; dos lecturas OCR específicas al hash: 3811→380, II→11. No corregir silenciosamente.
Otros manifiestos: ro568 (1), art138-evidence (4: RO326, acta931, RO584, dictamen4-20), lofl2025 (1), history-2024-2025 (4: RO508/554/610/142), history-2011-2025 (5: RO490/653/377/sent018/sent12_25), 2018-corroboration (1: expediente11_16_cn), acta930 (1). Total 21. Páginas/hash/URL exactos en los manifiestos. Fuente con firma no verificada no se convierte en autenticidad probada. RO449 no extraer/redistribuir; respetar restricciones de las consolidaciones.
### Casos y observaciones
results/case-register.json (7 entradas):
1. EC-CRE-QUANT-CAND-0001: divergencia textual CRE138 vs LOFL64 (PROBABLE/UNRESOLVED); RO568 pp4–5, LOFL2025 p49, acta931 p59, RO584 p2. Enmienda 30-05-2024 cambia ratificación de objeción parcial de 2/3 a mayoría absoluta; objeción recibida 15-05, ratificación 04-06: 76 sí/29 no/16 abst., 121 registrados; secretaría explicita 70 antes 92. RO584 21-06. Distinguir mayoría estricta 69 de fórmula LOFL redondeada 70 con 137 miembros. No presumir 137/138 padrón exacto solo desde umbrales ni usar asistentes como denominador. Comparación 92→70 afecta 70..91 (22 cantidades) bajo capacidad común 137, no afecta si cap=69. No certificar jerarquía/aplicabilidad/ilegalidad; falta cadena integral LOFL64, art.8 y vigencia de reformas.
2. EC-CRE-REF-PILOT-0001: RT20→179 en Presidencia p166 l16 y Defensoría p159 l7; texto no nota según contexto revisado, destino documental presente; identidad y fronteras temporales por completar.
3. EC-CRE-TIME-OBS-0001: 20 días calendario entre recepción y votación de objeción; texto 30 días; no prueba cómputo legal ni segunda obligación comparable.
4. EC-CRE-CITE-OBS-0001: expediente 11-16-CN/19, párr28 RO653 vs párr31 cita RO635; no atribuir lapsus al auto sin original; no error constitucional.
5. EC-CRE-JUDICIAL-OBS-0001: sentencia 12-25-IN/25 26-05-2025, invalida arts 1,3,4,5,6,7 de resolución CJ006-2025; art.2 no listado NO equivale a válido; no invalidó CRE86. Benchmark externo, no descubrimiento del motor. Efectos/notificación pendientes.
6. EC-CRE-SUSPENSION-OBS-0001: acta930 pp PDF38,40,43,44: primer debate 01-11-2022, disolución 17-05-2023, reinstalación 17-11-2023, segundo debate 30-05-2024; 576 días brutos, 184 pausa, 392 activos si suspensión aplicable; plazo reportado 01-06-2024 (2 días de margen). Desplazamiento literal 01-12-2023+184 días=02-06-2024, diferencia de 1 día sin clasificación; verificar acta808, memorando AN-PR-CGAJ-2024-0232-M de 22-05-2024, cómputo/inclusividad/autoridad. No modelar año general como 365 días.
7. EC-CRE-REFORM-OBS-0001: dictamen 4-20-RC/20 p2/p5 iniciativa 46 firmas de 137 el 24-06-2020, califica vía 441.2 para propuesta relativa al tercer inciso del 138; Acta930 p89 (impresa80) 94 sí/36 no/130 registrados, 30-05-2024. RO568 sustituye artículo íntegro; núcleo coincide, alcance íntegro pendiente. No confundir con 76 votos de aplicación. Padrón exacto y tiempo legal no acreditados.

### Historia y pendientes de evidencia
research/version-events.json: E2011-Q4-Q5 RO490 pp3–4 modifica RT20, sustituye 179 y 181, suprime último inciso 180. F15 filtro no marca RT20→179 si ambos extremos afectados, sí hipotéticamente si solo 179; ni origen modificado implica revisión ni la referencia necesariamente rota.
E2015-DEFERRED RO653 21-12-2015, arts.2→CRE114 y 4→CRE144.2 diferidos 24-05-2017; resto según publicación, verificar excepciones. E2018-CC: fallo 018-18-SIN-CC 01-08-2018; publicación 30-04-2019 a confirmar; efecto desde notificación según auto citado, excepción 2/4 del instrumento por referéndum. CNE proclamación 08-02-2018 y publicación 14-02-2018; RO180/181 localizados, RO181 imagen p6 anexo2 sustituye 114 y 144.2; p7 solo extracción. Intentos RDC 403/404/no PDF; no hash de esas fuentes. Acuerdo MDT-2019-373 RO102 corrobora notificación 02-08-2018 (texto, descarga403), no fijarla como hecho primario sin auto/notificación. Recuperar RO180/181, auto original 8-16-IN-19, constancia y sentencia original. No resolver 653/635 por conjetura.
E2021-272 RO377 publicado 25-01-2021, 272.4, transitoria120 días; efecto según publicación documentada. E2025-CJ ver caso externo anterior.
Referéndum 2024: research/referendum-2024.json, RO508/554; tres A/B/C aprobadas, D/E rechazadas. Conteos exactos en Referendum.lean y JSON; validar facsímil y porcentajes antes de citarlos. A afecta158 y disposiciones; B79; C86.2/3 + LOGJCC con reglas de demora/transición; D422 rechazada, E anexo pendiente. RO610 29-07-2024 y RO142 13-10-2025 reforman LOFL9, no acreditan cadena LOFL64; verificar cláusulas de vigencia, original RO326 disposición final (vigencia general 14-05-2021 y excepciones por verificar), RO610 y RO142. Proyecto LOFL vetado totalmente/no ratificado 27-01-2026 no ley. 2025 referéndum cuatro rechazos, RO177/CNE; fuentes en research/fuentes-ec.md. Revisar decisiones propuestas 2026 (7-24-RC/26, 9-25-RC/26 y /26A) y desenlaces a corte 10-12-2026, sin inferir cambios de propuesta/dictamen.

### F01–F17: alcance efectivo
F01 References/Subdivision: presencia de rótulo por edición/ámbito, ausencia solo con cobertura explícita del alcance; no sufijos/corpus externo/exhaustividad. reference_scan v1 (7) y scan_extended v2 (24) son regex delimitadas, no recall medido; contexto marcado nota no certeza jurídica, revisar truncamientos de sufijos y referencias extranjeras/históricas.
F02/F03 ReferenceTime: límite de cese/inicio, identidad y cobertura acreditadas, excepciones externas (transición, ultraactividad, referencia estática/dinámica, sustitución, jurisprudencia), unknown por dato ausente; sin casos reales plenamente clasificados.
F04 Calendar: gregoriano año positivo, 19 tuplas de 93 fechas, 0 inválidas, no calendario jurídico.
F05 Deadlines/DeadlineSet/CaseAudit/Suspension: intervalos discretos inclusivos comparables, factibilidad conjunta por pares y máximo inferior, O(n) dos recorridos equivalente a O(n²), una pausa ordenada; no cómputo general de días hábiles, disyunciones, recursos o suspensiones múltiples.
F06 Structure/Snapshots/Subdivision: rótulos contiguos, 444+30 por edición, no prueba de validez. F07 text_audit: seis I I en CNC cotejadas RO449 (PDF18,23,24,34,43,53), numeral 11. No palabras duplicadas originales; caso 77.11 mal atribuido a 82.
F08 Normative: obligación/prohibición acción booleana idéntica, permisos sin restricción dura; no permisos fuertes, derrotabilidad completa ni equivalencia inferida.
F09 Normative: titularidades exclusivas distintas bajo mismo alcance y excepciones excluidas; no confundir gestión/titularidad. Controles arts260/265 concurrencia, 261.6/264.7 funciones diferenciadas; art226 no ausencia por corpus incompleto. F10 Dependencies: derivación finita conjuntiva, semillas, cierre y testigos; ciclo textual no equivale a bloqueo; no alternativas disyuntivas.
F11 Priority: jerarquía ordinaria art425 con competencia/derechos/temporalidad revisados; separado alcance de sentencia. No declarar nulidad. F12 Complement: candidato a omisión solo mandato, exigibilidad, cobertura, ausencia acreditados; instrumento encontrado ≠ implementación.
F13 ReformProcedure: fracciones 441.1 8%, 441.2 1/3 y 2/3, 442 1%, 444 12%/2/3; intervalos 90/45/7 normalizados; secuencias parciales 441.2/442, gate ternario; no vía seleccionada automáticamente ni procedimiento completo.
F14 Precedent: distinguir holding/dictum/dissent, caso dictamen 4-20-RC/20 mayoría vs voto salvado no contradicción de holdings; comparabilidad y tratamiento posterior externos.
F15 ReferenceImpact: IDs por ámbito, revisión de enlaces hacia destino modificado con origen no expresamente modificado; no cobertura completa. F16 Votes/Art138Application/Temporal/Referendum/Preventive: umbrales y redondeo exactos, denominador verificado externamente; no inferir padrón. F17 Preventive CLI JSON, NormativeImpact y ReferenceImpact: impacto cuantitativo/alertas, cambios de estado, no aprobación automática ni interpretación arbitraria de borrador. Python contrastado con oráculos pero no extraído formalmente de Lean.

### Reconstrucción geométrica y subdivisiones (punto inmediato)
column_audit.py perfil CNC SHA específico pp8..79, coordenadas pypdf, 595x842, rotación 0, transformación identidad. Corte y=75 con pie exacto; corte inicial 100 descartado por perder ocho fragmentos legítimos pp10/15. Agrupa tolerancia baseline1.2, distancia <245, anclas separadas235..260, corte (l+r)/2+60, alerta cercanía <25 o baseline <1.5, preservación de IDs, sin corregir glifos. 19 páginas ambiguas (column-profile.json), 53 sin alertas definidas (no certificadas), 652 pares candidato padre/número (165 ambiguos,487 restantes), no incluye I I ni literales ni disposiciones no indexadas. Seis controles coinciden, no muestra independiente. CNC p22 l95→línea geom38 col1 y296.6 chunk102 art77, antes art82. data/normalized/cnc-geometric.json local ignorado.
Subdivision.lean (6): ruta tipada paragraph/numeral/literal (no imponer que numeral dependa de inciso; literal ordinal no decodificado), estados unknown/observed/confirmed/absent; ausencia limitada a numeral positivo de primer nivel con cobertura revisada de artículo/edición, no anidados ni otras ediciones. RO449 p29–30,72–73: 25 numerales revisados (120 1..13;436 1..10;441 1..2). 75 observaciones (25 por cada otra copia), 100 filas no 100 disposiciones únicas. results/subdivision-reference-pilot.json: 4 ocurrencias con 6 destinos (120.6,436.1,436.6 en ambas consolidaciones), todos observados, todos marcados nota; no enlaces normativos confirmados. Grupos ordinales de transitorias reinician después de vigesimonovena en consolidados: no usar ordinal como identidad global. Debe incluir instrumento emisor, fecha, grupo y versión. No se verificaron íntegramente incisos/literales ni textos.

## 3. Orden de trabajo prioritario (autonomía)
1. Reproducir baseline local, verificar todos los hashes 21 PDF, suite/Lean y estado git; no reinstalar si funciona. Si cambió HEAD, inspeccionar y reconciliar sin revertir trabajo ajeno. Resolver documentación desactualizada (REPRODUCE dice doce teoremas; corregir sin tocar BASE).
2. Disposiciones transitorias/general/derogatoria/final por instrumento de origen; revisar los reinicios en Presidencia/Defensoría con RO449 y anexos de reformas; empezar con piloto verificable (transitoria primera, anexos 2018/2024, distinguir RT y transitoria). Identificadores versionados y alcance por instrumento; no inventar secuencia ni etiquetar citas de notas como norma. Añadir tests adversariales de ordinales repetidos, páginas cruzadas, ámbito y versión.
3. Revisar 19 páginas geométricas ambiguas y una muestra no sesgada de páginas sin alerta, contra facsímil. Registrar coordenadas, hipótesis, discrepancias y cobertura; no maquillar OCR. Ampliar numerales/literales/incisos de artículos prioritarios 11,82,84,226,424–428,436,441–444,138,179/181, procedimientos y transitorias. No forzar extracción exhaustiva si fuente no lo permite; priorizar exactitud y métricas honestas de precision/recall con conjunto de verdad.
4. Reconstruir historia primaria 2008–10-12-2026 por disposición y eventos, resolver fuentes de 2018 y LOFL/art138, acto 808/memorando, referéndum 2024 E, decisiones 2025/26. Acreditar cobertura y vigencia solo con cadena de reformas, derogaciones, efectos y decisiones. Añadir hechos reales a F02/03/05 con guardas. No cambiar el corte sin autorización.
5. Integrar detectores: esquema tipado común de fuentes/versiones/casos, reportes de cobertura y ejecución reproducible, grafo de referencias revisadas y análisis preventivo local; promover solo evidencia verificada, separar candidatos, hallazgos externos y rechazos. Mejorar F13/F17 sobre rutas faltantes, referencias y plazos; F08/F09 sobre casos verificables, F10/F12 sobre evidencia real. Evitar teoremas desligados y abstracciones/LOC innecesarios. Completar entregables V1/paper ES+EN solo cuando evidencia y evaluación lo permitan. No pasar V2/V3 antes de V1.
6. Trabajar en bloques autónomos hasta requerir una decisión material o límite de cuota, usando máxima capacidad razonable para problemas difíciles, modelos/effort más económicos para tareas mecánicas si disponibles; comprobar cuota de 5h/semanal tras hitos y, si llega al 8% en cualquiera, preservar reserva con checkpoint completo para GPT/RDC. No usar cuota para llegar artificialmente al umbral; si no puedes consultar, dilo. Cada bloque significativo: tests, auditoría de axiomas, git diff --check, commit local, checkpoint con BASE intacto, RESEARCH/REPRODUCE. Reportar fallos y correcciones. No push/deploy ni hacer cambios fuera de proyecto.

## 4. Reproducción exacta
PowerShell en raíz con entorno existente:
    $env:Path = "$HOME\.elan\bin;$env:Path"
    .\.venv\Scripts\python.exe -X utf8 scripts/corpus.py
    .\.venv\Scripts\python.exe -X utf8 scripts/reference_scan.py --check
    .\.venv\Scripts\python.exe -X utf8 scripts/scan_extended.py --check
    .\.venv\Scripts\python.exe -X utf8 scripts/text_audit.py --check
    .\.venv\Scripts\python.exe -X utf8 scripts/column_audit.py --check
    .\.venv\Scripts\python.exe -X utf8 scripts/subdivision_audit.py --check
    .\.venv\Scripts\python.exe -X utf8 scripts/reference_impact.py
    .\.venv\Scripts\python.exe -X utf8 scripts/preventive.py research/preventive-example.json
    .\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
    .\.venv\Scripts\python.exe -X utf8 scripts/verify.py
    git diff --exit-code -- ConstitutionEC/Snapshots.lean results
    git status -sb
    Get-FileHash BASE.md -Algorithm SHA256
verify.py compila y enumera #print axioms; no sorry/admit/sorryAx/axiom/native_decide/unsafe/extern (regex incluso comentarios Lean), solo axiomas estándar admitidos; usar decide +kernel. Revisar CI y versiones fijadas; no decir CI remoto ejecutado para los commits locales. La prueba test_handoff exige que CHECKPOINT.md termine con los bytes originales de BASE.md; añadir entradas mediante preservación byte a byte. El código Python no equivale a extracción formal de Lean, no venderlo como tal.

## 5. Mandato científico y comercial
V1 Constitución, incluye todas subdivisiones, preámbulo, transitorias, derogatorias, finales, decisiones indispensables y cadena histórica; V2 códigos, V3 después. No prometer un sistema automático de preaprobación legal; objetivo de apoyo preventivo con evidencia y revisión humana. Separar dato extraído, hipótesis, prueba matemática, conclusión jurídica y revisión independiente. Cero hallazgos es resultado válido. Mantener trazabilidad ID/hash/página/versión/premisas/prueba/testigo/excepciones/alternativas/jurisprudencia/revisión/limitaciones. No usar conteo de teoremas como porcentaje de finalización ni fabricar precisión/recall. Mantener confidencialidad de documentos y remoto privado. BASE.md contiene íntegramente el mandato original y los 20 entregables; prevalece en todo lo que no modifica expresamente el usuario en el relevo.

## Actualización GPT/RDC posterior al relevo 147a17a

Se reprodujo el estado recibido (180 teoremas, 57 tests, 22 PDF, BASE íntegro). En 14eaf68 se agregaron auto16_22 y ro448ec (24 PDF), Election2018.lean y evidencia de alcance de 16-22-IN/24: mérito limitado al inciso 2 del Código de la Democracia art.93, frontera jurídica de Q2 desconocida; RO181 no recuperado localmente. En aab43de se completaron transcripciones puntuales CNC 19-12/35-102 mediante capa separada (geometry_overlay.py), no se modificó el corpus original; se cotejaron las cinco preguntas constitucionales de 2011, nueve operaciones, totales y composición/votos del Consejo de la Judicatura, sin asumir vigencia. Último bloque, PathImpact.lean y historical_impact.py integra rutas de artículos y operaciones 2011; RT20→179 cotejado visualmente en RO490 PDF3, Q4 origen/Q5 destino, ambos en publicación conjunta. 201 teoremas, 65 tests, 24 PDF, 7 casos estructurados, 0 errores constitucionales certificados. Leer cabecera actual de CHECKPOINT.md, research/reelection-2018-scope.md, research/historical-2011-overlay.md y research/path-impact-2011.md. Reproducir con check_sources.py, suite, verify.py, geometry_overlay.py --check (proyección local existente) y historical_impact.py --check. Próxima prioridad: versiones e identidad de 2015/2018/2024 con efectos jurídicos explícitos y desconocidos, ampliar aristas primarias, no reintentar indiscriminadamente RO181/auto8-16-IN. No push, no despliegue ni redistribución. GPT_RDC_HANDOFF.md del usuario se conserva sin seguimiento ni modificaciones. No se dispone de medidor verificable de cuota GPT.

## Actualización GPT/RDC: historial unificado

Base c3f0384. 208 teoremas auditados, 68 tests, 24 PDF comprobados, siete casos y cero errores constitucionales certificados. Se añade research/amendments-2015.json (15 artículos/16 rutas/4 cláusulas propias) y se precisa C/E de 2024 desde RO508 (86.3.PAR.2, art327 rechazado). scripts/history_ledger.py y results/history-ledger.json contienen 67 operaciones de 16 agrupaciones, 24 approved/22 enacted/19 judicial_declaration/2 rejected; preserva identidad de instrumento y disposiciones, fechas declaradas frente a fronteras revisadas null, tipo de publicación, hash/páginas, conocimiento y aplicación desconocida. Query --target --at --as-of enlaza efectos sobre disposición de enmienda a un salto, sin inferir efecto jurídico. VersionSelection.lean (7 teoremas) y scripts/version_selection.py, 29.584 casos sintéticos, selección de intervalos revisados con cobertura explícita; no integra automáticamente datos no revisados. Leer CHECKPOINT.md y research/unified-history.md. Próximo: obtener y revisar fronteras reales antes de integrar F02/F03, LOFL, auto/notificación 2018/RO181, ampliar referencias primarias y motor F17. No push ni despliegue.
