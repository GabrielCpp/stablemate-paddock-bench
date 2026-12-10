import * as client from "openid-client";
import type { AuthConfig } from "./config";

export interface TokenSet {
  accessToken: string;
  refreshToken?: string;
  expiresIn: number;
}

export interface LoginChecks {
  state: string;
  nonce: string;
  codeVerifier: string;
}

export interface OidcProvider {
  authorizationUrl(redirectUri: string, checks: LoginChecks): Promise<URL>;
  exchange(callbackUrl: URL, checks: LoginChecks): Promise<TokenSet>;
  refresh(refreshToken: string): Promise<TokenSet>;
}

export const scope = "openid profile email offline_access";

export async function challengeFor(codeVerifier: string): Promise<string> {
  return client.calculatePKCECodeChallenge(codeVerifier);
}

export function newChecks(): LoginChecks {
  return {
    state: client.randomState(),
    nonce: client.randomNonce(),
    codeVerifier: client.randomPKCECodeVerifier(),
  };
}

function toTokenSet(response: client.TokenEndpointResponse & client.TokenEndpointResponseHelpers): TokenSet {
  return {
    accessToken: response.access_token,
    refreshToken: response.refresh_token,
    expiresIn: response.expiresIn() ?? 900,
  };
}

export function swapOrigin(url: URL, from: string, to: string): URL {
  const source = new URL(from);
  if (url.origin !== source.origin) {
    return url;
  }
  const target = new URL(to);
  const swapped = new URL(url);
  swapped.protocol = target.protocol;
  swapped.host = target.host;
  return swapped;
}

export function createOidcProvider(config: AuthConfig): OidcProvider {
  let discovered: Promise<client.Configuration> | undefined;
  const configuration = () => {
    const issuer = new URL(config.issuer);
    const internal = config.internalUrl;
    const options: client.DiscoveryRequestOptions = {};
    if (issuer.protocol === "http:" || internal?.startsWith("http:")) {
      options.execute = [client.allowInsecureRequests];
    }
    const reroute: client.CustomFetch | undefined = internal
      ? (url, init) => fetch(swapOrigin(new URL(url), config.issuer, internal), init as RequestInit)
      : undefined;
    if (reroute) {
      options[client.customFetch] = reroute;
    }
    discovered ??= client.discovery(
      issuer,
      config.clientId,
      config.clientSecret ? { client_secret: config.clientSecret } : undefined,
      undefined,
      options,
    ).then((found) => {
      if (reroute) {
        found[client.customFetch] = reroute;
      }
      return found;
    });
    discovered.catch(() => {
      discovered = undefined;
    });
    return discovered;
  };
  return {
    async authorizationUrl(redirectUri, checks) {
      const built = client.buildAuthorizationUrl(await configuration(), {
        redirect_uri: redirectUri,
        scope,
        state: checks.state,
        nonce: checks.nonce,
        code_challenge: await challengeFor(checks.codeVerifier),
        code_challenge_method: "S256",
      });
      return config.browserUrl ? swapOrigin(built, config.issuer, config.browserUrl) : built;
    },
    async exchange(callbackUrl, checks) {
      const response = await client.authorizationCodeGrant(await configuration(), callbackUrl, {
        pkceCodeVerifier: checks.codeVerifier,
        expectedState: checks.state,
        expectedNonce: checks.nonce,
        idTokenExpected: true,
      });
      return toTokenSet(response);
    },
    async refresh(refreshToken) {
      return toTokenSet(await client.refreshTokenGrant(await configuration(), refreshToken));
    },
  };
}
