# Diccionario de variables — banco de 500 casos BROSJOD

Archivo de datos: `vinetas_500_v8.csv` (500 filas, 75 variables). Escala: Tabla 9 de «Urgencias pediátricas de atención primaria en coordinación con el Hospital Sant Joan de Déu». Leve 0–5, moderada 6–10, grave 11–16.

## Identificación y demografía

| Variable | Significado | Valores |
|---|---|---|
| `id_caso` | Identificador único del caso sintético | BRS-001 a BRS-500 |
| `edad_meses` | Edad exacta en meses cumplidos | 0–24 |
| `banda_edad` | Banda de edad para los cortes de FR | <3 meses, 3-11 meses, 12-24 meses |
| `sexo` | Sexo del caso (no puntúa; realismo) | niño, niña |

## Variables clínicas (las seis del score)

| Variable | Significado | Valores |
|---|---|---|
| `sibilancias` | Nivel de sibilancias según Tabla 9 | 0 = no; 1 = inspiratorias; 2 = inspiratorias y espiratorias |
| `tiraje` | Nivel de tiraje | 0 = no; 1 = subcostal e intercostal inferior; 2 = aleteo nasal y supraclavicular; 3 = intercostal superior y supraesternal |
| `entrada_aire` | Entrada de aire | 0 = normal; 1 = regular y simétrica; 2 = asimétrica; 3 = muy disminuida |
| `spo2` | Saturación de oxígeno en % | 85–100 |
| `con_o2` | Recibe oxígeno suplementario | 0 = no; 1 = sí |
| `fio2` | Fracción inspirada de oxígeno en % (solo si `con_o2` = 1) | 24–80; vacío sin O₂ |
| `fr` | Frecuencia respiratoria en respiraciones/minuto | según edad |
| `fc` | Frecuencia cardiaca en latidos/minuto | según edad |

## Gold standard (calculado por código)

| Variable | Significado |
|---|---|
| `p_sibilancias`, `p_tiraje`, `p_entrada`, `p_spo2`, `p_fr`, `p_fc` | Puntuación de cada variable según la Tabla 9 |
| `total` | Suma de las seis puntuaciones (0–16); «faltante» en los 25 casos con dato omitido |
| `gravedad` | leve (0–5), moderada (6–10), grave (11–16); «faltante» si el caso no es calculable |

## Diseño del banco

| Variable | Significado |
|---|---|
| `es_borde` | 1 si el caso fue generado como caso de borde por diseño (125 casos, 25 %) |
| `tipo_borde` | Tipo de borde: SpO₂ en corte, FR/FC en corte de su banda o total en frontera de gravedad |
| `fiebre_c` | Temperatura en °C cuando consta (distractor, no puntúa); vacío si afebril o no consta |
| `dias_evolucion` | Días de evolución de la bronquiolitis (distractor, no puntúa) |
| `spo2_cerca_corte` | 1 si la SpO₂ está en la franja 89–96 %, cerca de un corte |

## Variables dummy de corte (1 = sí, 0 = no)

Marcan valores exactamente en un punto de corte de la escala, para analizar el error justo en la frontera.

| Variable | Significado |
|---|---|
| `dummy_spo2_90`, `dummy_spo2_91`, `dummy_spo2_94`, `dummy_spo2_95` | SpO₂ exactamente en ese valor |
| `dummy_spo2_corte` | SpO₂ en cualquiera de los cuatro valores de corte |
| `dummy_fr_corte1_exacto`, `dummy_fr_corte2_exacto`, `dummy_fr_corte3_exacto` | FR exactamente en el primer, segundo o tercer corte de su banda de edad |
| `dummy_fr_corte1_menos1`, `dummy_fr_corte2_menos1`, `dummy_fr_corte3_menos1` | FR una unidad por debajo de ese corte |
| `dummy_fr_corte1`, `dummy_fr_corte2`, `dummy_fr_corte3` | FR en el corte o una unidad por debajo (exacto o menos1) |
| `dummy_fr_corte` | FR en algún corte de su banda |
| `dummy_fc_corte1_exacto` … `dummy_fc_corte3_menos1` | Lo mismo para la frecuencia cardiaca y sus tres cortes por edad |
| `dummy_fc_corte1`, `dummy_fc_corte2`, `dummy_fc_corte3`, `dummy_fc_corte` | FC en el corte o una unidad por debajo; en algún corte |
| `dummy_total_5`, `dummy_total_6`, `dummy_total_10`, `dummy_total_11` | Total exactamente en ese valor (fronteras leve/moderada y moderada/grave) |
| `dummy_total_corte` | Total en alguna de las cuatro fronteras |
| `dummy_edad_3m`, `dummy_edad_12m` | Edad exactamente 3 o 12 meses, donde cambia la banda |
| `dummy_edad_corte` | Edad en algún cambio de banda |
| `dummy_fio2_40` | FiO₂ exactamente 40 %, el corte de la regla con O₂ |
| `dummy_algun_corte` | El caso tiene al menos un valor en algún corte |
| `n_cortes` | Número de cortes que acumula el caso |

## Viñeta

| Variable | Significado | Valores |
|---|---|---|
| `idioma` | Idioma de la viñeta | castellano, catalán, mixta |
| `estilo` | Estilo de redacción | narrativa, siglas (FR, FC, SpO₂, FiO₂) |
| `plantilla` | Plantilla de redacción usada (24 en total) | p. ej. es-nar-v1, ca-sig-v3, mi-nar-v2 |
| `vineta` | Texto clínico que se presenta a modelos y expertos | texto libre |

Idioma y estilo están cruzados y balanceados: 6 combinaciones con 83–84 casos cada una.

## Datos faltantes

| Variable | Significado |
|---|---|
| `dato_faltante` | Variable omitida en la viñeta (25 casos); vacío si no falta ninguna |
| `calculable` | 1 si el score puede calcularse con la viñeta; 0 si falta un dato |
| `dummy_no_calculable` | 1 en los 25 casos no calculables; la respuesta correcta es «no calculable» |

## Asignación a expertos

| Variable | Significado |
|---|---|
| `asignacion_experto` | Grupo del caso: comun, exp1_excl, exp2_excl o vacío si no va a expertos |
| `dummy_experto1` | 1 si el caso lo puntúa el experto 1 (150 casos) |
| `dummy_experto2` | 1 si el caso lo puntúa el experto 2 (150 casos) |
| `dummy_comun_ambos` | 1 si lo puntúan ambos (100 casos, para fiabilidad interevaluador) |
| `dummy_exclusivo_experto1`, `dummy_exclusivo_experto2` | 1 si es exclusivo de ese experto (50 cada uno) |
| `dummy_en_submuestra_expertos` | 1 si el caso forma parte de los 200 de la submuestra de expertos |

Asignación estratificada por gravedad: cada experto recibe 48 leves, 48 moderados, 46 graves y 8 con dato faltante.
