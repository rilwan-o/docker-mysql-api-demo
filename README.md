# Docker + MySQL + Python (Flask) — Beginner-Friendly Demo

A tiny API that talks to MySQL, packaged with Docker and Docker Compose.
Use it to learn images, containers, environment variables, ports, volumes, logs,
and common commands like build, run, ps, start, stop, logs, exec.

## Project layout

```
docker-mysql-api-demo/
├─ .env                       # Environment variables used by both services
├─ Dockerfile                 # How to build the API image
├─ docker-compose.yml         # Defines the 'api' and 'db' services
├─ app/
│  ├─ app.py                  # Flask API (GET/POST /users, GET /health)
│  └─ requirements.txt        # Python dependencies
└─ mysql/
   └─ initdb/
      └─ 001_create_tables.sql  # Creates DB + users table (runs only on first DB start)
```

## 1) Prerequisites

- Docker and Docker Compose installed.
- Port 5000 and 3307 free on your machine.

## 2) Start everything

From the project folder:

```bash
docker compose up --build -d
```

- `up` = create containers if needed and start them
- `--build` = (re)build images if Dockerfile or deps changed
- `-d` = detached mode (runs in the background)

Verify:

```bash
docker compose ps        # See running containers in this project
docker ps                # See all running containers on your machine
docker images            # See all images
docker volume ls         # Named volumes (look for 'mysql_data')
docker network ls        # Networks (compose creates one for the project)
```

## 3) Try the API

```bash
# Health
curl http://localhost:5000/health

# List users
curl http://localhost:5000/users

# Create a user
curl -X POST -H "Content-Type: application/json" \
     -d '{"name":"Charlie"}' http://localhost:5000/users
```

## 4) Stop / Start / Logs

```bash
docker compose logs -f api          # Follow logs for the API
docker compose logs -f db           # Follow logs for MySQL

docker compose stop api             # Stop only the API container
docker compose start api            # Start it again

docker compose down                 # Stop & remove containers (keeps volume)
docker compose down -v              # Also remove volumes (data will be gone)
```

## 5) Exec into a container (open a shell)

```bash
docker compose exec api sh          # Shell inside the API container
docker compose exec db sh           # Shell inside the DB container
```

From the DB shell, you can do:

```bash
mysql -u$MYSQL_USER -p$MYSQL_PASSWORD -D$MYSQL_DATABASE -e "SELECT * FROM users;"
```

## 6) What each file does (with "what" and "why")

### Dockerfile (API image)

```Dockerfile
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY app/ /app/
EXPOSE 5000
CMD ["python", "app.py"]
```

- **FROM python:3.11-slim** — Base image with Python. *Why:* tiny and fast to download.
- **ENV ...** — Tweak Python for smaller/faster containers. *Why:* better logs and smaller image.
- **WORKDIR /app** — Sets the default folder in the image. *Why:* commands now run from `/app`.
- **COPY requirements.txt** then **RUN pip install** — *Why:* layer caching; rebuilding is faster if app code changes but deps don't.
- **COPY app/** — Copies your code in.
- **EXPOSE 5000** — Documents the port the app listens on. *Why:* helpful for humans and some tooling.
- **CMD ["python", "app.py"]** — Start the web server. *Why:* the container "does one thing".

### docker-compose.yml (multi-container app)

- **services.db.image: mysql:8.0** — Use the official MySQL image.
- **env_file + environment** — Provide passwords & DB name via env vars. *Why:* don't hard-code secrets in images.
- **ports "3307:3306"** — Map host 3307 → container 3306. *Why:* connect from host if you want (app uses the internal network).
- **volumes mysql_data:/var/lib/mysql** — Named volume for data. *Why:* data survives `docker compose down`.
- **volumes ./mysql/initdb:/docker-entrypoint-initdb.d:ro** — Run SQL once on first start. *Why:* auto-creates tables/data.
- **healthcheck** — Lets you see when MySQL is reachable.
- **api.build** — Build the API image from the local Dockerfile.
- **api.env_file/environment** — API reads DB settings from env vars (used in `app.py`).
- **api.ports "5000:5000"** — Map host 5000 → container 5000 for HTTP calls.
- **api.depends_on: db** — Start DB before API (note: doesn't wait for DB to be healthy).
- **restart: unless-stopped** — Auto-restart on reboot or crash.

### .env (environment variables)

- Plain key=value file that Compose loads automatically.
- *Why:* easy to change passwords, DB name, and app port without touching code.

### mysql/initdb/001_create_tables.sql

- Runs only the **first** time the MySQL container initializes its data directory.
- Creates `demo_db` and a simple `users` table, and inserts sample rows.

## 7) Classic Docker (without compose) — optional

Build the API image:

```bash
docker build -t demo-api:1.0 .
```

Start a MySQL container with a named volume and env vars:

```bash
docker volume create mysql_data
docker run -d --name demo-mysql \
  -p 3307:3306 \
  -e MYSQL_ROOT_PASSWORD=supersecret \
  -e MYSQL_DATABASE=demo_db \
  -e MYSQL_USER=demo_user \
  -e MYSQL_PASSWORD=demo_pass \
  -v mysql_data:/var/lib/mysql \
  -v $(pwd)/mysql/initdb:/docker-entrypoint-initdb.d:ro \
  mysql:8.0
```

Start the API and link it to the DB via a user-defined network:

```bash
docker network create demo-net
docker network connect demo-net demo-mysql

docker run -d --name demo-api \
  -p 5000:5000 \
  --env-file .env \
  --network demo-net \
  demo-api:1.0
```

Useful commands:

```bash
docker ps                     # List running containers
docker ps -a                  # All containers (including stopped)
docker images                 # Images on your machine
docker stop demo-api          # Stop a container
docker start demo-api         # Start it again
docker logs -f demo-api       # Follow a container's logs
docker exec -it demo-api sh   # Open a shell inside the container
docker rm demo-api            # Remove a stopped container
docker rmi demo-api:1.0       # Remove an image (when unused)
docker volume ls              # List volumes
docker volume inspect mysql_data
docker inspect demo-api       # See container details (env vars, mounts, networks)
```

## 8) Clean up

```bash
docker compose down -v   # removes containers and volumes for this project
docker volume ls         # verify 'mysql_data' is gone
```

---
**Why this setup works well for beginners**

- Clear separation: database and API are two containers.
- Teaches the essentials: images vs containers, ports, env vars, volumes, logs.
- Reproducible: `docker compose up --build -d` gets anyone to the same state.
