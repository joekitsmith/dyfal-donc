# syntax=docker/dockerfile:1
FROM node:26.13.1-trixie-slim AS base

ENV npm_config_store_dir=/pnpm/store \
    NEXT_TELEMETRY_DISABLED=1

# Node 26 no longer bundles Corepack, which installs the pnpm version in package.json
RUN npm install --global corepack@0.36.0 && corepack enable

WORKDIR /app


FROM base AS dependencies

COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN --mount=type=cache,id=pnpm-store,target=/pnpm/store \
    pnpm install --frozen-lockfile


FROM dependencies AS build

COPY . .
RUN pnpm build


FROM node:26.13.1-trixie-slim AS run

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    HOSTNAME=0.0.0.0 \
    PORT=3000

RUN rm -rf /usr/local/lib/node_modules /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack

WORKDIR /app

COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
COPY --from=build /app/public ./public

USER 10001:10001

EXPOSE 3000
CMD ["node", "server.js"]
