# system architecture

## 1. architecture overview

The Product Intelligence Platform follows a layered data architecture with separate data processing, machine learning, API and presentation components.

Databricks is responsible for data engineering, analytical storage and machine learning workflows. FastAPI exposes approved analytical outputs. Streamlit provides the user interface.

## 2. data flow

### ingestion

CSV files are uploaded to a Unity Catalog volume and ingested into Bronze Delta tables.

### transformation

Bronze data is cleaned and validated before being written to Silver tables. Invalid records are separated for investigation.

### analytical modelling

Silver data is transformed into dimensions, facts and aggregated business metrics in the Gold layer.

### machine learning

Gold and Silver data are used to create customer features, recommendation interactions and historical demand features.

### serving

The FastAPI service queries approved Gold tables and exposes results through REST endpoints.

The Streamlit frontend communicates with FastAPI rather than connecting directly to Databricks.

## 3. security boundaries

- Databricks credentials remain on the backend.
- Streamlit communicates with the API using HTTPS.
- API requests are authenticated.
- AI-generated SQL passes through validation.
- Only approved Gold tables are available to the assistant.
- The Databricks API identity should have read-only permissions.
- Query and response limits help control resource consumption.

## 4. machine learning design

### segmentation

RFM feature engineering followed by K-Means clustering.

### recommendations

Implicit-feedback ALS collaborative filtering using customer-product interactions.

### demand analysis

Daily product demand features with chronological model evaluation.

Model outputs are stored in Databricks and served through the API.

## 5. operational design

Databricks workflows orchestrate the data processing tasks. Data quality checks should run before downstream analytics and model workflows.

FastAPI and Streamlit are deployed separately. Backend configuration and secrets are maintained outside source control.

## 6. known constraints

The project uses historical retail data. Live streaming is simulated where required. Historical evaluation metrics do not automatically establish future business performance. Warehouse availability and connector compatibility depend on the Databricks workspace configuration.