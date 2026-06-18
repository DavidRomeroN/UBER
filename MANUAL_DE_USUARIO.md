# Manual de Usuario — Pipeline ETL de Datos Uber (GCP)

**Proyecto:** Análisis de datos de Uber | Ingeniería de datos de extremo a extremo  
**Repositorio:** [DavidRomeroN/UBER](https://github.com/DavidRomeroN/UBER)  
**Proyecto GCP:** `uber-data-engineering` (`theta-bliss-499713-c3`)

---

## Tabla de contenidos

1. [Descripción del proyecto](#1-descripción-del-proyecto)
2. [Arquitectura](#2-arquitectura)
3. [Tecnologías utilizadas](#3-tecnologías-utilizadas)
4. [Estructura del repositorio](#4-estructura-del-repositorio)
5. [Requisitos previos](#5-requisitos-previos)
6. [Configuración de Google Cloud Platform](#6-configuración-de-google-cloud-platform)
7. [Instalación de Mage AI en la VM](#7-instalación-de-mage-ai-en-la-vm)
8. [Configuración del pipeline en Mage](#8-configuración-del-pipeline-en-mage)
9. [Ejecución del pipeline ETL](#9-ejecución-del-pipeline-etl)
10. [Consulta analítica y Looker Studio](#10-consulta-analítica-y-looker-studio)
11. [Mantenimiento y operación diaria](#11-mantenimiento-y-operación-diaria)
12. [Solución de problemas](#12-solución-de-problemas)
13. [Referencias](#13-referencias)

---

## 1. Descripción del proyecto

Este proyecto implementa un **pipeline de ingeniería de datos completo** para analizar viajes de taxis tipo Uber (datos TLC de Nueva York). El flujo automatizado realiza:

| Etapa | Qué hace |
|-------|----------|
| **Extract** | Lee el archivo `uber_data.csv` desde Google Cloud Storage (GCS) |
| **Transform** | Aplica un modelo dimensional (esquema estrella): tablas de dimensiones + tabla de hechos |
| **Load** | Carga las tablas resultantes en BigQuery |
| **Analytics** | Une todas las dimensiones en `tbl_analytics` para visualización |
| **Visualización** | Dashboard en Looker Studio con métricas de viajes, ingresos y tarifas |

### Resultados esperados

Tras ejecutar el pipeline completo, BigQuery contendrá **8 tablas** del modelo dimensional más **`tbl_analytics`**. El dashboard de Looker Studio muestra, entre otros:

- Total de viajes (~100,000 registros)
- Ingresos totales (~1.64M USD)
- Tarifa promedio (~16.39 USD)
- Distribución por tipo de pago, distancia, fechas, etc.

---

## 2. Arquitectura

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│  Cloud Storage  │────▶│  Compute Engine  │────▶│    BigQuery     │────▶│  Looker Studio   │
│  (uber_data.csv)│     │  Mage AI (ETL)   │     │  (Data Warehouse)│     │  (Dashboard)     │
└─────────────────┘     └──────────────────┘     └─────────────────┘     └──────────────────┘
        GCS                    VM Ubuntu                  Dataset                  BI
```

**Flujo de datos:**

1. El CSV de viajes se almacena en un bucket GCS.
2. Mage AI (corriendo en una VM de Compute Engine) ejecuta el pipeline ETL.
3. Las tablas transformadas se cargan en el dataset `uber_data_engineering` de BigQuery.
4. Una consulta SQL crea la vista analítica `tbl_analytics`.
5. Looker Studio se conecta a BigQuery para generar visualizaciones.

---

## 3. Tecnologías utilizadas

| Componente | Tecnología |
|------------|------------|
| Lenguaje | Python 3 |
| Almacenamiento raw | Google Cloud Storage |
| Orquestación ETL | [Mage AI](https://www.mage.ai/) |
| Compute | Google Compute Engine (VM Ubuntu 24.04) |
| Data Warehouse | Google BigQuery |
| Visualización | Looker Studio |
| Credenciales | Service Account (JSON) |

---

## 4. Estructura del repositorio

```
uber-etl-pipeline-data-engineering-project/
├── README.md                 # Resumen del proyecto
├── MANUAL_DE_USUARIO.md      # Este documento
├── analytics_query.sql       # SQL para crear tbl_analytics
├── .gitignore                # Excluye credenciales y entornos virtuales
├── data/
│   └── uber_data.csv         # Dataset de referencia (copia local)
└── mage-files/
    ├── extract.py            # Bloque Extract: lectura desde GCS
    ├── transform.py          # Bloque Transform: modelo dim/fact
    └── load.py               # Bloque Load: exportación a BigQuery
```

Los archivos en `mage-files/` deben copiarse a los bloques correspondientes del pipeline dentro de Mage en la VM.

---

## 5. Requisitos previos

### Cuenta y facturación

- Cuenta de Google Cloud con **facturación activa** (trial o créditos disponibles).
- Permisos para crear buckets, VMs, datasets y service accounts.

### Conocimientos recomendados

- Uso básico de la consola de GCP.
- SSH a una VM Linux.
- Conceptos básicos de ETL y SQL.

### Recursos GCP del proyecto (valores actuales)

| Recurso | Nombre / ID |
|---------|-------------|
| Proyecto GCP | `theta-bliss-499713-c3` |
| Bucket GCS | `uber-raw-romeronina159` |
| Dataset BigQuery | `uber_data_engineering` |
| VM Compute Engine | `mage-vm` |
| Service Account | `mage-uber-pipeline` |
| IP externa VM (Mage) | `35.193.247.86:6789` |

> **Nota:** Si recreas la infraestructura, actualiza estos valores en `extract.py`, `load.py` y `analytics_query.sql`.

---

## 6. Configuración de Google Cloud Platform

### 6.1 Crear el proyecto

1. Ir a [Google Cloud Console](https://console.cloud.google.com/).
2. Crear proyecto → nombre sugerido: `uber-data-engineering`.
3. Activar facturación en el proyecto.

### 6.2 Habilitar APIs necesarias

En **APIs y servicios → Biblioteca**, habilitar:

- Cloud Storage API
- BigQuery API
- Compute Engine API
- Identity and Access Management (IAM) API

### 6.3 Crear bucket en Cloud Storage

1. **Cloud Storage → Buckets → Crear**.
2. Nombre: `uber-raw-romeronina159` (debe ser único globalmente).
3. Región: `us` (multi-región) o la región de tu preferencia.
4. Control de acceso: **Uniforme**.
5. Subir el archivo `data/uber_data.csv` al bucket.

### 6.4 Crear dataset en BigQuery

1. **BigQuery → Crear dataset**.
2. ID del dataset: `uber_data_engineering`.
3. Ubicación: `US` (debe coincidir con `GOOGLE_LOCATION` en Mage).

### 6.5 Crear Service Account

1. **IAM y administración → Cuentas de servicio → Crear**.
2. Nombre: `mage-uber-pipeline`.
3. Roles recomendados:
   - **Storage Object Viewer** (lectura del bucket)
   - **BigQuery Data Editor**
   - **BigQuery Job User**
4. Crear clave JSON → descargar como `credentials.json`.
5. **Nunca subir este archivo a GitHub.**

### 6.6 Crear VM en Compute Engine

1. **Compute Engine → Instancias → Crear instancia**.
2. Configuración recomendada:

| Parámetro | Valor |
|-----------|-------|
| Nombre | `mage-vm` |
| Región | `us-central1` |
| Tipo de máquina | `e2-medium` (2 vCPU, 4 GB RAM) |
| SO | Ubuntu 24.04 LTS |
| Disco | 30 GB SSD |
| Firewall | Permitir tráfico HTTP y HTTPS |

3. Crear la instancia.

### 6.7 Regla de firewall para Mage

Mage usa el puerto **6789**. Crear regla de firewall:

1. **VPC network → Firewall → Crear regla**.
2. Nombre: `allow-mage`.
3. Destinos: instancias con etiqueta `mage` (o todas las instancias de la red).
4. Puertos TCP: `6789`.
5. Fuente: `0.0.0.0/0` (solo para desarrollo; restringir en producción).

Alternativamente, en la VM, agregar etiqueta `mage` a la instancia.

### 6.8 Compartir acceso con el equipo (IAM)

Para que compañeros accedan al proyecto:

1. **IAM y administración → IAM → Otorgar acceso**.
2. Agregar emails con rol **Editor** (no usar roles PAM restrictivos para este proyecto académico).
3. Compartir enlace directo al proyecto:  
   `https://console.cloud.google.com/home/dashboard?project=theta-bliss-499713-c3`

---

## 7. Instalación de Mage AI en la VM

Conectarse por SSH a la VM desde la consola de GCP o con:

```bash
gcloud compute ssh mage-vm --project=theta-bliss-499713-c3 --zone=us-central1-a
```

### 7.1 Instalar dependencias del sistema

Ubuntu 24.04 bloquea `pip install` global; se usa un **entorno virtual**.

```bash
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip git
```

### 7.2 Crear entorno virtual e instalar Mage

```bash
python3 -m venv ~/mage-venv
source ~/mage-venv/bin/activate
pip install --upgrade pip
pip install "mage-ai" "jinja2>=3.1.5" "pandas==2.1.4"
pip install google-cloud-storage google-cloud-bigquery pandas-gbq pyarrow
```

### 7.3 Inicializar proyecto Mage

```bash
cd ~
mage init uber-pipeline
cd ~/uber-pipeline
```

### 7.4 Copiar credenciales

```bash
mkdir -p ~/uber-pipeline/pipeline
# Subir credentials.json a la VM (SCP o editor de la consola)
# Ruta final:
# /home/romeronina159/uber-pipeline/pipeline/credentials.json
```

### 7.5 Configurar `io_config.yaml`

Editar `~/uber-pipeline/pipeline/io_config.yaml`. La sección de Google debe quedar así:

```yaml
GOOGLE_SERVICE_ACC_KEY_FILEPATH: /home/romeronina159/uber-pipeline/pipeline/credentials.json
GOOGLE_LOCATION: US
```

> **Importante:** Eliminar cualquier bloque `GOOGLE_SERVICE_ACC_KEY` con valores placeholder/falsos. Solo usar la ruta al archivo JSON real.

### 7.6 Iniciar Mage

```bash
source ~/mage-venv/bin/activate
cd ~/uber-pipeline
mage start --host 0.0.0.0
```

Acceder en el navegador:

```
http://<IP_EXTERNA_VM>:6789
```

**Credenciales por defecto de Mage:**

| Campo | Valor |
|-------|-------|
| Email | `admin@admin.com` |
| Contraseña | `admin` |

---

## 8. Configuración del pipeline en Mage

### 8.1 Crear el pipeline

1. En Mage UI → **Pipelines → + New pipeline**.
2. Nombre: `uber_etl_pipeline`.
3. Tipo: **Standard (batch)**.

### 8.2 Bloque 1 — Extract (`extract_uber_data`)

- Tipo: **Data loader**
- Copiar contenido de `mage-files/extract.py`.
- Verificar variables al inicio del archivo:
  - `KEY_PATH`: ruta al JSON en la VM
  - `BUCKET_NAME`: nombre del bucket GCS
  - `BLOB_NAME`: `uber_data.csv`
  - `GCP_PROJECT`: ID del proyecto

### 8.3 Bloque 2 — Transform (`transform_uber_data`)

- Tipo: **Transformer**
- Copiar contenido de `mage-files/transform.py`.
- Genera 7 tablas dimensionales + 1 tabla de hechos:

| Tabla | Descripción |
|-------|-------------|
| `datetime_dim` | Fechas/horas de recogida y entrega |
| `passenger_count_dim` | Cantidad de pasajeros |
| `trip_distance_dim` | Distancia del viaje |
| `rate_code_dim` | Tipo de tarifa |
| `pickup_location_dim` | Coordenadas de origen |
| `dropoff_location_dim` | Coordenadas de destino |
| `payment_type_dim` | Forma de pago |
| `fact_table` | Métricas financieras y claves foráneas |

### 8.4 Bloque 3 — Load (`load_to_bigquery`)

- Tipo: **Data exporter**
- Copiar contenido de `mage-files/load.py`.
- Exporta cada tabla al dataset `uber_data_engineering` en BigQuery.

### 8.5 Conectar bloques

```
extract_uber_data  →  transform_uber_data  →  load_to_bigquery
```

Guardar el pipeline.

---

## 9. Ejecución del pipeline ETL

### Opción A — Desde la interfaz web

1. Abrir Mage en `http://<IP>:6789`.
2. Ir a **Pipelines → uber_etl_pipeline**.
3. Clic en **Run pipeline** (▶).
4. Verificar en **Triggers** que el estado sea `completed`.

### Opción B — Desde la terminal (SSH)

```bash
source ~/mage-venv/bin/activate
cd ~/uber-pipeline
mage run . uber_etl_pipeline
```

### Verificar en BigQuery

1. **BigQuery → proyecto → dataset `uber_data_engineering`**.
2. Deben aparecer 8 tablas:
   - `datetime_dim`, `passenger_count_dim`, `trip_distance_dim`
   - `rate_code_dim`, `pickup_location_dim`, `dropoff_location_dim`
   - `payment_type_dim`, `fact_table`

---

## 10. Consulta analítica y Looker Studio

### 10.1 Crear `tbl_analytics`

1. Abrir **BigQuery → Editor de consultas**.
2. Copiar y ejecutar el contenido de `analytics_query.sql`.
3. Verificar que la tabla `tbl_analytics` se creó en el dataset.

Esta tabla une la tabla de hechos con todas las dimensiones en un solo dataset plano, ideal para BI.

### 10.2 Conectar Looker Studio

1. Ir a [Looker Studio](https://lookerstudio.google.com/).
2. **Crear → Informe → BigQuery**.
3. Seleccionar proyecto `theta-bliss-499713-c3`.
4. Elegir dataset `uber_data_engineering` y tabla `tbl_analytics` (o `fact_table` para métricas agregadas).
5. Crear visualizaciones:

| Visualización | Métrica / Dimensión sugerida |
|---------------|------------------------------|
| Tarjeta (scorecard) | Conteo de filas → Total viajes |
| Tarjeta | `SUM(total_amount)` → Ingresos totales |
| Tarjeta | `AVG(total_amount)` → Tarifa promedio |
| Gráfico de barras | `payment_type_name` vs `SUM(total_amount)` |
| Serie temporal | `DATE(tpep_pickup_datetime)` vs conteo de viajes |

> **Consejo:** Si Looker muestra "demasiadas filas", agrupa por `DATE(tpep_pickup_datetime)` o por categorías en lugar de usar campos de alta cardinalidad sin agregar.

6. Publicar el informe y copiar el enlace para entrega.

---

## 11. Mantenimiento y operación diaria

### Encender / apagar la VM

| Acción | Cuándo |
|--------|--------|
| **Encender VM** | Solo cuando necesites ejecutar o modificar el pipeline en Mage |
| **Apagar VM** | Cuando no estés trabajando (ahorra créditos) |

BigQuery y Looker Studio **funcionan con la VM apagada**. Solo Mage requiere la VM encendida.

### Costos estimados

- VM `e2-medium` encendida ~8 h/día: aprox. **1 PEN/día** con créditos de trial.
- BigQuery: consultas dentro del free tier para este volumen de datos (~100k filas).
- GCS: costo mínimo por almacenar un CSV.

### Re-ejecutar el pipeline

Si subes datos nuevos al bucket o modificas la transformación:

1. Encender la VM.
2. Iniciar Mage (`mage start --host 0.0.0.0`).
3. Ejecutar el pipeline.
4. Volver a ejecutar `analytics_query.sql` si cambió el esquema.
5. Looker Studio se actualiza automáticamente al refrescar.

---

## 12. Solución de problemas

| Error | Causa probable | Solución |
|-------|----------------|----------|
| `externally-managed-environment` (pip) | Ubuntu 24.04 | Usar `python3 -m venv ~/mage-venv` |
| `ImportError: No module named 'storage'` | Falta librería | `pip install google-cloud-storage` |
| Extract falla con URL pública | Bucket no público (política org) | Usar extract con service account (ver `extract.py`) |
| BigQuery: permiso denegado | Service account sin roles | Agregar BigQuery Data Editor + Job User |
| `io_config.yaml` inválido | Placeholders en credenciales | Solo usar `GOOGLE_SERVICE_ACC_KEY_FILEPATH` |
| Mage no carga en navegador | Firewall | Abrir puerto 6789; verificar VM encendida |
| jinja2 / pandas incompatible | Versiones | `pip install "jinja2>=3.1.5" "pandas==2.1.4"` |
| Looker: demasiadas filas | Alta cardinalidad | Agregar con `DATE()` o agrupar categorías |
| Compañeros no ven el proyecto | Rol IAM incorrecto | Asignar rol **Editor** en IAM |

### Comandos útiles de diagnóstico

```bash
# Verificar que Mage corre
curl http://localhost:6789

# Ver logs del pipeline
cd ~/uber-pipeline && mage logs

# Probar lectura GCS manualmente (en Python)
python3 -c "
from google.cloud import storage
from google.oauth2 import service_account
creds = service_account.Credentials.from_service_account_file('/home/romeronina159/uber-pipeline/pipeline/credentials.json')
client = storage.Client(credentials=creds, project='theta-bliss-499713-c3')
print(list(client.bucket('uber-raw-romeronina159').list_blobs()))
"
```

---

## 13. Referencias

### Dataset

- [TLC Trip Record Data — NYC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- [Diccionario de datos Yellow Taxi](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf)

### Herramientas

- [Mage AI — Documentación](https://docs.mage.ai/)
- [Google Cloud Storage](https://cloud.google.com/storage/docs)
- [BigQuery — Documentación](https://cloud.google.com/bigquery/docs)
- [Looker Studio](https://lookerstudio.google.com/)

### Proyecto base

Tutorial original: [Darshil Parmar — Uber ETL Pipeline](https://github.com/darshilparmar/uber-etl-pipeline-data-engineering-project)
- Video: [YouTube — Uber Data Pipeline](https://youtu.be/WpQECq5Hx9g)

---

## Enlaces de entrega (proyecto actual)

| Recurso | URL |
|---------|-----|
| GitHub | https://github.com/DavidRomeroN/UBER |
| Mage UI | http://35.193.247.86:6789 |
| GCP Console | https://console.cloud.google.com/home/dashboard?project=theta-bliss-499713-c3 |
| Looker Studio | *(agregar enlace del informe publicado)* |

---

*Manual generado para el curso de Minería de Datos — Proyecto 2.*
