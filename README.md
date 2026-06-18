# Pipeline ETL de Datos Uber | Google Cloud Platform

Proyecto de **ingeniería de datos de extremo a extremo** que extrae datos de viajes desde Cloud Storage, los transforma con un modelo dimensional en Mage AI, los carga en BigQuery y los visualiza en Looker Studio.

**Autor:** David Romero N.  
**Repositorio:** [github.com/DavidRomeroN/UBER](https://github.com/DavidRomeroN/UBER)

---

## Qué hace este proyecto

1. **Extract** — Lee `uber_data.csv` desde Google Cloud Storage (autenticado con service account).
2. **Transform** — Construye un esquema estrella: 7 dimensiones + 1 tabla de hechos.
3. **Load** — Exporta las tablas a BigQuery (`uber_data_engineering`).
4. **Analytics** — SQL une todo en `tbl_analytics` para reportes.
5. **Visualización** — Dashboard en Looker Studio con KPIs de viajes e ingresos.

## Arquitectura

```
GCS (raw CSV) → Mage AI (VM) → BigQuery → Looker Studio
```

## Documentación completa

Consulta el **[Manual de Usuario](MANUAL_DE_USUARIO.md)** para:

- Configuración paso a paso de GCP (bucket, BigQuery, VM, IAM)
- Instalación de Mage AI en Ubuntu 24.04
- Configuración y ejecución del pipeline
- Creación del dashboard en Looker Studio
- Solución de problemas frecuentes

## Estructura del proyecto

```
├── MANUAL_DE_USUARIO.md    # Guía detallada de instalación y uso
├── analytics_query.sql     # Consulta para tbl_analytics
├── data/uber_data.csv      # Dataset de referencia
└── mage-files/
    ├── extract.py          # Bloque Extract (GCS)
    ├── transform.py        # Bloque Transform (dim/fact)
    └── load.py             # Bloque Load (BigQuery)
```

## Recursos GCP

| Recurso | Valor |
|---------|-------|
| Proyecto | `theta-bliss-499713-c3` |
| Bucket GCS | `uber-raw-romeronina159` |
| Dataset BigQuery | `uber_data_engineering` |
| Mage UI | http://35.193.247.86:6789 |

## Dataset

Datos de viajes TLC (Taxi & Limousine Commission) de Nueva York.  
Fuente: [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

## Créditos

Basado en el tutorial de [Darshil Parmar](https://github.com/darshilparmar/uber-etl-pipeline-data-engineering-project) y [Mage AI](https://github.com/mage-ai/mage-ai).
