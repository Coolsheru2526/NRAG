# Frontend Contract: Platform Foundation

## Route groups

| Route group | Routes | Authentication behavior |
|---|---|---|
| Public | `/sign-in`, `/health` | Render without session |
| Protected | `/workspace`, `/workspace/tenants`, `/workspace/documents`, `/workspace/conversations`, `/workspace/audit` | Redirect to sign-in when no valid session exists |

## Authentication state

```text
AuthState:
  status: loading | anonymous | authenticated
  user: SafeUser | null
  activeTenant: SafeTenant | null
  role: TenantRole | PlatformRole | null
  permissions: string[]
```

The frontend stores no password, session token, password hash, or cross-tenant record in
browser application state. The session cookie remains inaccessible to JavaScript.

## API client requirements

- Serialize Pydantic-compatible request types and validate success/error envelopes.
- Send the credentialed session cookie and CSRF token for protected operations.
- Normalize 401 to an anonymous state and route to sign-in.
- Display safe 403/404 states without revealing whether a different tenant owns the resource.
- Preserve request IDs for support and correlation without displaying raw backend traces.
- Expose generic connectivity, validation, conflict, and rate-limit messages.

## Protected layout

The protected server layout loads the session contract before rendering tenant navigation. It
provides:

- Active tenant name and an authorized tenant switcher
- Role-aware navigation entries
- Sign-out action
- A global safe error boundary
- Accessible loading, empty, error, and permission-denied states

Unauthorized route entries are absent from primary navigation and remain rejected by the
backend if directly requested.

## Component foundation

Required accessible components:

- Sign-in form
- Tenant switcher
- Workspace shell and skip link
- Button, input, select, dialog, table, badge, toast, skeleton, and pagination
- Form validation summaries with associated labels and descriptions
- Confirmation dialog for deactivation, revocation, and destructive transitions

## Generated types

TypeScript domain types are generated from or checked against the backend OpenAPI contract.
The minimum checked types are:

- `SafeUser`, `SafeTenant`, `Principal`, and `Permission`
- `DocumentSummary`, `IngestionJobSummary`
- `ConversationSummary`, `Message`
- `AuditEventSummary`
- `ApiEnvelope`, `PaginatedEnvelope`, and `ApiError`
- `PageQuery` and entity-specific allow-listed filter maps

## Frontend security

- Never derive authorization solely from rendered permissions or hidden routes.
- Never accept arbitrary resource or tenant identifiers as evidence of access.
- Never interpolate response content into HTML.
- Never place secrets, tokens, full audit context, or unrestricted source/message content into
  logs or browser storage.
- Revalidate the session on sensitive navigation and after tenant switching or revocation.
