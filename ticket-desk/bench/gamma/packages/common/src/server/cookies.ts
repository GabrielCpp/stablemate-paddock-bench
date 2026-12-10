import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

function mac(value: string, secret: string): string {
  return createHmac("sha256", secret).update(value).digest("base64url");
}

export function newId(): string {
  return randomBytes(32).toString("base64url");
}

export function sign(value: string, secret: string): string {
  return `${value}.${mac(value, secret)}`;
}

export function unsign(signed: string | undefined, secret: string): string | undefined {
  if (!signed) {
    return undefined;
  }
  const at = signed.lastIndexOf(".");
  if (at < 1) {
    return undefined;
  }
  const value = signed.slice(0, at);
  const given = Buffer.from(signed.slice(at + 1));
  const expected = Buffer.from(mac(value, secret));
  if (given.length !== expected.length || !timingSafeEqual(given, expected)) {
    return undefined;
  }
  return value;
}
