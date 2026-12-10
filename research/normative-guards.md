# F08/F09 y diferencial F17 — núcleo semántico acotado

## Modelo

Normative.lean separa equivalencia de alcance (same/different/unknown), revisión de excepciones y posible conflicto. El candidato exige alineación, exclusión de excepciones y choque de las restricciones. Si la equivalencia es desconocida no se emite candidato; si hay una excepción aplicable se conserva exceptionProtected. noFlag significa solamente que este detector no encontró ese patrón, no ausencia de conflicto jurídico.

F08 interpreta obligación/prohibición como restricciones duras sobre una acción booleana idéntica. Prueba bicondicional de insatisfacibilidad del par. Una autorización se representa sin restricción dura; no se modelan permisos fuertes, derrotabilidad, violaciones reparables ni sistemas deónticos completos. No se deriva identidad de acciones, sujetos, intervalos, contexto o excepciones automáticamente.

F09 distingue titularidad exclusiva, concurrente, delegada, subsidiaria y excepcional. Detecta únicamente titulares distintos de la misma función exclusiva en el mismo ámbito, tras excluir excepciones. No confunde titularidad con gestión, ni identifica personas jurídicas a partir de nombres. Las otras categorías no activan este patrón, sin afirmar compatibilidad general. Art. 226, en Presidencia p.86, limita el ejercicio de potestades a las atribuidas y exige coordinación: ausencia de una atribución en un corpus incompleto no implica falta de competencia.

NormativeImpact.lean extiende F17 a estados de candidato: introduced, removed, stable, unknown. Los cuatro bicondicionales distinguen cambio de alerta de cambio de legalidad. stable significa estabilidad del indicador de candidato, no igualdad semántica. unknown si falta cualquiera de los dos estados. Casos de reforma son sintéticos.

## Controles de evidencia

Se inspeccionaron extracciones locales de Presidencia pp.94,96,97 (manifiesto cre.json; no nuevo cotejo facsimilar ni reconstrucción de vigencia). Art. 260 reconoce concurrencia de gestión y colaboración incluso en competencias exclusivas; art. 265 atribuye administración concurrente del registro de propiedad. Art. 261.6 y art. 264.7 distinguen políticas centrales de educación/salud y planificación, construcción y mantenimiento municipal de infraestructura/equipamientos. Las notas de reforma de 2015 e inconstitucionalidad posterior no se convierten en regla de vigencia automática. Se registran tres escenarios de control en results/normative-controls.json, no casos certificados ni nuevas inconsistencias. La distinción textual de funciones no excluye solapamiento en expedientes específicos. La comparabilidad debe verificarse de nuevo para cada aplicación.

Tests: 81 casos F08 y 900 F09 en tablas finitas Python independientes de ejecución Lean, tres controles documentales. Las pruebas no certifican la interpretación jurídica. Primer build falló por palabra reservada protected y se corrigió a exceptionProtected. No se agregaron fuentes PDF ni se publicó información. Próximo: F10 bloqueo por dependencias estrictas, F12 cobertura de normas complementarias, y fuentes históricas pendientes.
