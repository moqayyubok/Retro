# Retro — Agile Retrospective Platform

A secure, real-time team collaboration platform designed for cross-functional agile teams to run retrospective sessions. Built with a Django REST API backend and a React/TypeScript frontend, containerised with Docker.

## The Problem

Existing collaboration tools were sluggish under load, with response times exceeding 2 seconds, which disrupted team flow during time-sensitive retrospective sessions.

## The Result

Achieved a **60% reduction in response times** (from 2.1s down to 0.8s) by optimising database queries and implementing a Redis caching layer.

---

## Features

- **Real-time Collaboration:** WebSocket support via Django Channels for live updates during retrospective sessions.
- **Team & Board Management:** Create teams, boards, and notes with full CRUD operations.
- **Authentication:** Secure custom-user authentication using Django REST Framework token auth.
- **Redis Caching:** High-performance caching layer for frequently accessed data.
- **REST API:** Clean, well-documented RESTful API with Django REST Framework.
- **Dockerised:** Full Docker Compose setup for both development and production environments.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python, Django 4.2+, Django REST Framework |
| **Frontend** | React 18, TypeScript, Material UI, React Query, Axios |
| **Database** | MySQL |
| **Caching** | Redis |
| **Real-time** | Django Channels, Channels Redis |
| **Auth** | Django REST Framework token auth, custom Django user model |
| **Containerisation** | Docker, Docker Compose |
| **Server** | Gunicorn |

---

## Getting Started

### Prerequisites

- Docker and Docker Compose installed
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/moqayyubok/Retro.git
   cd Retro
   ```

2. **Start the development environment:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: `http://localhost:3000`
   - Backend API: `http://localhost:8000/api/`

### Production Deployment

```bash
docker-compose -f docker-compose.prod.yml up --build -d
```

---

## Project Structure

```
Retro/
├── backend/
│   ├── authentication/    # User auth module
│   ├── boards/            # Retrospective boards
│   ├── notes/             # Board notes/cards
│   ├── teams/             # Team management
│   ├── retro_system/      # Django project settings
│   ├── Dockerfile
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/               # React TypeScript source
│   ├── public/
│   ├── Dockerfile
│   ├── package.json
│   └── tailwind.config.js
├── docker-compose.yml         # Development config
├── docker-compose.prod.yml    # Production config
└── README.md
```

---

## License

No LICENSE file is currently included. Suggested license: MIT.

---

## Author

**Qayyum Bokhari** — [Portfolio](https://resume-website-theta-blue.vercel.app/) | [LinkedIn](https://www.linkedin.com/in/mohammad-bokhari-aa99701a6/)
