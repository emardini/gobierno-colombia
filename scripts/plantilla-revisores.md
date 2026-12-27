<!--
Plantilla de la versión para revisores. scripts/build-completo.py la convierte en
version-revisores.md, .html y .pdf en cada publicación.

  {{incluir ARCHIVO | TÍTULO}}  copia de docs/ el apartado cuyo título empieza por TÍTULO.
  {{incluir ARCHIVO}}           copia el archivo entero, sin su título.
  {{indice}}                    arma el índice del plan desde _sidebar.md y el resumen.

Las cifras viven en docs/, nunca aquí. Si alguien cambia un título citado, la
generación falla y dice cuál es, para no publicar una versión incompleta.
-->

Esta versión reúne lo que hace falta para juzgar el plan: la tesis, las cuentas, la ruta política y los riesgos. Los textos salen, sin cambios, de las secciones del plan completo, y cada uno dice de dónde viene. Al final hay un índice con enlace a todas las secciones. Lo que no aparece aquí puede estar allá: conviene mirar el índice antes de concluir que falta.

La etiqueta de capa ayuda a dirigir la crítica. El **núcleo** es la tesis del autor. La **ejecución** (cifras, normas, plazos) está abierta a corrección con evidencia. En lo **mixto**, el principio es del núcleo y los parámetros son de ejecución.

## 1. La tesis

{{incluir docs/resumen-ejecutivo.md | La tesis en breve}}

{{incluir docs/resumen-ejecutivo.md | La columna vertebral}}

{{incluir docs/05-columna-vertebral.md | 3.11}}

## 2. Las cuentas

{{incluir docs/transversal/cuadro-fiscal.md | Punto de partida}}

{{incluir docs/transversal/cuadro-fiscal.md | Escenario base}}

{{incluir docs/transversal/cuadro-fiscal.md | A cada compromiso}}

{{incluir docs/transversal/cuadro-fiscal.md | Senda de déficit}}

{{incluir docs/transversal/cuadro-fiscal.md | Señales de freno}}

{{incluir docs/transversal/reforma-tributaria.md | Cuánto suma}}

{{incluir docs/resumen-ejecutivo.md | Empleo primero}}

## 3. La ruta política

{{incluir docs/transversal/economia-politica-transicion.md | El camino estrecho}}

{{incluir docs/resumen-ejecutivo.md | Viabilidad jurídica}}

## 4. Los riesgos

{{incluir docs/cierre/riesgos-limites.md}}

## 5. Preguntas frecuentes de revisores

{{incluir docs/preguntas-de-revisores.md}}

## 6. Todo el plan, sección por sección

{{indice}}
