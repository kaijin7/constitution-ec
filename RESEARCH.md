# Diario científico

## 2026-12-10 · Inicio

La carpeta estaba vacía. Se preservó el mandato en BASE.md, se inicializó Git y se creó un remoto privado. El objetivo del corte es el 10 de diciembre de 2026. El intervalo de vigencia reconstruido sigue abierto. Dos agentes distintos examinaron Lexifina y fuentes ecuatorianas, respectivamente. Ninguno constituye revisión jurídica humana.

Hipótesis de control F06. Un número por sí solo no identifica una disposición. Las dos compilaciones de Ediciones Legales reinician la numeración tras el encabezado del régimen de transición. Comparar en un único espacio produce 30 falsos duplicados por compilación. Las copias tienen paginación y referencias editoriales distintas y no constituyen dos ediciones independientes de distinta autoría.

Contraste de copias. La digitalización del Consejo Nacional de Competencias (CNC) advierte de errores. En p. 64 se lee «Árt. 378» y «Art. 3811». En la imagen del Registro Oficial 449, p. impresa 64, PDF 65, se leen 378 y 380. El régimen presenta «Art. II» en CNC p. 77 frente a 11 en la p. impresa 77 del RO, PDF 78. El guion de «Art.- 16» también está en el original, p. impresa 78, PDF 79. Es un caso de tolerancia tipográfica del parser. Se preservan los rótulos y se documenta cada equivalencia. Ninguno justifica denunciar un defecto constitucional.

## 2026-12-10 · Primera iteración verificable

- Se reprodujeron siete pruebas seleccionadas de DVNS y se revisaron sus axiomas. El intento integral se interrumpió por memoria en el módulo de numeración. Detalle en [réplica italiana](research/dvns.md).
- La hipótesis F06 de contigüidad se satisface en seis secuencias normalizadas. Dos sospechas se rechazaron por contraste visual. Los expedientes documentales están en [JSON](results/rejected.json) y [CSV](results/rejected.csv). Se mantienen separados de cualquier hallazgo constitucional.
- El prototipo F16 contrasta los dos tercios de la redacción original del art. 138 con una interpretación estricta de la mayoría absoluta en la compilación de 2024. La táctica aritmética no resolvió por sí sola la negación existencial. Se dio el testigo explícito v = a cuando el máximo disponible alcanza el mínimo. La inclusión entre umbrales requiere n positivo. Para n = 0, v = 0, la desigualdad de dos tercios se satisface y la estricta no. Por eso la precondición se conserva.
- Un tercer agente reprodujo las nueve pruebas iniciales y la auditoría Lean. Identificó una omisión de rótulos alternativos, falta de cotejo entre certificados e índice y testigos obsoletos. Se corrigieron los tres casos. El pase posterior incluye regresiones de mayúsculas, palabras completas y citas en prosa. La revisión fue automática y sobre el mismo equipo.

## 2026-12-10 · Segundo traspaso a GPT normal y RDC · artículo 138

Umbral observado de 8 % restante en cinco horas y 20 % semanal. Se detuvo la investigación. Esta actualización prevalece sobre la prioridad 1 anterior. Base previa 8ea7476 con CI aprobada. Consultar git log -1 para el commit de este traspaso. El anexo maestro sigue íntegro.

Se recuperó el [tercer suplemento del RO 568](https://www.congope.gob.ec/wp-content/uploads/2024/12/Enmienda-Constitucional_Votacion-asambleistas-Art.-138.pdf) alojado en CONGOPE, 55 páginas. Quinto PDF local data/raw/ro568.pdf, SHA-256 153e8144604534ad32d7536336bc5e6022502ff6bf73731ea4580f8f14d93075. Manifiesto separado data/manifests/ro568.json. No añadirlo al extractor F06 de cuatro fuentes. Para recuperarlo en otro equipo usar la URL del manifiesto, verificar SHA-256 y consultar visualmente las páginas 4 a 6. La extracción de texto con pypdf fue insuficiente. Se cotejaron imágenes con Poppler. No se validaron firmas digitales.

- P. 4, artículo único. Se sustituye el art. 138. Para ratificar el texto inicial ante objeción parcial se pasa de dos tercios de miembros en el RO 449, p. impresa 31, a mayoría absoluta. El allanamiento y enmienda requieren mayoría de asistentes. El plazo de examen es de treinta días desde la entrega. Ante objeción total se mantienen la espera de un año y los dos tercios de miembros.
- P. 5, disposición final única. Entrada en vigor al publicarse el 30-05-2024. Si concurre objeción por inconstitucionalidad, se resuelve primero. P. 6, certificación que cita el dictamen 4-20-RC/20. Contraste con Presidencia p. 56 línea 9 y Defensoría p. 54 línea 11. El CNC p. 31 líneas 101–103 presenta un defecto de digitalización en el verbo ratificar.
- Próximo paso concreto para GPT con RDC: modelar el evento del 30 de mayo y probar el 29, 30 y 31 de mayo de 2024, distinguiendo vigencia de aplicación a expedientes pendientes. Comprobar cambios intermedios, dictamen y reglas de denominador y redondeo antes de asignar votos. No usar 138 como número de miembros reales. No se modificó Lean ni se declaró un hallazgo. Vigencia integral al corte pendiente. Después retomar prioridad 2.


## 2026-12-10 · Último estado para GPT y RDC · corte temporal cerrado

Sobre el commit 76255f3 se añadió ConstitutionEC/Art138.lean y su importación. El usuario autorizó usar la reserva para terminar una unidad completa. La lectura inicial fue 3 % en cinco horas. Este estado prevalece sobre los anteriores.

RO 568, pp. 4 y 5, data/manifests/ro568.json. En mayo de 2024, published_iff demuestra que el evento ya se publicó exactamente en los días 30 y 31 dentro de la ventana. boundary comprueba por kernel el día 29 anterior, 30 y 31 publicados y 0 y 32 fuera del dominio. Se verificaron 14 teoremas en total. No hay hallazgo constitucional. La fecha no resuelve la aplicación a expedientes pendientes.

Para reanudar, ejecutar los comandos de abajo y consultar git log -1. Siguiente tarea independiente: documentar el régimen aplicable a objeciones pendientes al 30 de mayo y el denominador de votación antes de conectar Art138 con Votes. Conservar la incertidumbre si falta evidencia.


## 2026-12-10 · Aplicación observada del art. 138 (GPT + RDC)

## 2026-12-10 · Iteración GPT + RDC · aplicación observada y cómputo LOFL

Base de trabajo 9e67445, rama main. Esta actualización prevalece sobre anteriores. Se recuperaron cuatro PDF auxiliares por RDC (RO 326, acta 931, RO 584 y dictamen 4-20-RC/20), con hash y páginas en data/manifests/art138-evidence.json; nueve PDF locales en total, no incorporarlos al extractor constitucional de cuatro fuentes ni publicar los archivos. Expediente documental en research/art138-application.md. La revisión visual del RO 326 directo no estuvo disponible en el visor web; se contrastó su extracción con la imagen del art. 8 en compilación institucional. No se verificaron firmas.

Caso histórico observado: objeción parcial de Participación Ciudadana recibida 15-05-2024, enmienda 30-05, votación 04-06: 76 afirmativos, 29 negativos, 16 abstenciones, 121 registrados, umbral explícito 70 (antes 92), aprobación de ratificación de arts. 2, 5 y disposición reformatoria segunda; RO 584 publicado 21-06. Caso singular documentado, no regla vinculante universal para todos los pendientes. La Asamblea informó 137 miembros para instalación 2023; no inferir denominador exacto únicamente de 92/70 ni confundir presentes con integrantes.

Art138Application.lean agrega ocho teoremas: fórmula redondeada LOFL, equivalencia, diferencia en impares, coincidencia en pares, relajación para n≥4, ambigüedad del denominador, comparación de caso real y testigo sintético. El prototipo Votes permanece intacto y se distingue la mayoría estricta (69 de 137) de la lectura aritmética del art. 8 LOFL (70). No se certificó validez jurídica general ni hallazgo constitucional. Cuatro teoremas nuevos sin dependencias de axiomas; los restantes solo dependencias estándar permitidas. 22 teoremas totales, 14 pruebas Python, 126.250 comparaciones acotadas adicionales (n=1..500, v=0..n+1). El intento inicial de dos certificados necesitó desplegar Votes.condition para inferir Decidable; el primer test de manifiesto detectó un carácter omitido en el hash transcrito, corregido calculándolo desde el archivo. Repetición satisfactoria.

Siguiente prioridad: comprobar la versión exacta de LOFL art. 64 durante y después de la enmienda, con reformas y decisiones relevantes; documentar posible divergencia entre los umbrales de LOFL y Constitución sin declarar inconstitucionalidad, modelar aplicación como estado desconocido cuando falte evidencia. Después construir registro temporal reutilizable y examinar RO 554; no expandir V2. Hallazgos constitucionales certificados, condicionales, probables y jurídicamente revisados: cero. Dos falsos positivos históricos se mantienen. La vigencia integral al 10-12-2026 sigue no acreditada. La cuota de Codex no se consultó ni se utilizó. Ejecutar git log -1, suite Python y scripts/verify.py en RDC antes de reanudar.

## 2026-12-10 · GPT + RDC · núcleo temporal y divergencia documental

Base a71e90f. Nuevo expediente research/art138-lofl-divergence.md, identificador EC-CRE-QUANT-CAND-0001: discrepancia textual PROBABLE, efecto jurídico UNRESOLVED. No es un hallazgo constitucional certificado ni jurídicamente revisado. La compilación LOFL alojada en mit.gob.ec declara última reforma 13-10-2025 y conserva mayoría calificada para objeción parcial (PDF 49). Cotejo visual de pp. 1 y 49, hash local verificado y manifiesto data/manifests/lofl2025.json. Diez PDF locales en total, sin redistribuir. La portada advierte vigencia general diferida de reforma 2020; no se logró recuperar la frase del original por extracción y falta cotejo visual de la disposición final. No se presume vigencia al corte ni ausencia de reformas posteriores. La propuesta LOFL vetada totalmente y no ratificada 27-01-2026 no es ley vigente.

Temporal.lean añade once teoremas y tipos mínimos para cobertura inclusiva, publicación e inicio opcional, comparación con estado desconocido y divergencia condicional de umbrales. gap_nonempty prueba testigo factible para n≥10; gap_137 caracteriza 70..91 y gap_151 77..100. No equivale a inconsistencia insatisfacible, derogación o nulidad. No interpolar cobertura entre documentos. No se cambió el modelo anterior. 33 teoremas auditados; 16 pruebas Python. Primera compilación requirió simplificación explícita de Votes.minimum y corregir un paso redundante; repetición satisfactoria. Estado F11/F15/F16: modelo comparativo inicial, no detector de vigencia integral.

Siguiente prioridad: cotejar reformas originales RO 610 y RO 142, verificar disposiciones y jurisprudencia posterior y revisar RO 554 (2024) para inventario constitucional. Mantener candidato separado y desconocido donde falte evidencia. Confirmados formales constitucionales: 0; jurídicamente revisados: 0; un candidato documental, no incorporado a resultados publicados. No Codex, no Work, no push. Consultar git log -1.

## 2026-12-10 · GPT + RDC · referéndum 2024, fuentes LOFL y F01 inicial

Base 21e0a84. Cuatro PDF adicionales (RO 508, 554, 610, 142), 14 PDF locales, hashes y páginas en data/manifests/history-2024-2025.json. RO 508/554 y 610 cotejo visual de páginas pertinentes; RO 142 extracción de fuentes y archivo local, visor no disponible. No se verificaron firmas. RO 610 y 142 reforman expresamente art. 9 LOFL, no art. 64; no acreditan cadena integral ni cambian clasificación del candidato previo. RO 610 cláusula de vigencia diferida.

Referendum.lean certifica seis teoremas: aprobación/rechazo por votos válidos, control de incorporación con publicación y anexo verificado, rechazo no incorporable y resultados A-E (tres sí, dos no). Anexos A, B, C contrastados; C separa art. 86, reformas LOGJCC y disposiciones transitorias de aplicación. D identificado (422) y E pendiente de cotejo específico. Inventario piloto research/referendum-2024.json y explicación research/history-2024-2025.md. No reconstrucción completa ni vigencia al corte.

References.lean agrega siete teoremas: clasificación ternaria de rótulo numérico por edición y ámbito, condición necesaria y suficiente de ausencia/presencia, guardas, ejemplos sintéticos y enlace RT20 -> CRE179 en Presidencia, p. 166 línea 16. Evidencia results/reference-pilot.json y prueba de enlace con índice/hash. La presencia no certifica aplicación histórica. F01 inicial, no análisis exhaustivo ni ausencia real certificada. 46 teoremas y 19 pruebas Python. Primer build requirió quitar pasos redundantes de simplificación. Sin Codex, Work, push ni publicaciones. Siguiente: ampliar inventario 2011/2015/2018/2021, reconstruir art. 179, recuperar sentencia 12-25-IN/25 y formalizar versiones/fecha de conocimiento. Cero errores constitucionales certificados; un candidato documental previo.

## Iteracion 2026-12-10 — versiones y decisiones
- 5 PDF adicionales (RO 490, RO 653, RO 377, sentencia 018-18-SIN-CC y 12-25-IN/25); 19 PDF locales en total. Manifest y registro version-events; hash comprobado si hay copia local.
- Versions.lean: cobertura bitemporal documental, conflicto simetrico, clausulas 2015/2021 y alcance de fallo CJ. 57 teoremas esperados; verificar auditoria. Dos pruebas nuevas.
- Sin inferencia de fin de vigencia, fecha de efectos 2018/2025 ni validez de art. 2 CJ. RO 653 y sentencia 018 sin cotejo facsimilar completo; RO 180/auto 8-16-AN/19 pendientes. Cero nuevos errores constitucionales confirmados.
- Proxima unidad: fuente primaria 2018, reconstruccion por disposicion y extraccion de referencias con controles de contexto.

## 2026-12-10 · GPT + RDC · F01 reproducible y dos rutas de cese 2015

Base 8ee3539. Veinte PDF locales con manifiesto; nuevo expediente ESACC que contiene sentencia 11-16-CN/19, imagen p. impresa 7 cotejada. Auto 8-16-IN-19 citado en párr. 31, efecto desde notificación, excepción 2/4 (referéndum RO 180, 14-02-2018). Identificador RO 653 en párr. 28 vs 635 en la cita; discrepancia documental, no error constitucional. Acuerdo MDT-2019-373 RO 102 digitalizado corrobora 02-08-2018; descarga 403 y sin imagen, no hash ni original. Fichas RO 180/181 localizadas, facsímiles y auto original pendientes. Mantener fecha de efectos no certificada en evento previo. Amendments2015.lean añade siete teoremas sobre rutas, límites e incertidumbre; 64 totales, 25 pruebas Python previstas. Sin nuevos errores constitucionales confirmados.

F01: scripts/reference_scan.py reextrae tres fuentes y compara índice; siete ocurrencias, todas con destino listado. Cinco notas de jurisprudencia y dos copias de un enlace RT20→179, clasificadas por revisión de contexto extraído (no revisión humana ni cotejo visual). No publicar texto, no estimar cobertura ni inferir ausencia. Snapshot y revisión separados. tests/test_reference_scan.py y tests/test_review.py. Ver research/history-2018-reference-audit.md. Reproducir con scripts/reference_scan.py --check y suite. Próximo: fuentes originales de 2018 y parser multirenglón con anotaciones explícitas, ampliar F04. Sin push ni publicación. Candidato LOFL sigue abierto.

## 2026-12-10 · GPT + RDC · F04 y ampliación F01

Base 47a9e29. Calendar.lean (8 teoremas) y CalendarSnapshot.lean (2 certificados de 19 tuplas observadas). Calendario gregoriano, año positivo, equivalencia de invalidez, periodicidad bisiesta 400 años; 184800 combinaciones comparadas con datetime y 5 fronteras. 93 ocurrencias de fechas, cero imposibles en muestra restringida; 24 referencias candidatas (22 segmentos marcados como nota, 2 RT20→179 sin marcador), 3 multirrenglón, 12 listas, 4 con numerales. Todos los destinos numéricos presentes en índices; no implica vigencia ni cobertura. Nuevos snapshots y scripts/scan_extended.py, preservados los anteriores. Sin nuevas fuentes descargadas ni hallazgos certificados. 74 teoremas auditados, 29 pruebas Python. Primera compilación requirió correcciones aritméticas y de codificación en certificado, verificadas finalmente. Reproducción con --check. Ver research/calendar-reference-extension.md. Próximo: F05 intervalos y F02/F03 con guardas; fuentes 2018 pendientes. No publicar ni push.
