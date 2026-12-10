import { Code, ConnectError } from "@connectrpc/connect";
import { error, fail, redirect, type ActionFailure } from "@sveltejs/kit";

export function statusFor(code: Code): number {
  switch (code) {
    case Code.InvalidArgument:
    case Code.OutOfRange:
      return 400;
    case Code.Unauthenticated:
      return 401;
    case Code.PermissionDenied:
      return 403;
    case Code.NotFound:
      return 404;
    case Code.AlreadyExists:
    case Code.Aborted:
    case Code.FailedPrecondition:
      return 409;
    case Code.ResourceExhausted:
      return 429;
    case Code.Unavailable:
      return 503;
    case Code.DeadlineExceeded:
      return 504;
    default:
      return 500;
  }
}

function connectError(cause: unknown): ConnectError | undefined {
  return cause instanceof ConnectError ? cause : ConnectError.from(cause);
}

export function rethrowAuth(cause: unknown): void {
  if (cause instanceof ConnectError && cause.code === Code.Unauthenticated) {
    redirect(302, "/auth/login");
  }
}

export function raise(cause: unknown): never {
  if (cause instanceof ConnectError) {
    rethrowAuth(cause);
    error(statusFor(cause.code), cause.rawMessage || cause.message);
  }
  throw cause;
}

export async function call<T>(call: Promise<T>): Promise<T> {
  try {
    return await call;
  } catch (cause) {
    return raise(cause);
  }
}

export async function optional<T, F = T>(call: Promise<T>, fallback: F): Promise<T | F> {
  try {
    return await call;
  } catch (cause) {
    rethrowAuth(cause);
    return fallback;
  }
}

export function failed(cause: unknown): ActionFailure<{ error: string }> {
  const converted = connectError(cause);
  if (!converted) {
    throw cause;
  }
  rethrowAuth(converted);
  return fail(statusFor(converted.code), { error: converted.rawMessage || converted.message });
}
