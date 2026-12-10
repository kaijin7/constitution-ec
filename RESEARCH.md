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

