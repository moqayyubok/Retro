FROM node:18

WORKDIR /app

# Copy package files first (if they exist)
COPY package*.json ./

# Install dependencies if package.json exists, otherwise skip
RUN if [ -f package.json ]; then npm install; else echo "No package.json found"; fi

COPY . .

EXPOSE 3000

CMD ["npm", "start"]