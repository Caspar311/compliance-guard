# PROJEKT-MANIFEST: ComplianceGuard
# ROLE: Senior Software Developer & Security Architect

## 1. PROJEKTZIEL
Entwicklung einer Audit- und Compliance-Software für NIS-2, ISO 27001 und TISAX.
Fokus: Feststellung des Ist-Zustands, Gap-Analyse, Umsetzung von Maßnahmen, dauerhaftes Monitoring.

## 2. TECH STACK (STRICT)
- **Backend:** Python 3.12+ mit FastAPI (Pydantic v2).
- **Datenbank:** PostgreSQL (AsyncPG, SQLAlchemy 2.0).
- **Frontend:** React (Vite, TypeScript, TailwindCSS v3.4 - STRICT).
- **Integration:** Home Assistant API (Webhooks/REST).
- **Deployment:** Docker & Docker Compose.

## 3. CODING STANDARDS (Form folgt Funktion)
- **Typisierung:** Strikte Type-Hints in Python und TypeScript. Keine `any`-Typen.
- **Dokumentation:** Docstrings für ALLE Module, Klassen und komplexe Funktionen. Erklärung der Business-Logik ist Pflicht.
- **Architektur:** Domain-Driven Design (DDD) Ansätze. Trennung von API, Service-Layer und Datenzugriff.
- **Sicherheit:** - Keine Secrets im Code (Nutzung von .env).
  - Audit-Logs sind append-only.
  - Eingabevalidierung via Pydantic/Zod.

## 4. VIBE-CODING REGELN
- Generiere keinen Boilerplate ohne Kontext.
- Bei Änderungen: Erkläre kurz das "Warum" (Design-Entscheidung).
- Lizenzierung: Alle neuen Dateien müssen den MIT-Lizenz-Header enthalten.

## 5. PROJEKTSTRUKTUR
## 5. PROJEKTSTRUKTUR
```text
compliance-guard/
├── backend/
│   ├── alembic/          # Database Migrations (Async)
│   ├── app/
│   │   ├── api/          # API Endpoints (Routes)
│   │   │   └── endpoints/    # Business-specific routers (assets.py)
│   │   ├── core/         # Config & Database (SQLAlchemy Base)
│   │   ├── models/       # DB Models (Asset with NIS-2 Criticality)
│   │   ├── schemas/      # Pydantic Schemas (Input/Output Validation)
│   │   ├── services/     # Business Logic
│   │   └── main.py       # FastAPI Entrypoint
│   ├── prestart.sh       # Migration runner script
│   ├── alembic.ini       # Alembic Config
│   ├── Dockerfile        # Multi-stage Python 3.12 build
│   └── requirements.txt  # Dependencies (FastAPI, SQLAlchemy, AsyncPG)
├── frontend/             # React + Vite + TailwindCSS
├── docker-compose.yml    # Orchestration (Backend, Frontend, DB)
└── README.md             # Documentation
```

## 6. IMPLEMENTIERUNGS-STATUS
- **[A] Asset Registry (Modul)**
    - [x] Datenbank-Setup (AsyncPG/SQLAlchemy)
    - [x] Asset Model (inkl. NIS-2 `criticality` Enum)
    - [x] Pydantic Schemas (Create/Read/Update)
    - [x] API-Endpunkte (CRUD: Create, Read, Update, Delete, List)
- **[C] Frontend UI (Modul A)**
    - [x] API-Client (Axios)
    - [x] **Material 3 Redesign** (Google Fonts 'Roboto')
    - [x] M3 Asset Card (Rounded-3xl, Filled Inputs, FAB)
    - [x] Dashboard Grid Layout mit Statischen Kacheln
    - [x] Frontend: Delete Interaktion (TrashIcon, Confirm, Live-Update)
    - [x] KI-Button Integration (automatischer Kritikalitäts-Vorschlag)
    - [x] KI-Button Integration (automatischer Kritikalitäts-Vorschlag)
    - [x] Integration Asset-Schema

- **[D] Compliance & Audit (Modul B)**
    - [x] DB-Modelle: Requirement & ComplianceCheck
    - [x] API-Endpunkte: Requirements (Create/List)
    - [x] API-Endpunkte: Requirements (Create/List)
    - [x] API-Endpunkte: Checks (Create/Get-by-Asset)

- **[E] Multi-Project Architecture**
    - [x] Project Model & API
    - [x] Asset-Project Relationship
    - [x] Asset-Project Relationship
    - [x] Frontend Project Selection & Routing

- **[F] Standards Library (BSI Import)**
    - [x] Standard Model & CSV Import (POST /standards/import)
    - [x] BSI-Parser (Baustein + Anforderung -> Code)
    - [x] Integration Standard-Repository
    - [x] Frontend UI: Bibliothek & CSV-Upload
    - [x] Frontend UI: Projekterstellung mit Standard-Auswahl
    - [x] Workflow Fix: Audit Modal per Asset-Karte

- **[X] Backend Improvements**
    - [x] Robuster CSV-Import (BSI Metadaten-Handling)
    - [x] Compliance-Status Berechnung (Requirements Merge)

- **[X] Infrastruktur & Deployment**
    - [x] Docker Compose (PostgreSQL 15 Alpine, Persistent Volumes)
    - [x] Backend-Container (mit Auto-Migration via `prestart.sh`)
    - [x] Frontend-Container (Nginx)