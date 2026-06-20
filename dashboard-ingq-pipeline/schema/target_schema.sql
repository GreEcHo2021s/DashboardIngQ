-- target_schema.sql — esquema destino (espejo de los 10 CSV numerados de Laravel)
-- Orden de carga = orden de los archivos (respeta FKs).

CREATE TABLE IF NOT EXISTS pertenencia_principales (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
  created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS pertenencia_especificas (
  id INTEGER PRIMARY KEY,
  id_pertenencia_principal INTEGER REFERENCES pertenencia_principales(id),
  nombre TEXT NOT NULL, created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS empresas (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
  id_pertenencia_principal INTEGER REFERENCES pertenencia_principales(id),
  created_at TEXT, updated_at TEXT, deleted_at TEXT,
  clave TEXT UNIQUE);                       -- columna interna de dedupe (no se exporta)

CREATE TABLE IF NOT EXISTS empresa_pertenencia_especifica (   -- N:M
  id INTEGER PRIMARY KEY,
  id_empresas INTEGER REFERENCES empresas(id),
  id_pertenencia_especifica INTEGER REFERENCES pertenencia_especificas(id),
  created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS rubros (
  id INTEGER PRIMARY KEY, nombre TEXT NOT NULL UNIQUE,
  created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS rubros_empresas (                  -- 1 principal + JSON adicionales
  id INTEGER PRIMARY KEY,
  id_empresas INTEGER REFERENCES empresas(id),
  id_rubro_principal INTEGER REFERENCES rubros(id),
  id_rubros_adicionales TEXT,               -- JSON array, ej "[3]" o "[2,5]"
  created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS datos_financieros_empresas (
  id INTEGER PRIMARY KEY,
  id_empresas INTEGER REFERENCES empresas(id),
  cotizacion_bolsa INTEGER DEFAULT 0,       -- 0/1
  resultado_neto_aproximado TEXT,
  url_pagina_financiera TEXT, created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS ubicaciones (                      -- 1:N (empresa puede tener varias)
  id INTEGER PRIMARY KEY,
  id_empresas INTEGER REFERENCES empresas(id),
  ubicacion TEXT, latitud REAL, longitud REAL,
  created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS descripciones (
  id INTEGER PRIMARY KEY,
  id_empresas INTEGER REFERENCES empresas(id),
  descripcion TEXT, pagina_web TEXT, imagen_logo TEXT, historia TEXT,
  created_at TEXT, updated_at TEXT);

CREATE TABLE IF NOT EXISTS rrhh (
  id INTEGER PRIMARY KEY,
  id_empresas INTEGER REFERENCES empresas(id),
  pagina_linkedin TEXT, personas_rrhh INTEGER,
  created_at TEXT, updated_at TEXT,
  formulario TEXT, pagina_careers TEXT);    -- las 2 últimas venían sueltas en 10_rrhh
