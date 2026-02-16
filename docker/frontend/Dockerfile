# ============================================================================
# Multi-stage Dockerfile for React Frontend
# Stages: dependencies → dev (hot reload) → production (nginx)
# ============================================================================

# ============================================================================
# BASE STAGE - Install dependencies
# ============================================================================
FROM node:20-alpine as base

WORKDIR /app

# Copy package files
COPY frontend/package.json ./

# Install dependencies
RUN npm install --legacy-peer-deps

# ============================================================================
# DEV STAGE - Development with hot reload
# ============================================================================
FROM node:20-alpine as dev

WORKDIR /app

# Copy dependencies from base
COPY --from=base /app/node_modules ./node_modules

# Expose Vite dev server port
EXPOSE 5173

# Development command with hot reload
CMD ["npm", "run", "dev"]

# ============================================================================
# BUILDER STAGE - Build production bundle
# ============================================================================
FROM node:20-alpine as builder

WORKDIR /app

# Copy dependencies
COPY --from=base /app/node_modules ./node_modules

# Copy source code
COPY frontend/ ./

# Build production bundle
RUN npm run build

# ============================================================================
# PRODUCTION STAGE - Nginx serving static files
# ============================================================================
FROM nginx:alpine as production

# Copy custom nginx config
COPY docker/frontend/nginx.conf /etc/nginx/conf.d/default.conf

# Copy built files from builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Expose nginx port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# Nginx runs in foreground by default
CMD ["nginx", "-g", "daemon off;"]
