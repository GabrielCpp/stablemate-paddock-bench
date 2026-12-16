import { defineEnvVars } from "@sveltejs/kit/env";
import { building } from "$app/env";

function required(value) {
  if (!value && !building) throw new Error("is required");
  return value;
}

export const variables = defineEnvVars({
  VIEWER_URL: { schema: required, description: "address of the viewer's events API" },
  AUTH0_DOMAIN: { public: true, schema: required, description: "sign-in service of the page" },
  AUTH0_CLIENT_ID: { public: true, schema: required, description: "the page's client at the sign-in service" },
  AUTH0_AUDIENCE: { public: true, schema: required, description: "audience a token of the page is for" },
  LD_CLIENT_ID: { public: true, schema: required, description: "client id the page reads its flag with" },
  LD_BASE_URI: { public: true, schema: (value) => value, description: "flag service, when it is not LaunchDarkly" },
});
