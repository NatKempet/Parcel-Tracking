# Parcel Management

A parcel tracking assessment project built using **React + TypeScript, Python FastAPI, PostgreSQL, Redis, and Docker Compose**.

## 1. Running the Application

### Prerequisites
- Docker Desktop or Docker Engine with Docker Compose
- Git (optional)

### Start the Application

Create an environment file:

```bash
cp .env.example .env
```

Build and start all services with one command:

```bash
docker compose up --build
```

### Access the Application

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **Swagger / OpenAPI Documentation:** http://localhost:8000/docs
- **ReDoc Documentation:** http://localhost:8000/redoc

### Stop the Application

```bash
docker compose down
```

To stop the services and delete the database volume and all stored parcel data:

```bash
docker compose down -v
```

## 2. Running Backend Unit Tests

The backend unit tests use an isolated SQLite database and a mocked Redis cache. Therefore, Docker services are not required to run the tests.

### Step 1: Navigate to the Backend Directory

```bash
cd backend
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run Unit Tests

```bash
pytest -v
```

The project includes at least five backend unit test cases covering parcel creation, input validation, duplicate tracking numbers, status transitions, and pagination.

## 3. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/parcels` | Create a new parcel with an initial status of `PENDING`. |
| GET | `/parcels?page=1&limit=10&status=PENDING` | Retrieve parcels with pagination and optional status filtering. |
| GET | `/parcels/{id}` | Retrieve parcel details by ID using Redis caching. |
| PATCH | `/parcels/{id}/status` | Update the status of an existing parcel. |

## 4. Parcel Status Transition Rules

The system enforces the following status transition rules:

**Standard Status Progression:**

```text
PENDING → PACKED → SHIPPED → DELIVERED
```

**Cancellation Rules:**

- `PENDING` → `CANCELLED`
- `PACKED` → `CANCELLED`

**Final Statuses:**

- `DELIVERED` is a final status and cannot be changed.
- `CANCELLED` is a final status and cannot be changed.

The system does not allow users to skip status stages or revert to previous statuses.

Invalid status transitions are rejected by the backend API with an appropriate error message and HTTP 409 (Conflict) response.

## 5. Technical Implementation

- **Backend Validation:** All parcel status transition rules are enforced by the backend to prevent invalid updates.
- **Database Constraints:** The `tracking_number` field has a unique database constraint to prevent duplicate tracking numbers.
- **Redis Caching:** Redis is used to cache parcel details retrieved through `GET /parcels/{id}`.
- **Cache Invalidation:** The corresponding Redis cache entry is deleted whenever a parcel's status is successfully updated.
- **Pagination:** The parcel listing API supports pagination and filtering by parcel status.
- **API Documentation:** Swagger UI and ReDoc are available through FastAPI.

## 6. Backend Unit Testing

Backend unit tests are included to verify the application's core functionality and business rules.

The test cases cover:

1. **Parcel Creation:** Verify that a newly created parcel receives the initial `PENDING` status.
2. **Duplicate Tracking Number:** Verify that duplicate tracking numbers are rejected.
3. **Input Validation:** Verify that empty or whitespace-only required fields are rejected.
4. **Invalid Status Transition:** Verify that skipping a status stage is not allowed.
5. **Valid Status Progression:** Verify that parcels can move through the permitted status sequence.
6. **Cancellation Rules:** Verify that parcels can only be cancelled while in `PENDING` or `PACKED`.
7. **Final Status Protection:** Verify that `DELIVERED` and `CANCELLED` statuses cannot be changed.
8. **Pagination and Filtering:** Verify that parcel listing supports pagination and status filtering.

## 7. Additional Notes

This project is developed as part of a technical assessment, focusing on functional requirements, backend business logic, database management, caching, frontend integration, and containerized deployment.

For future production use, the following improvements may be considered:

- Database migrations using Alembic.
- Authentication and authorization.
- Structured application logging.
- API rate limiting.
- Secure environment variable and secrets management.

The project is designed to be easy to set up, test, understand, and extend.