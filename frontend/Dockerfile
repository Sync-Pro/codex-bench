FROM node:20-alpine
WORKDIR /app
COPY frontend/package.json /app/package.json
RUN npm install
COPY . /app
WORKDIR /app/frontend
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
