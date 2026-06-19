# 🚖 Proyecto de Ingeniería de Datos: Pipeline ETL de Uber

Este proyecto implementa una solución de infraestructura de datos **End-to-End** para automatizar el procesamiento, la limpieza y el modelado analítico de grandes volúmenes de datos de transporte. El objetivo principal es transformar un registro plano y desorganizado de viajes en un almacén de datos (Data Warehouse) optimizado para la toma de decisiones estratégicas.

---

## 🏗️ Arquitectura de la Solución

El sistema se diseñó bajo el principio de desacoplamiento de componentes dentro de un entorno completamente contenedorizado con **Docker**. Esto garantiza que cada fase del proceso cuente con sus propios recursos aislados, facilitando el mantenimiento y la escalabilidad del pipeline.

A continuación se ilustra visualmente cómo interactúan los contenedores de Mage AI y PostgreSQL junto al flujo de los datos de inicio a fin:

![Arquitectura del Pipeline y Flujo End-to-End](./arquitectura.png)

---

## 🔄 El Ciclo de Vida del Dato: Fases del Pipeline ETL

El pipeline utiliza un enfoque de orquestación por lotes dividido en tres fases conceptuales nativas de **Mage AI**:

### 🟩 1. Extracción (Data Loader)
* **Concepto:** Es el punto de entrada del sistema. Su única responsabilidad es leer de forma segura el archivo fuente (en formato de almacenamiento plano CSV) desde los volúmenes compartidos del contenedor.
* **Propósito:** Aislar la lectura física del archivo del resto de la lógica de negocio, sirviendo como un búfer inicial en la memoria del sistema.

### 🟦 2. Transformación y Modelado Dimensional (Transformer)
Es el núcleo de la ingeniería del proyecto. Aquí se toma la data cruda y se reestructura completamente bajo el diseño de un **Modelo en Estrella (Star Schema)**:

* **Tabla de Hechos (`fact_table`):** Se sitúa en el centro de la estrella. Almacena las métricas cuantitativas, operacionales y monetarias del negocio (como los costos de los viajes, propinas, peajes y montos totales), acompañadas de llaves foráneas que apuntan a su contexto.
* **Tablas de Dimensiones (`_dim`):** Son los brazos de la estrella. Brindan las propiedades descriptivas necesarias para filtrar y agrupar las métricas:
    * *Dimensión Temporal:* Desglose detallado de las marcas de tiempo en componentes mínimos (horas, días de la semana, meses, años) para identificar comportamientos cíclicos y horas pico.
    * *Dimensión Operativa:* Traducción de códigos binarios o numéricos confusos a etiquetas legibles para el negocio (tipos de tarifas y métodos de pago formateados como texto plano).
    * *Dimensión Geoespacial:* Agrupación de coordenadas de origen y destino para facilitar análisis geográficos y mapas de calor.

### 🟨 3. Carga y Persistencia (Data Exporter)
* **Concepto:** Se encarga de la comunicación directa con el Data Warehouse final en **PostgreSQL**.
* **Mecanismo:** En lugar de inyectar los datos en una sola transacción masiva que podría colapsar los recursos del servidor, implementa una estrategia de **carga por fragmentos (chunking)** y un método **incremental (append)**. Esto permite acumular flujos históricos de diferentes meses sin sobrescribir ni perder el estado de la información anterior.

---

## 🛠️ Retos de Ingeniería y Soluciones Implementadas

Durante el despliegue del pipeline local se resolvieron tres desafíos críticos de infraestructura de datos, ideales para profundizar durante la defensa del proyecto:

* **Optimización del Cliente Web (Prevención de Congelamientos):** Se eliminó el renderizado masivo en el lado del cliente (frontend del navegador). Al enviar los objetos de datos estructurados directamente en el backend en lugar de convertirlos a texto masivo plano, la interfaz visual se mantiene ligera, mostrando únicamente previsualizaciones inteligentes.
* **Gobernanza de Metadatos y Sensibilidad a Mayúsculas:** Se identificó que ciertos motores relacionales como PostgreSQL transforman por defecto los identificadores de columnas a minúsculas. Para mitigar errores de columnas inexistentes, se implementó una estandarización estricta de nombres (`snake_case`) antes de la fase de carga.
* **Integridad de Relaciones en Herramientas de BI:** Al acumular datos incrementales en las dimensiones, se controló el riesgo de generar claves duplicadas en el lado "Uno" del modelo. Al unificar los conjuntos de datos de forma limpia desde la etapa de memoria, se garantizó que **Power BI** pudiera levantar relaciones Uno a Varios perfectas sin comprometer la integridad referencial del modelo estrella.