import { handleUpload } from "@gamma/common/server";
import type { RequestHandler } from "./$types";

export const POST: RequestHandler = (event) => handleUpload(event);
