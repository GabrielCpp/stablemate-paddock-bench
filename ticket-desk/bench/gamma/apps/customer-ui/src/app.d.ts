import type { AppLocals } from "@gamma/common/server";

declare global {
  namespace App {
    interface Locals extends AppLocals {}
  }
}

export {};
