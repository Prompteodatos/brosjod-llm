# Precisión de los modelos de lenguaje en el cálculo del score BROSJOD

Estudio en dos fases sobre la precisión de seis modelos de lenguaje al calcular el score BROSJOD de bronquiolitis (Hospital Sant Joan de Déu) a partir de 500 viñetas clínicas sintéticas.

**Autor:** Alejandro Suwezda Ponce.
**Prerregistro:** [osf.io/mk745](https://osf.io/mk745) (registrado el 23-12-2026, siguiendo TRIPOD-LLM).

## Diseño

- **Fase 1 (retrospectiva):** ejecutada y analizada del 20 al 22 de diciembre de 2026. Seis modelos × cuatro brazos de prompt sobre las mismas 500 viñetas (12.000 respuestas):
  - **A:** sin la tabla BROSJOD (de memoria).
  - **B:** con la tabla en el prompt.
  - **C:** tabla + desglose forzado por variable.
  - **D:** tabla + suma externa determinista de las subpuntuaciones.
- **Fase 2 (prospectiva, prerregistrada, aún no ejecutada):** brazo E de extracción con cálculo determinista y bloqueo si falta una variable, banco realista nuevo, repeticiones, DeepSeek con razonamiento y tres pediatras expertos que puntúan a ciegas (bloque principal de 150 casos preasignados y extensión opcional hasta 500).

Las viñetas son 100 % sintéticas, sin datos de pacientes: 162 leves, 161 moderadas, 152 graves y 25 no calculables por dato faltante, en español, catalán y mixto. La escala aplicada es la Tabla 9 local (leve 0–5, moderada 6–10, grave 11–16), que difiere de la versión publicada validada (0–6/7–9/≥10); la discrepancia está declarada y analizada en el informe.

## Resultados clave (fase 1)

Aciertos exactos del total sobre 500 casos (los no calculables solo aciertan si se declaran como tales):

| Modelo | A (sin tabla) | B (con tabla) | C (desglose) | D (suma externa) |
|---|---:|---:|---:|---:|
| DeepSeek Flash | 104 | 409 | 409 | 414 |
| Claude Sonnet 5.5 | 155 | 492 | 500 | 488 |
| GPT-6.2 Sol | 83 | 500 | 500 | 500 |
| Gemini 3.5 Flash | 130 | 499 | 497 | 500 |
| Qwen3.7 Plus | 33 | 487 | 488 | 493 |
| Mistral Medium | 66 | 366 | 367 | 355 |

El efecto de dar la tabla (A→B) fue de +60,0 a +90,8 puntos porcentuales, significativo tras corrección de Holm en los seis modelos. Con la tabla casi no hay error aritmético puro; los errores residuales son de extracción de variables. El riesgo principal: varios modelos inventan el total cuando falta un dato en vez de declarar el caso no calculable (Mistral, en 25/25 casos y en todos los brazos).

## Estructura del repositorio

- `data/` — banco de 500 viñetas (`vinetas_500_v8.csv`), diccionario de variables y base de datos completa en Excel.
- `prompts/` — prompts literales de los brazos A–D.
- `scripts/` — generación de viñetas, pilotos, ejecución de los 500 casos y análisis.
- `results/` — respuestas crudas de los seis modelos (`run500_*.jsonl`) y CSV de análisis.
- `docs/` — informe completo (37 págs.) y documento de prerregistro TRIPOD-LLM.

## Cómo reproducir

1. El banco y el patrón oro están en `data/vinetas_500_v8.csv` (ver `data/diccionario_variables.md`).
2. Los prompts exactos están en `prompts/prompts_brazos.md`.
3. `scripts/run500.py` y `scripts/run500_mistral.py` ejecutan los brazos contra las API de cada proveedor (requieren claves propias; ninguna clave forma parte de este repositorio). Guardan las respuestas en JSONL con reanudación.
4. Los scripts `scripts/analisis_*.py`, `scripts/mcnemar_brazos.py`, `scripts/clasificar_errores.py` y `scripts/coste_por_acierto.py` regeneran los CSV de `results/` a partir de las respuestas.

## Participación de Muse

Muse (Meta) participó como asistente en el diseño, la ejecución y el análisis del estudio. Su participación se declara por separado de la autoría: el autor del estudio es Alejandro Suwezda Ponce.

## Licencia

- Código (`scripts/`): licencia MIT (ver `LICENSE`).
- Datos, prompts, resultados e informe: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
