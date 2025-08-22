@echo off
echo 🗑️  Stopping containers...
docker-compose down

echo 🧹 Removing database volume...
docker volume rm retrospective_mysql_data

echo 🔄 Starting fresh database...
docker-compose up -d db

echo ⏳ Waiting for database to be ready...
timeout /t 10 /nobreak > nul

echo 🚀 Starting all services...
docker-compose up --build

echo ✅ Database reset complete!