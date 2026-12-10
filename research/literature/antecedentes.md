# Antecedentes y decisiones para V1

Revisión dirigida del 10 de diciembre de 2026. Se consultaron las publicaciones, los índices y la documentación indicados. Las cantidades de Lexifina son declaraciones de sus autores. En esta revisión no se ejecutaron sus herramientas, se importaron sus datos al modelo ni se reprodujeron sus tasas de acierto.

## Lexifina

En [Formally detecting logical errors in US law](https://lexifina.com/blog/logical-errors-in-us-law) (Alan Yahya, 5 de diciembre de 2026), el autor describe la extracción de secciones y remisiones desde XML oficial y una segunda capa de reglas tipadas que conserva el texto de respaldo. Distingue pruebas estructurales en Lean, búsqueda mecánica, constancias oficiales y lectura contrastada. La cifra de 2.365 casos seleccionados por lectura tiene un alcance distinto del recuento de fallos estructurales. Sumar las cifras sin reconciliar sus unidades y solapamientos induciría a error.

Para F01, una prueba de ausencia en un índice requiere una justificación documental adicional para trasladar la conclusión al corpus. Para F17, el ejemplo de H.R. 930 sugiere aplicar las reformas a una copia y comparar los resultados antes y después. El informe debe separar candidatos introducidos, persistentes y resueltos, incluidas las remisiones entrantes desde artículos intactos. Una enmienda que no se pueda aplicar de forma inequívoca deja el escenario sin resolver.

En [Formalizing all US case law in Lean](https://lexifina.com/blog/formalizing-all-us-case-law-in-lean) (Yahya, 13 de noviembre de 2026), la unidad relevante es la regla extraída de una decisión. El autor documenta cambios parciales de precedente, localización de citas y comprobaciones de autoridad. Describe mutaciones de reglas, entradas malformadas y evaluación frente a listas externas. Para F14 interesa registrar el párrafo, el emisor del razonamiento, la cuestión decidida, el alcance material y los efectos temporales. Una coincidencia textual puede pertenecer a un voto separado o a una alegación. La fuerza vinculante exige fundamentación ecuatoriana propia. Una prueba sobre la presencia literal de una frase deja abierta su interpretación.

### Comprobación del catálogo

- [global-law, revisión 9c04f30](https://github.com/lexifina/global-law/tree/9c04f30ed462fb803f9e31442590f72973124437) organiza los corpus por submódulos. El [README](https://github.com/lexifina/global-law/blob/9c04f30ed462fb803f9e31442590f72973124437/README.md) ordena las versiones por el campo `In-force` y distingue CC0 para el repositorio principal de las condiciones propias de cada corpus.
- El [manifiesto global](https://raw.githubusercontent.com/lexifina/global-law/9c04f30ed462fb803f9e31442590f72973124437/manifest.json) declara para la legislación ecuatoriana ocho cuerpos y 85 versiones fechadas, con comprobación del 1 de noviembre de 2026. También advierte que falta una regla para reconocer sus citas. La mera presencia de un submódulo de jurisprudencia no acredita su cobertura.
- El [README ecuatoriano, revisión ba00979](https://github.com/lexifina/ecuador-law/blob/ba0097918c82dfa55791f532de4d802a141847ac/README.md) declara ocho cuerpos y 92 versiones en conjunto. Las dos revisiones corresponden a las cabeceras de cada repositorio consultadas por separado. No se comprobó que el submódulo global apunte a esa cabecera. La diferencia puede reflejar cortes distintos y no acredita siete reformas constitucionales. Las condiciones declaradas para las contribuciones de Lexifina tampoco resuelven los derechos sobre cada documento.
- En el [índice de actos](https://raw.githubusercontent.com/lexifina/ecuador-law/ba0097918c82dfa55791f532de4d802a141847ac/data/laws.csv), la fila `constitucion-2008` proporciona una pista para localizar el [ejemplar alojado en la Corte Constitucional](https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDZmMTE3NmQtMGMxNC00OTNmLWFhZGYtMjQ0ZmQ0OWQ1OTVmLnBkZiJ9). Antes de usar una fila como evidencia hay que contrastar el ejemplar, edición, páginas, acto, texto y fecha de efectos. Conviene comparar el día anterior y el de cada cambio, conservando las fechas desconocidas.

## Selección de literatura y estándares

Las decisiones de la última columna son propuestas de diseño para este proyecto. Su implementación y validación se registran aparte.

| Referencia | Pregunta | Decisión para V1 |
| --- | --- | --- |
| [OASIS, Akoma Ntoso](https://groups.oasis-open.org/communities/tc-community-home2?CommunityKey=3425f20f-b704-4076-9fab-018dc7d3efbe) y [LegalRuleML 1.0](https://www.oasis-open.org/standard/legalruleml-core-specification-version-1-0-oasis-standard/) | ¿Cómo intercambiar estructura documental y reglas? | Separar identificador de disposición, versión y ubicación física de la regla interpretada. Aplazar la exportación XML hasta definir un consumidor y pruebas de ida y vuelta. |
| [Deontic Logic, Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/logic-deontic/) y [Makinson y van der Torre, Input/Output Logics (2000)](https://research.vu.nl/en/publications/input-output-logics/) | ¿Qué consecuencias normativas se activan ante ciertos hechos? | En F08 exigir un contexto realizable común con sujeto, acción, tiempo y excepciones explícitos. Mantener separadas obligación, permiso y realización efectiva de la acción. |
| [Governatori y Rotolo, Changing Legal Systems](https://cris.unibo.it/handle/11585/85304) | ¿Cómo representar cambios normativos y excepciones temporales? | En F02 y F03 distinguir vigencia y efectos de derogación o anulación. Registrar una prioridad entre reglas solo con respaldo identificable. Evaluar lógica derrotable cuando los intervalos simples sean insuficientes. |
| [Merigoux, Chataing y Protzenko, Catala (2021)](https://arxiv.org/abs/2103.03198) | ¿Qué fragmentos de una ley se vuelven ejecutables? | Para F16 comenzar con cómputos discretos y documentar las alternativas de redondeo y denominador. Reutilizar la idea de reglas ejecutables con excepciones sin incorporar un segundo lenguaje de producción. |
| [De Moura y Bjørner, Z3 (2008)](https://www.microsoft.com/en-us/research/publication/z3-an-efficient-smt-solver/) | ¿Cómo buscar testigos aritméticos? | Para F13 y F16 empezar por enumeración acotada. Si crece el espacio, usar SMT para proponer testigos y comprobarlos en Lean. Agotar un rango solo prueba una propiedad de ese rango. |
| [Holzenberger, Blair-Stanek y Van Durme, SARA (2020)](https://arxiv.org/abs/2005.05257) | ¿Cómo evaluar el paso del texto al razonamiento? | Separar las métricas de extracción y las de inferencia sobre anotaciones controladas. Si se añade procesamiento neuronal, exigir citas localizables y contrastar contra una línea base determinista. El estudio compara métodos de lectura con Prolog y no valida una solución híbrida para Ecuador. |
| [Hoekstra y Breuker, Commonsense Causal Explanation in a Legal Domain (2007)](https://link.springer.com/article/10.1007/s10506-007-9033-5) | ¿Cuánta ontología se necesita? | Empezar con tipos explícitos de persona, rol, autoridad, acto y evidencia. Añadir relaciones causales únicamente ante una consulta verificable que las necesite. |

## Pruebas adversariales propuestas

1. Retirar de la extracción una página que contiene el destino de una remisión. La cobertura incompleta debe impedir una conclusión de inexistencia jurídica.
2. Conservar el artículo citado y sustituir un solo numeral. La prueba de existencia del artículo debe quedar separada de la del numeral.
3. Repetir una frase de abandono de precedente dentro de una cita de parte y de un voto separado. La reproducción literal por sí sola no acredita la postura de la mayoría.
4. Simular dos deberes incompatibles con antecedentes mutuamente excluyentes. Exigir un testigo de activación simultánea evita certificar un conflicto vacío.

Estos casos son diseños sintéticos pendientes de ejecución. Esta revisión inicial deja abierta la comparación sistemática de semánticas temporales, las técnicas de demostración automatizada y la evaluación de sistemas neurosimbólicos en español jurídico.
