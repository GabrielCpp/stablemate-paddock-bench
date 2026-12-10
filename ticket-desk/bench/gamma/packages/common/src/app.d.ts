import type { AppLocals } from "./server/hook";

declare global {
  namespace App {
    interface Locals extends AppLocals {}
  }
}

export {};
