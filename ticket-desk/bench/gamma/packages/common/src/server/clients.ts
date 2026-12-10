import { createClient, type Client, type Transport } from "@connectrpc/connect";
import { createGrpcTransport } from "@connectrpc/connect-node";
import { AssetService } from "@gamma/protobuf/asset";
import { AttachmentService } from "@gamma/protobuf/attachment";
import { AuditService } from "@gamma/protobuf/audit";
import { KnowledgeService } from "@gamma/protobuf/knowledge";
import { NotificationsService } from "@gamma/protobuf/notifications";
import { ReportingService } from "@gamma/protobuf/reporting";
import { SlaService } from "@gamma/protobuf/sla";
import { TicketService } from "@gamma/protobuf/ticket";
import { UserService } from "@gamma/protobuf/user";
import { serviceBaseUrl, type Env, type ServiceName } from "./config";

export interface Clients {
  ticket: Client<typeof TicketService>;
  user: Client<typeof UserService>;
  notifications: Client<typeof NotificationsService>;
  asset: Client<typeof AssetService>;
  sla: Client<typeof SlaService>;
  knowledge: Client<typeof KnowledgeService>;
  attachment: Client<typeof AttachmentService>;
  audit: Client<typeof AuditService>;
  reporting: Client<typeof ReportingService>;
}

export interface ClientOptions {
  env?: Env;
  transportFor?: (service: ServiceName) => Transport;
}

const sharedTransports = new Map<string, Transport>();

function sharedTransport(baseUrl: string): Transport {
  let transport = sharedTransports.get(baseUrl);
  if (!transport) {
    transport = createGrpcTransport({ baseUrl });
    sharedTransports.set(baseUrl, transport);
  }
  return transport;
}

export function withBearer(base: Transport, token: string): Transport {
  const authorize = (header?: HeadersInit): Headers => {
    const headers = new Headers(header);
    headers.set("authorization", `Bearer ${token}`);
    return headers;
  };
  return {
    unary: (method, signal, timeoutMs, header, input, contextValues) =>
      base.unary(method, signal, timeoutMs, authorize(header), input, contextValues),
    stream: (method, signal, timeoutMs, header, input, contextValues) =>
      base.stream(method, signal, timeoutMs, authorize(header), input, contextValues),
  };
}

export function createClients(token: string, options: ClientOptions = {}): Clients {
  const env = options.env ?? process.env;
  const transportFor =
    options.transportFor ?? ((service: ServiceName) => sharedTransport(serviceBaseUrl(service, env)));
  const transport = (service: ServiceName) => withBearer(transportFor(service), token);
  return {
    ticket: createClient(TicketService, transport("ticket")),
    user: createClient(UserService, transport("user")),
    notifications: createClient(NotificationsService, transport("notifications")),
    asset: createClient(AssetService, transport("asset")),
    sla: createClient(SlaService, transport("sla")),
    knowledge: createClient(KnowledgeService, transport("knowledge")),
    attachment: createClient(AttachmentService, transport("attachment")),
    audit: createClient(AuditService, transport("audit")),
    reporting: createClient(ReportingService, transport("reporting")),
  };
}
