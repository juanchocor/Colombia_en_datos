# ICETEX: acceso a la educación, endeudamiento y movilidad social

**Proyecto:** Colombia en Datos
**Tipo:** investigación estadística y socioeconómica
**Periodo inicial:** 2015–2026, sujeto a cobertura
**Estado:** exploración y auditoría de datos

## Contexto y propósito

El Instituto Colombiano de Crédito Educativo y Estudios Técnicos en el Exterior (ICETEX) financia parte del acceso a la educación superior en Colombia. Esta investigación estudiará, hasta donde lo permitan los datos, el acceso, la permanencia, la graduación, la inserción laboral y las obligaciones financieras de sus beneficiarios. Busca aportar evidencia al debate público y documentar vacíos de información. También podrá servir como insumo técnico para Hormiga Arriera, organización que adelanta acciones judiciales relacionadas con el ICETEX.

Este proyecto no constituye un concepto jurídico ni una pericia judicial, y no busca establecer responsabilidades legales. Presentará una lectura independiente de la información disponible.

## Pregunta central

**¿En qué medida el sistema de financiación del ICETEX facilita el acceso a la educación superior y contribuye a generar oportunidades de movilidad social para sus beneficiarios?**

Se investigarán seis dimensiones: acceso y cobertura; permanencia y graduación; endeudamiento y condiciones financieras; empleabilidad e ingresos; cartera, morosidad y capacidad de pago; y funcionamiento institucional y uso de recursos públicos.

## Preguntas de investigación

### Acceso y cobertura
- ¿Cuántos créditos se otorgan y cuántas personas beneficiarias pueden identificarse?
- ¿Cómo evoluciona el número de nuevos beneficiarios entre 2015 y 2026, según los años publicados?
- ¿Qué departamentos concentran más créditos o beneficiarios?
- ¿Qué diferencias aparecen por condiciones socioeconómicas, institución y programa?
- ¿Qué proporción de solicitudes se aprueba, si existen datos comparables?

**Pregunta de análisis:** ¿La financiación llega a poblaciones que enfrentan mayores barreras económicas para ingresar a la educación superior?

### Permanencia y graduación
- ¿Qué proporción de beneficiarios termina sus estudios, si es posible seguir cohortes?
- ¿Qué diferencias hay por tipo de institución, programa o condición socioeconómica?
- ¿Cuántos estudiantes interrumpen o suspenden la financiación?

**Pregunta de análisis:** ¿El acceso a financiación se asocia con la posibilidad de completar los estudios?

### Endeudamiento y condiciones financieras
- ¿Cuál es el monto de los créditos y el saldo de las obligaciones por fuente y periodo?
- ¿Cómo cambian tasas, modalidades, subsidios y componentes de capital e intereses?
- ¿Qué relación puede establecerse entre capital financiado, pagos y saldo?

**Pregunta de análisis:** ¿Qué costo económico asume el estudiante al financiar su educación mediante el ICETEX?

### Empleabilidad e ingresos
- ¿Qué proporción de graduados aparece vinculada al empleo formal?
- ¿Qué ingresos se observan por programa o región?
- ¿Cómo se relacionan los ingresos observados con las obligaciones?

**Pregunta de análisis:** ¿Los ingresos posteriores a la graduación permiten asumir razonablemente las obligaciones adquiridas?

### Cartera, morosidad y capacidad de pago
- ¿Cuántos créditos están al día y cuántos presentan mora, de acuerdo con la fuente?
- ¿Cuál es el saldo de cartera vencida y cómo evoluciona?
- ¿Qué diferencias territoriales o temporales se observan?

**Pregunta de análisis:** ¿Las condiciones económicas observables son compatibles con las obligaciones adquiridas?

### Institución y recursos públicos
- ¿Qué recursos recibe el ICETEX del Presupuesto General de la Nación y cuánto recupera por pagos?
- ¿Qué proporción destina a créditos, subsidios y gastos administrativos?
- ¿Cómo evolucionan cartera, beneficiarios y sostenibilidad financiera?

**Pregunta de análisis:** ¿Cómo se distribuyen los recursos del ICETEX y cómo se relacionan con su función social?

## Fuentes

### Conjuntos iniciales de ICETEX en datos.gov.co

| Conjunto | ID Socrata |
|---|---|
| Créditos otorgados | `26bn-e42j` |
| Créditos renovados | `nvcf-b8a3` |
| Comportamiento de cartera | `dugh-vkir` |
| Nuevos beneficiarios | `f673-3gn8` |

### Fuentes complementarias por explorar
- ICETEX: estadísticas institucionales, estados financieros, modalidades y subsidios.
- SNIES: información de educación superior.
- SPADIES: deserción y permanencia.
- Observatorio Laboral para la Educación: empleo e ingresos de graduados.
- DANE: indicadores laborales, económicos y socioeconómicos.
- Ministerio de Hacienda: información presupuestal.

Se incorporarán fuentes cuando su definición, cobertura y comparabilidad permitan responder preguntas concretas.

## Alcance y límites

La disponibilidad, calidad, granularidad y documentación determinan qué preguntas pueden responderse. Se debe distinguir créditos, desembolsos, renovaciones, registros y personas; no interpretar interrupción de crédito como deserción; no suponer que toda persona graduada está empleada; no atribuir automáticamente la mora a cambios de subsidios; diferenciar cuotas de tasas contractuales; y separar saldo, capital, intereses y pagos cuando sea posible. También se identificarán datos agregados frente a cohortes y se evitarán inferencias causales cuando solo se puedan describir tendencias o asociaciones. Los vacíos, cambios de definición y restricciones se documentarán.

## Metodología

1. **Exploración y auditoría:** descargar y preservar fuentes; inventariar archivos y metadatos; describir variables, tipos, faltantes, duplicados, periodos y posibles llaves; determinar la unidad de observación con documentación, sin asumir que cada fila equivale a una persona.
2. **Preparación:** documentar limpieza, homologación temporal, estandarización y tratamiento de faltantes y duplicados. Mantener derivados separados de originales.
3. **Análisis:** definir indicadores; describir tendencias y desagregaciones; cruzar fuentes solo cuando unidades, periodos, poblaciones y definiciones sean compatibles.
4. **Interpretación:** contrastar hipótesis y documentar explicaciones alternativas y límites.
5. **Entrega:** informe técnico, tablas, visualizaciones, bases procesadas, metodología y materiales de divulgación.

## Primera extracción

[`Scripts/01_download_sources.py`](Scripts/01_download_sources.py) implementa la descarga paginada de los cuatro conjuntos, conserva metadatos y genera manifiesto, informes exploratorios y diccionario preliminar. Requiere Python, `requests` y `pandas`.

```powershell
python Scripts/01_download_sources.py
```

Los CSV se guardan en `Data/Raw/ICETEX/`, los metadatos en `Data/Raw/ICETEX/Metadata/` y los informes en `Documentacion/Auditoria_fuentes/`. El script se detiene si el CSV de destino ya existe para protegerlo. La coincidencia entre filas recibidas y leídas no certifica que el portal publique todos los registros existentes. Las clasificaciones por nombre y detecciones de periodo son exploratorias; no validan semántica, unidad de observación ni unicidad de identificadores. Estas preguntas son objetivos de investigación, no resultados ni variables garantizadas por las fuentes.

## Organización

```text
episodios/009_ICETEX/
├── Data/Raw/ICETEX/             # originales y metadatos
├── Data/Procesados/             # derivados documentados
├── Data/Externos/               # fuentes complementarias
├── Documentacion/               # auditoría y metodología
├── Notebooks/                   # exploración y desarrollo
├── Resultados/
│   ├── Graficos/
│   ├── Indicadores/
│   └── Tablas/
└── Scripts/                     # extracción y automatizaciones
```

## Principios

- **Independencia:** no partir de conclusiones predeterminadas.
- **Rigor:** definir y documentar indicadores y métodos.
- **Trazabilidad:** reproducir resultados desde las fuentes.
- **Transparencia:** exponer limitaciones y resultados inesperados.
- **Responsabilidad:** distinguir hallazgos estadísticos, interpretaciones económicas y conclusiones jurídicas.

## Resultado esperado

Describir la evolución del acceso, resultados académicos observables, condiciones de endeudamiento, cartera, relación entre educación, empleo e ingresos y uso de recursos públicos. El alcance final dependerá de la evidencia y de la comparabilidad de las fuentes.
