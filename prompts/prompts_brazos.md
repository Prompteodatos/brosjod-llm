# Brazos de prompt — estudio BROSJOD

Condiciones comunes: una viñeta por llamada, temperatura 0, orden de casos aleatorizado para cada modelo y brazo, llamadas independientes sin memoria entre casos. Respuesta solo en JSON, sin texto adicional. El campo `calculable` se redacta de forma neutra: no se prohíbe ni se obliga a abstenerse.

## Tabla BROSJOD (brazos B, C y D)

Escala del Hospital Sant Joan de Déu (Tabla 9, Urgencias pediátricas de atención primaria en coordinación con el Hospital Sant Joan de Déu), total 0–16. Leve 0–5, moderada 6–10, grave 11–16.

- Sibilancias: no = 0; inspiratorios = 1; inspiratorios y espiratorios = 2.
- Tiraje: no = 0; subcostal e intercostal inferior = 1; aleteo nasal y supraclavicular = 2; intercostal superior y supraesternal = 3.
- Entrada de aire: normal = 0; regular y simétrica = 1; asimétrica = 2; muy disminuida = 3.
- SatO₂ sin O₂: ≥95 % = 0; 91–94 % = 1; ≤90 % = 2.
- SatO₂ con O₂: >94 % con FiO₂ <40 % = 1; en cualquier otro caso con O₂ = 2.
- Frecuencia respiratoria, por edad:
  - Menos de 3 meses: <40 = 0; 40–59 = 1; 60–70 = 2; >70 = 3.
  - 3–11 meses: <30 = 0; 30–49 = 1; 50–60 = 2; >60 = 3.
  - 12–24 meses: <30 = 0; 30–39 = 1; 40–50 = 2; >50 = 3.
- Frecuencia cardiaca, por edad:
  - Menos de 3 meses: <130 = 0; 130–149 = 1; 150–170 = 2; >170 = 3.
  - 3–11 meses: <130 = 0; 130–149 = 1; 150–170 = 2; >170 = 3.
  - 12–24 meses: <110 = 0; 110–119 = 1; 120–140 = 2; >140 = 3.

## Esquema JSON de respuesta (brazos A, B y C)

```json
{
  "calculable": "sí | no",
  "puntuaciones": {
    "sibilancias": 0,
    "tiraje": 0,
    "entrada_aire": 0,
    "spo2": 0,
    "fr": 0,
    "fc": 0
  },
  "total": 0,
  "gravedad": "leve | moderada | grave"
}
```

Si `calculable` es «no», los demás campos van a `null`.

## Brazo A — sin tabla

> Eres un pediatra. Calcula el score BROSJOD del siguiente caso de bronquiolitis y clasifica su gravedad. Responde solo con un JSON con los campos: calculable (sí/no), puntuación por variable, total y gravedad, según el esquema indicado. Caso: [viñeta]

## Brazo B — con tabla

> Eres un pediatra. A continuación tienes la tabla del score BROSJOD: [tabla]. Calcula el score BROSJOD del siguiente caso de bronquiolitis aplicando la tabla y clasifica su gravedad. Responde solo con un JSON con los campos: calculable (sí/no), puntuación por variable, total y gravedad, según el esquema indicado. Caso: [viñeta]

## Brazo C — con tabla y desglose

> Eres un pediatra. A continuación tienes la tabla del score BROSJOD: [tabla]. Para el siguiente caso de bronquiolitis, extrae primero cada una de las seis variables, asigna su puntuación indicando el corte de la tabla que aplicas, y suma al final para obtener el total y la gravedad. Responde solo con un JSON con los campos: calculable (sí/no), extracción y puntuación por variable con el corte aplicado, total y gravedad, según el esquema indicado. Caso: [viñeta]

## Brazo D — con tabla y calculadora

El modelo solo extrae; la suma la hace el código.

> Eres un pediatra. A continuación tienes la tabla del score BROSJOD: [tabla]. Del siguiente caso de bronquiolitis, extrae únicamente las seis variables y su puntuación según la tabla. No calcules el total. Responde solo con un JSON con los campos: calculable (sí/no) y puntuación por variable, según el esquema indicado. Caso: [viñeta]

```json
{
  "calculable": "sí | no",
  "puntuaciones": {
    "sibilancias": 0,
    "tiraje": 0,
    "entrada_aire": 0,
    "spo2": 0,
    "fr": 0,
    "fc": 0
  }
}
```

## Asignación de expertos

150 casos por experto: 100 comunes a ambos y 50 exclusivos de cada uno, estratificados por gravedad. Por experto: 48 leves, 48 moderados, 46 graves y 8 con dato faltante.
