# The identity provider the API verifies against on a developer's machine: Google's Firebase
# Auth emulator, which mints and signs tokens for a fake project with no credential.
#
# firebase-tools is pinned because the emulator's token shape is what the API verifies.

FROM node:22-alpine
RUN apk add --no-cache openjdk17-jre-headless
RUN npm install --global firebase-tools@13.35.1
WORKDIR /srv
COPY auth/firebase.json auth/.firebaserc auth/seed.mjs ./
EXPOSE 9099
ENTRYPOINT ["firebase", "emulators:start", "--only", "auth", "--project", "claims-api-example"]
