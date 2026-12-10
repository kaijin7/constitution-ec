# DVNS Law · revisión y réplica acotada

[Repositorio fijado](https://github.com/dg996/dvns-law/tree/14ce7ca3ed15100558aa08bd305fc2b5774129d6) y [estudio](https://dovevannoinostrisoldi.com/studi/dvns-law). Corte declarado por los autores, 8 de diciembre de 2026. La lectura del README, METODO, RIPRODURRE, FONTI y del inventario de risultati permitió contrastar el recuento del JSON. Son 1.658 registros, 1.054 marcados como ciertos y 604 como probables. Los bloques son estatal vigente 781, histórico 302 y regional 575. Estas etiquetas son de los autores. No se trasladan a Ecuador.

En Model.lean se distinguen casos no verificables, anexos, derogaciones y numeración. Storico.lean consulta la fecha y separa un enlace que ya nace roto de uno afectado más tarde. Testo.lean comprueba calendario, repeticiones y vencimientos. El diseño usa sentinelas numéricos que conviene reemplazar por estados explícitos de conocimiento en V1. En scripts se revisaron la extracción XML, la resolución y el patrón de generación de Reperti mediante decide +kernel. El generador necesita artefactos previos y decisiones documentales ausentes del repositorio. No se puede reconstruir toda la investigación solo compilando sus certificados.

La muestra de campione consta de dos conjuntos de 200 apartados destinados a doble lectura. No se replicó su estimación. La CI limita paralelismo, examina cadenas prohibidas y audita dependencias del entorno compilado. Se adoptaron fijación de versiones, separación de datos y verificación en el kernel. Para Ecuador se eligió además una demostración general lineal de comparación posicional, evitando materializar todas las comparaciones entre pares de cadenas.

## Ejecución del 10 de diciembre de 2026

Se compilaron los módulos Model, Storico, Testo y los módulos de casos Testo, Regioni y Abrogati. Durante el intento completo con un hilo se detuvo manualmente Reperti.Numerazione por presión de memoria. El objetivo global terminó con error. Se aisló una muestra de las cuatro familias de archivos mediante [scripts/dvns.py](../scripts/dvns.py).

| Pruebas originales | Clase | Resultado de #print axioms |
| --- | --- | --- |
| S00001, R00065, E00001 | Temporal, regional, estatal | Sin axiomas |
| E00773, D001 | Plazo, calendario | Sin axiomas |
| E00801, RR019 | Palabra y par de palabras repetidos | propext, Classical.choice, Quot.sound |

Siete de siete compilaron. La selección fue intencional. No estima precisión jurídica. El código del proyecto italiano se ofrece bajo MIT y los datos bajo CC BY 4.0. Se mantiene el clon aparte y no se incorporan textos ni certificados italianos a los resultados ecuatorianos. La revisión de scripts y licencias es dirigida y aún no constituye auditoría exhaustiva de todas las fuentes regionales.
