# Development image for the Compose stack. Staging and production run on Vercel.
FROM node:22-slim

ENV NEXT_TELEMETRY_DISABLED=1
RUN install -d -o node -g node /app
WORKDIR /app
USER node

COPY --chown=node:node package.json package-lock.json ./
RUN npm ci

COPY --chown=node:node . .

EXPOSE 3000
CMD ["npm", "run", "dev"]
