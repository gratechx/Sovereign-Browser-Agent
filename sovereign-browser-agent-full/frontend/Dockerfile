
FROM node:18-alpine
WORKDIR /app
COPY frontend/ /app/
RUN npm ci || npm install && npm run build
ENV PORT=3000
EXPOSE 3000
CMD ["npm","run","start"]
