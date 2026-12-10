FROM node:24-alpine AS build
WORKDIR /repo
RUN corepack enable
COPY . .
RUN yarn install --immutable
ARG APP
RUN yarn workspace @gamma/${APP} run build
RUN yarn workspaces focus @gamma/${APP} --production

FROM node:24-alpine
ARG APP
WORKDIR /srv
ENV NODE_ENV=production PORT=3000 HOST=0.0.0.0 BODY_SIZE_LIMIT=15M
COPY --from=build /repo/node_modules ./node_modules
COPY --from=build /repo/apps/${APP}/build ./build
COPY --from=build /repo/apps/${APP}/package.json ./package.json
USER node
EXPOSE 3000
CMD ["node", "build"]
