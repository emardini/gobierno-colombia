> **EJECUCIÓN, abierto a corrección con evidencia.** Cifras, vías jurídicas, plazos y detalles de diseño se discuten vía *issues* y *pull requests*; ver [CONTRIBUTING](../../CONTRIBUTING.md).

# ANEXO B: Datos y prueba del índice de nodos

Este anexo respalda los criterios para escoger nodos de la [Columna vertebral](../05-columna-vertebral.md) (3.3.1). No escoge ningún municipio.

## Qué datos hay y cuáles faltan

El índice solo puede usar lo que existe por municipio, y hoy hay huecos serios.

| Señal | Qué hay por municipio | Qué falta |
|---|---|---|
| Homicidios y extorsión denunciada | Casos con fecha hasta noviembre de 2026 ([homicidio](https://www.datos.gov.co/resource/m8fd-ahd9.json), [extorsión](https://www.datos.gov.co/resource/q2ib-t9am.json)) | El 76,8% de la extorsión no se denuncia, y la [encuesta del DANE](https://www.dane.gov.co/files/operaciones/ECSC/bol-ECSC-2024.pdf) solo publica 13 ciudades |
| Confinamiento y desplazamiento | [Registro de la Unidad para las Víctimas](https://www.datos.gov.co/resource/9qih-4vkc.json), con cortes casi mensuales hasta septiembre de 2026 | Depende de que la víctima declare, así que llega tarde e incompleto |
| Control armado | Alertas e informes de la Defensoría, en texto | Una tabla por municipio, con fecha. Es el dato más importante y no se encontró |
| Libertad para hacer campaña | [Mapa de la MOE](https://moe.org.co/wp-content/uploads/2026/02/Mapa-de-riesgo-electoral-2026-Resumen-ejecutivo-MOE-1.pdf) y alerta electoral de la Defensoría | Medición entre elecciones |
| Reclutamiento | [Base de Memoria Histórica](https://www.datos.gov.co/resource/hzd2-7ea7.json), con 22 casos de 2025 | La Defensoría contó [257 ese año](https://www.elespectador.com/judicial/defensoria-reporto-257-casos-de-reclutamiento-de-menores-por-grupos-armados-durante-2025/), pero solo se halló el detalle por departamento |
| Riesgo combinado | [Índice de Riesgo de Victimización](https://datospaz.unidadvictimas.gov.co/wp-content/uploads/2026/01/Informe-IRV-2025VF_0020_REP_0_NA_31_12_2025_F6-1.pdf), anual | El de 2025 usa datos de 2024 |
| Pobreza | [Medida censal de 2018](https://www.dane.gov.co/files/investigaciones/condiciones_vida/pobreza/2018/informacion-censal/nota-metodologia-censal-pobreza-municipal-2018.pdf) | No se actualiza cada año. La Encuesta de Calidad de Vida, que citaba el plan, solo llega a departamento |
| Empleo formal | El DANE ya cruzó la PILA por municipio en la medida de 2018 | No se halló una publicación municipal periódica, y sin ella no se puede verificar el activador de 200 empleos |

La primera tarea es pedirle a la Defensoría la tabla de control armado y al DANE la de empleo formal. En los finalistas se aplica además una encuesta corta y anónima sobre extorsión y confianza, hecha por un tercero, con la misma herramienta del índice de confianza territorial (Columna vertebral, 3.9).

## Ejercicio de prueba con diez municipios

Se probó el paso 1 con diez municipios que el plan menciona o que ayudan a contrastar. **No es una selección.** Compara los 18 meses de junio de 2025 a noviembre de 2026 con los 18 anteriores.

| Municipio | Homicidios | Extorsiones denunciadas, últimos 18 meses | Otras señales halladas | Seguridad con la regla anterior | Paso 1 |
|---|---|---|---|---|---|
| Montelíbano | 39 a 13 (−67%) | 11 | Control de un grupo según la Defensoría; riesgo de victimización medio alto | El mejor | Rojo |
| Tierralta | 13 a 13 | 8 | Control de un grupo según la Defensoría; MOE extremo | Sin caída | Rojo |
| Tumaco | 78 a 62 (−21%) | 52 | MOE extremo; riesgo de victimización alto | Favorable | Rojo |
| Aguachica | 69 a 49 (−29%) | 34 | Ninguna concluyente | Favorable | Por verificar |
| Montería | 90 a 70 (−22%) | 67 | Fuera del nivel extremo de la MOE | Favorable | Por verificar |
| Valencia | 2 a 2 | 0 | Muy pocos casos; vecino de Tierralta | Sin caída | Por verificar |
| Valledupar | 179 a 175 (−2%) | 305 | MOE extremo; riesgo de victimización medio | Sin caída | Amarillo |
| Florencia | 32 a 59 (+84%) | 119 | MOE extremo | Desfavorable | Rojo |
| San José del Guaviare | 30 a 83 (+177%) | 51 | MOE extremo; riesgo de victimización alto | Desfavorable | Rojo |
| Tibú | 119 a 179 (+50%) | 35 | MOE extremo; riesgo de victimización alto | Desfavorable | Rojo |

El caso que importa es Montelíbano. Con la regla anterior tenía la mejor nota en seguridad, y la Defensoría lo ubica en [un "entorno de control hegemónico"](https://alertasstg.blob.core.windows.net/informes/280.pdf) del Clan del Golfo (EGC), igual que a Tierralta. En los dos casi nadie denuncia extorsión, y por eso sumar ese dato sin la regla del silencio habría empeorado el índice.

El ejercicio tiene límites. Las cifras de 2026 son preliminares. Las fuentes se pisan entre sí, porque el índice de victimización ya usa alertas de la Defensoría. "Por verificar" significa que no se encontró una señal suficiente, no que el municipio esté bien. Y el paso 2 no se probó, porque faltan pobreza y empleo actualizados por municipio. Los umbrales (20%, nueve finalistas, tres puntos, diez puntos) son propuesta y deben ensayarse con todo el país antes de usarlos.

## Cuánto cambian los homicidios por azar

El ejercicio que cita la Columna vertebral (3.6) usa los [homicidios de la Policía](https://www.datos.gov.co/resource/m8fd-ahd9.json) en Córdoba y Meta. Compara 2025 y 2026 con 2023 y 2024; como 2026 llega hasta noviembre, se llevó a doce meses. Quedaron por fuera Montería y Villavicencio, y los municipios con menos de cinco homicidios en los dos primeros años. Son 40.

En 40.000 sorteos se tomaron tres municipios y se comparó su cambio con el de los demás de su departamento. Nueve de cada diez resultados cayeron entre 42% menos y 63% más. En la mitad de los casos la diferencia pasó de 20%, y en 13% los tres bajaron 30% o más. Con los 23 municipios que tenían diez homicidios o más, las cifras son 45% y 7%.

Es una ilustración con dos departamentos y no un cálculo formal de precisión. Un nodo puede tener más de un municipio, y eso reduciría algo el azar.
