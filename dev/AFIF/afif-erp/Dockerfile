# AFIF: runs next to the AFI data pool, on its Docker network, so database calls skip
# Docker Desktop's port proxy (slow and unreliable on Windows).
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY db ./db
COPY src ./src
COPY public ./public
USER node
EXPOSE 3300
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:3300/ || exit 1
CMD ["node", "src/server.js"]
