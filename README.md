# PEERS: Peer End to End Review System

PEERS is a React application with an Express API for course and team management, student peer evaluations, email invitations and reminders, and evaluation reports. The project uses MongoDB for application data.

## Project handover

Team P25-02 developed PEERS for Dr. Geetika Vyas ([@geetikavyas](https://github.com/geetikavyas)). At handover, Dr. Vyas will take over administration of the project repository.

See the [local setup guide](docs/getting-started.md) to build and run PEERS. The [deployment owner handover](docs/staging-operations.md#deployment-owner-handover) lists the accounts, permissions, and settings needed to deploy and verify staging.

## Prerequisites

- Git if cloning the repository
- Node.js `^22.22.2 || ^24.15.0 || >=26.0.0` and npm 9 or newer (Node.js 24 LTS recommended)
- Docker Engine and Docker Compose v2.24 or newer for the automated local setup

Both npm packages enforce the Node.js and npm requirements. See [Getting Started](docs/getting-started.md) for local setup, including [setup from a ZIP](docs/getting-started.md#from-a-zip). The [development guide](docs/development.md) covers manual setup, command references, and [known limitations](docs/development.md#known-limitations).

The [quality gate policy](docs/requirements/quality-gates.md) defines the agreed verification scope and pass/fail rules.

## Project map

- `index.html` and `src/index.jsx`: frontend entry points.
- `src/frontend/`: React pages, components, authentication, API services, and styles.
- `src/backend/`: Express server, routes, controllers, Mongoose models, middleware, utilities, and maintenance scripts.
- `public/`: static hosting assets.
- `vite.config.mjs`: frontend server, build, and test configuration.
- `build/`: generated frontend output, ignored by Git.
- `docs/`: current setup and development guides, requirements, architecture, and the historical archive.

## Guides and project documents

- [Documentation index](docs/README.md)
- [Getting Started](docs/getting-started.md)
- [Development](docs/development.md)
- [Testing](docs/testing.md)
- [CI/CD](docs/ci-cd.md)
- [Staging operations](docs/staging-operations.md)
- [Architecture](docs/architecture.md)
- [Requirements](docs/requirements/requirements.md)
- [Requirements traceability](docs/requirements/traceability.md)
- [Historical documents and records](docs/archive/README.md)
