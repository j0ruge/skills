# Zitadel Management API — Cheatsheet (v4)

This is a working reference for the REST endpoints we actually use in a typical IdP integration: org/project/role/app provisioning, user management, and grant lifecycle. Each section gives the exact path, method, body shape, and the gotcha that bit us when we first wrote it.

> **For new code on Zitadel v4: prefer the v2 service surface.** This cheatsheet documents the v1 endpoints actually exercised by `assets/bootstrap-zitadel.ts` and similar working bootstraps — they keep working in v4 and are useful when you need a quick paste-able cURL. For greenfield work or refactors, see `api-v1-to-v2-mapping.md` for the v2 (Connect protocol) equivalents, payload diffs (`firstName/lastName` → `givenName/familyName`, `userName` → `username`, `pt-BR` → `pt`), and the contextual `orgId` move from header into body. v1 is not deprecated in v4 — mixing v1 and v2 calls in the same script is fine.

All examples assume:

- `ZITADEL_API_URL=http://127.0.0.1.sslip.io:8080` (use the external domain literally — see `docker-compose-bootstrap.md §3`).
- A bearer token from an IAM_OWNER service account (the PAT at `/current-dir/admin.pat`, see `docker-compose-bootstrap.md §1`).
- `Content-Type: application/json` on all mutating calls.

```http
Authorization: Bearer ${PAT}
Content-Type: application/json
```

When operating on resources scoped to an org, also send:

```http
x-zitadel-orgid: <numeric orgId, NOT the domain tenantId>
```

See `tenant-org-mapping.md` for why this distinction matters.

---

## Sumário

- [API surface — three coexisting families](#api-surface--three-coexisting-families)
- [Create an organization](#create-an-organization)
- [Create a project](#create-a-project)
- [Create project roles](#create-project-roles)
- [Renaming a project role](#renaming-a-project-role)
  - [The alias is what makes the schedule yours](#the-alias-is-what-makes-the-schedule-yours)
- [Create an OIDC application](#create-an-oidc-application)
- [Create a human user](#create-a-human-user)
- [Seed an admin user (bootstrap-time)](#seed-an-admin-user-bootstrap-time)
- [Prove a user's password without a browser (Session API v2)](#prove-a-users-password-without-a-browser-session-api-v2)
- [Provision real accounts by script](#provision-real-accounts-by-script)
- [Re-reading bootstrap output after volume reset](#re-reading-bootstrap-output-after-volume-reset)
- [Login policy tweaks (instance-wide UX)](#login-policy-tweaks-instance-wide-ux)
  - [`mfaInitSkipLifetime: "0s"` — disable the MFA setup re-prompt](#mfainitskiplifetime-0s--disable-the-mfa-setup-re-prompt)
  - [`loginV2.required: false` — use the bundled Login UI v1](#loginv2required-false--use-the-bundled-login-ui-v1)
  - [Instance lockout policy — lock after N wrong passwords](#instance-lockout-policy--lock-after-n-wrong-passwords)
- [Token lifetimes (instance-wide)](#token-lifetimes-instance-wide)
- [User grants (assign / revoke project roles)](#user-grants-assign--revoke-project-roles)
  - [Read-only PAT: a backend that only reads grants](#read-only-pat-a-backend-that-only-reads-grants)
- [Change an existing user's language](#change-an-existing-users-language)
- [Working bootstrap reference](#working-bootstrap-reference)
- [Rate limiting and pagination](#rate-limiting-and-pagination)
- [v3 → v4 breaking changes worth knowing](#v3--v4-breaking-changes-worth-knowing)
- [v2.66 → v4 upgrade?](#v266--v4-upgrade)
- [Going further](#going-further)

## API surface — three coexisting families

Zitadel has been migrating from v1 (legacy, gRPC + REST gateway) to v2 (gRPC-Connect with native JSON). Both are live and you'll mix them. Quick guide:

| Path prefix | When to use |
|-------------|-------------|
| `/admin/v1/...` | Instance-level operations (search orgs, configure SMTP, audit log retention). |
| `/management/v1/...` | Most org-scoped operations: projects, roles, apps, users, grants. |
| `/auth/v1/...` | Authenticated user's own resources (`/users/me`, change own password). The app's everyday token gets `401` here: it needs one more scope, see `token-validation.md` §"Calling Zitadel's own API as the signed-in user". |
| `/zitadel.<service>.v2.<Service>/<Method>` | v2 Connect-protocol RPCs. Use them when v1 forces you into awkward flows (notably `OrganizationService.AddOrganization` to create an org without a human admin). Same auth headers, same JSON content type. |
| `/v2/...` | v2 REST transcoding. Some services expose this; coverage is uneven. When in doubt try the Connect path first. |

The OpenAPI / proto definitions are at <https://zitadel.com/docs/apis/introduction>.

---

## Create an organization

**Trap**: `POST /admin/v1/orgs/_setup` requires a `human` admin user in the body — it's a guided onboarding flow that creates org + admin in one step. If you already have an instance-level service account (which you do after FirstInstance setup), you do NOT want to create another admin per org. Use the v2 endpoint instead.

```http
POST /zitadel.org.v2.OrganizationService/AddOrganization
Authorization: Bearer ${PAT}
Content-Type: application/json

{ "name": "ACME" }
```

Response:

```json
{
  "details": { "sequence": "4", "changeDate": "...", "resourceOwner": "100000000000000001" },
  "organizationId": "100000000000000001"
}
```

Save `organizationId` — it's the value you'll send in `x-zitadel-orgid` for everything else.

To find an existing org by name (idempotent bootstrap):

```http
POST /admin/v1/orgs/_search
Content-Type: application/json

{ "queries": [{ "nameQuery": { "name": "ACME", "method": "TEXT_QUERY_METHOD_EQUALS" } }] }
```

---

## Create a project

```http
POST /management/v1/projects
x-zitadel-orgid: ${orgId}

{
  "name": "ERP-Acme",
  "projectRoleAssertion": true,
  "projectRoleCheck": false,
  "hasProjectCheck": false
}
```

`projectRoleAssertion: true` is what makes role claims appear in the access token (`urn:zitadel:iam:org:project:roles`). Without it, your backend's role-based authorization will receive empty role lists.

Search by name:

```http
POST /management/v1/projects/_search
x-zitadel-orgid: ${orgId}

{ "queries": [{ "nameQuery": { "name": "ERP-Acme", "method": "PROJECT_NAME_QUERY_METHOD_EQUALS" } }] }
```

Note the `method` enum is `PROJECT_NAME_QUERY_METHOD_EQUALS`, not `TEXT_QUERY_METHOD_EQUALS`. Each search endpoint defines its own enum — copy from the docs, don't guess.

---

## Create project roles

```http
POST /management/v1/projects/{projectId}/roles
x-zitadel-orgid: ${orgId}

{ "roleKey": "inventory.operator", "displayName": "Operator", "group": "inventory" }
```

`roleKey` is what appears in JWT claims. Pick a stable convention (we use `<context>.<role>` like `inventory.operator`, `inventory.admin`) and validate it in your backend with a regex — otherwise typos will yield silent role-assignment failures.

List existing roles:

```http
POST /management/v1/projects/{projectId}/roles/_search
x-zitadel-orgid: ${orgId}

{}
```

---

## Renaming a project role

> This section owns the **API calls**. For running the migration across
> environments — declaring the role before creating it, turning step 2 into an
> idempotent tool instead of a `PUT` per user, and tracking which environment is
> where — see `role-migration.md`.

The key is the one field you cannot change. `UpdateProjectRole` (v1 `PUT /management/v1/projects/{p}/roles/{roleKey}`, v2 `ProjectService/UpdateProjectRole`) accepts `displayName` and `group`, and upstream states plainly that the key is not editable — to change it you remove the role and create a new one. Since the key is what lands in `urn:zitadel:iam:org:project:roles`, that makes a rename a migration of every token in flight, not an edit.

Do it in this order, which is reversible until the last step:

```http
# 1. Create the new key. The bootstrap is additive, so this is also what you
#    add to the declarative YAML — keep the old entry for now.
POST /management/v1/projects/{projectId}/roles
x-zitadel-orgid: ${orgId}
{ "roleKey": "quote.consultor", "displayName": "Consultor", "group": "quote" }

# 2. Grant it to everyone who holds the old key. Quirk 8's global search first,
#    then PUT the UNION — roleKeys REPLACES the set, it does not merge.
POST /management/v1/users/grants/_search
{ "queries": [ { "roleKeyQuery": { "roleKey": "quote.cotador" } } ] }

PUT /management/v1/users/{userId}/grants/{grantId}
{ "roleKeys": ["inventory.admin", "quote.admin", "quote.consultor"] }

# 3. Drop the old key from those grants — the same PUT, minus the old entry.
#    ⚠️ ONLY after the alias-aware build is serving in THIS environment (below).
# 4. Delete the old role, and remove it from the YAML in the same change.
DELETE /management/v1/projects/{projectId}/roles/{roleKey}
```

Steps 1 and 2 add; steps 3 and 4 remove. Running them in that order means the first surprise costs a re-check instead of an outage, and a rollback is the `PUT` from step 2 again.

⚠️ **Do not collapse 2 and 3 into one `PUT`.** They are the same endpoint with the same body shape, and the natural thing to write is a single call carrying the final desired set — which is precisely the outage. Step 2 is safe in any order relative to the deploy; step 3 is not (next section). Keeping them apart is what puts the deploy between them.

### The alias is what makes the schedule yours

Steps 1–4 are operator work, done per environment, often in a repository that is not the app's. If the app only accepts the new key, its deploy and that migration become an ordering dependency nobody declared — and getting it wrong answers `401` for every user at once, with a message that never mentions the IdP.

Have the app accept **both** keys while the migration runs, normalizing to the new one at the two places that read the claim:

```ts
// backend: after stripping the `<prefix>.` from urn:zitadel:iam:org:project:roles
function deriveRole(roles: string[]): Role | null {
  if (roles.includes("admin")) return "admin";
  if (roles.includes("consultor") || roles.includes("cotador")) return "consultor"; // alias
  return null;
}
```

#### What the alias does NOT buy: step 3 still has an order

The alias ships **inside the app**. Until that build is serving in a given environment, it does not exist there — so step 3, which withdraws the old key, hands those users a grant containing only a key the running binary has never heard of. Same `401 role_nao_reconhecida`, except now it is aimed at exactly the people the operator just touched, one environment at a time, which reads like "those specific users are broken" rather than "we deployed in the wrong order".

So the honest statement of the ordering is per-step, not per-migration:

| Step | Safe before the deploy? |
| --- | --- |
| 1 — create the new role | yes |
| 2 — grant the new key (union) | yes — both keys authenticate |
| 3 — withdraw the old key | **no** — requires the alias-aware build serving *in that environment* |
| 4 — delete the role | no — after 3 everywhere |

If an operator genuinely has to demote someone before the deploy lands, the escape is to keep the legacy key in the union (`["quote.consultor", "quote.cotador"]`) and come back for it after — not to skip the deploy.

⚠️ This is worth writing down because the un-qualified version of this recipe produced a real migration runbook with step 3 ahead of the deploy, and it took a PR reviewer to catch it — the ordering hazard is invisible from the API, which happily accepts either call at any time.

Two properties are worth stating, because both were learned the expensive way:

- **Give the alias a removal date and a test that names it.** It is dead code the day the old key is gone from the last environment, and dead code with no expiry is how a two-name role becomes permanent.
- **Keep a negative case next to it.** An alias written as "anything unknown → the new role" passes every positive test and silently promotes a token carrying some other product's role. The test that matters is the one asserting an unknown key still fails closed.

⚠️ Read-model normalization is a separate question from the claim. If you persist the role inside event payloads or audit rows, those rows keep the old key forever — normalize them **on read** (one literal in the serializer) rather than migrating the data, unless something actually queries by that column.

## Create an OIDC application

This is the most quirk-laden endpoint. Use it for SPAs (PKCE), backends (client credentials), and native apps. The fields differ per `appType`.

**SPA with PKCE** (typical Auth Code + PKCE flow):

```http
POST /management/v1/projects/{projectId}/apps/oidc
x-zitadel-orgid: ${orgId}

{
  "name": "inventory-web",
  "redirectUris": [
    "http://localhost:5173/auth/callback",
    "http://localhost:5173/silent-renew"
  ],
  "responseTypes": ["OIDC_RESPONSE_TYPE_CODE"],
  "grantTypes": ["OIDC_GRANT_TYPE_AUTHORIZATION_CODE", "OIDC_GRANT_TYPE_REFRESH_TOKEN"],
  "appType": "OIDC_APP_TYPE_USER_AGENT",
  "authMethodType": "OIDC_AUTH_METHOD_TYPE_NONE",
  "postLogoutRedirectUris": ["http://localhost:5173/login", "http://localhost:5173/"],
  "version": "OIDC_VERSION_1_0",
  "devMode": true,
  "accessTokenType": "OIDC_TOKEN_TYPE_JWT",
  "accessTokenRoleAssertion": true,
  "idTokenRoleAssertion": true,
  "idTokenUserinfoAssertion": true,
  "clockSkew": "5s",
  "loginVersion": { "loginV1": {} }
}
```

**Quirks**:

- `clockSkew` is bounded `[0s, 5s]`. Anything larger returns `400 invalid AddOIDCAppRequest.ClockSkew`. Don't confuse this with the **client-side** `clockTolerance` you pass to `jose.jwtVerify` (that one is your backend's tolerance for clock drift while validating tokens — typically 30s).
- `accessTokenType: OIDC_TOKEN_TYPE_JWT` makes access tokens JWTs that you can verify locally with the JWKS. The default is opaque tokens that require introspection. JWT is faster (no roundtrip) but cannot be revoked mid-lifetime — pick deliberately.
- `accessTokenRoleAssertion: true` is required for role claims to ride in the access token. Without it your backend will see no roles even though they're correctly assigned.
- `redirectUris` are matched **literally** (FR-018 in our spec). `http://localhost:5173/cb` ≠ `http://localhost:5173/cb/`. Get this right or login redirects fail with cryptic errors.
- **Always include the silent-renew URI** (`/silent-renew` in `react-oidc-context`, equivalents elsewhere). Without it, every `automaticSilentRenew` request returns `400` and your SPA loops forever in "verifying session…". Adding it after the fact requires a `PUT /management/v1/projects/{p}/apps/{a}/oidc_config`, which **replaces the whole config** (Quirk 14): send the GET's full `oidcConfig` with the new URI, or an omitted field such as `loginVersion` resets with `200`. → `troubleshooting.md` for the full diagnostic and the GET → PUT → re-read recipe.
- `loginVersion: {loginV1: {}}` pins the OIDC client to the bundled Login UI v1. **Note**: this alone does NOT defeat the instance-level `loginV2.required` flag — see `troubleshooting.md §"Hosted UI returns 404"` for the instance-feature fix that you almost certainly also need.
- **Multi-app refactor caveat (quirk 23)**: se você evolui o bootstrap para ler `applications[].redirectUris` de um YAML declarativo, **env vars `OIDC_REDIRECT_URIS` / `OIDC_POST_LOGOUT_URIS` precisam DOMINAR o YAML** quando setadas — o `dev.sh` (LAN HTTPS) injeta hosts dinâmicos por IP que nunca estão no YAML estático. Ordem correta: `env explícito > YAML não-vazio > fallback hardcoded`. Em produção env é unset, YAML domina; em dev env vence. Sintoma se invertido: `redirect_uri missing in client configuration` no callback do Zitadel. → `troubleshooting.md §"redirect_uri missing in client configuration after multi-app refactor regression"`.
- **Idempotent re-runs of the bootstrap break** if you `PUT /management/v1/projects/{p}/apps/{a}/oidc_config` with a body that matches current state. Zitadel returns `400 COMMAND-1m88i {"message":"No changes"}`. Catch it as a no-op:

  ```typescript
  try {
    await api(`/management/v1/projects/${projectId}/apps/${appId}/oidc_config`, {
      method: 'PUT',
      body: JSON.stringify(oidcConfigPayload()),
    });
  } catch (err) {
    if (err instanceof Error && err.message.includes('COMMAND-1m88i')) {
      // No changes — already in sync. Idempotent no-op.
    } else {
      throw err;
    }
  }
  ```

  Without this guard, every second run of `bootstrap-zitadel.ts` halts with a misleading 400. The try/catch idiom carries over to the policy endpoints, but **the ID does not**: each policy has its own no-op ID, so a catch for `COMMAND-1m88i` alone rethrows them. The instance lockout policy answers `INSTANCE-0psjF` (measured, §"Instance lockout policy"); the instance login and password complexity policies answer `INSTANCE-5M9vdd` and `INSTANCE-9jlsf` (read in `internal/command/instance_policy_*.go` at `v4.15.0`, not measured).

**SPA tip**: pass the user's email as `extraQueryParams.login_hint` on `signinRedirect` — Zitadel uses it to pre-fill (or skip) the username step, eliminating the "type your email twice" UX. Library-specific:

```typescript
// react-oidc-context
oidc.signinRedirect({ extraQueryParams: { login_hint: email } });
```

Response includes the `appId`, `clientId`, and (for confidential apps) a `clientSecret` shown ONCE.

Search by name:

```http
POST /management/v1/projects/{projectId}/apps/_search
x-zitadel-orgid: ${orgId}

{ "queries": [{ "nameQuery": { "name": "inventory-web", "method": "APP_NAME_QUERY_METHOD_EQUALS" } }] }
```

---

## Create a human user

```http
POST /management/v1/users/human
x-zitadel-orgid: ${orgId}

{
  "userName": "user@example.com",
  "profile": {
    "firstName": "Given",
    "lastName": "Family",
    "displayName": "Given Family",
    "preferredLanguage": "pt-BR"
  },
  "email": { "email": "user@example.com", "isEmailVerified": true },
  "initialPassword": "OptionalForBootstrap-2026!"
}
```

**Quirks**:

- The body uses `profile.firstName` / `profile.lastName`. Older Zitadel docs and SDKs sometimes show `givenName` / `familyName` — those are rejected with `400`.
- `userName` must be present and ≥1 char. Using the email as username is conventional and avoids collisions.
- `email.isEmailVerified` defaults to `false`. If false, the user will be required to verify before logging in (which means hitting the SMTP-sent link).
- **`initialPassword` is the difference between user state `active` vs `initial`**. Without it, the user lands in state `initial` — and any attempt to `_deactivate` returns `404 COMMAND-ke0fw "User with state initial can only be deleted not deactivated"`. In production omit it (operator goes through invite flow); in tests/seeds set it explicitly.

Deactivate / reactivate:

```http
POST /management/v1/users/{userId}/_deactivate
x-zitadel-orgid: ${orgId}

{}
```

```http
POST /management/v1/users/{userId}/_reactivate
x-zitadel-orgid: ${orgId}

{}
```

---

## Seed an admin user (bootstrap-time)

Most bootstrap scripts (including `assets/bootstrap-zitadel.ts`) create org/project/roles/app but **do not** seed any human user. The Zitadel FirstInstance admin (`zitadel-admin@zitadel.<external-domain>`) exists but typically has no grant on your project — so you can't smoke-test login until you create a real user.

Run this two-step combo manually (or wrap it in your bootstrap):

```bash
PAT=$(cat <volume>/admin.pat)
ORG=<orgId>          # from bootstrap.json
PROJECT=<projectId>  # from bootstrap.json

# 1) Create the human user
CREATE=$(curl -sS -X POST "http://<external-domain>/v2/users/human" \
  -H "Authorization: Bearer $PAT" -H "x-zitadel-orgid: $ORG" -H 'Content-Type: application/json' \
  -d '{
    "username": "admin@example.com",
    "profile": {"givenName":"Admin","familyName":"Example","displayName":"Admin Example","preferredLanguage":"pt"},
    "email": {"email":"admin@example.com","isVerified":true},
    "password": {"password":"ChangeMe-2026!","changeRequired":false}
  }')
USERID=$(echo "$CREATE" | sed -n 's/.*"userId":"\([^"]*\)".*/\1/p')

# 2) Grant the project role
curl -sS -X POST "http://<external-domain>/management/v1/users/$USERID/grants" \
  -H "Authorization: Bearer $PAT" -H "x-zitadel-orgid: $ORG" -H 'Content-Type: application/json' \
  -d "{\"projectId\":\"$PROJECT\",\"roleKeys\":[\"inventory.admin\"]}"
```

**Notes**:

- `/v2/users/human` (v2 REST) accepts `givenName`/`familyName` (not `firstName`/`lastName` — that's the v1 `/management/v1/users/human` shape, see §"Create a human user"). The two endpoints have different field names; pick one consistently.
- **Connect-protocol twin:** `POST /zitadel.user.v2.UserService/AddHumanUser` takes the **same v2 body**, with the org as `organization: {orgId}` or in the `x-zitadel-orgid` header. ⚠️ A top-level `organizationId` is dropped in silence here: the call answers `200` and the user is born in the PAT's own org (Quirk 27; table in `api-v1-to-v2-mapping.md` §4). Read back `details.resourceOwner` with `GetUserByID`. Measured on v4.15.0 (2026-09-27; org field corrected 2026-12-22): one call with `{organization:{orgId}, username, profile:{givenName, familyName, displayName, preferredLanguage:"en"}, email:{email, isVerified:true}, password:{password, changeRequired:false}}` returned `{userId}` for a user already `USER_STATE_ACTIVE`, and the grant followed through `/zitadel.authorization.v2.AuthorizationService/CreateAuthorization` with `{userId, projectId, organizationId: <org that owns the project>, roleKeys:[…]}` (the user may live in a different org than the project).
- `preferredLanguage` is a **short** code in v2 (`pt`, `en`) — `pt-BR` is rejected with `400 LANG-…` (Quirk 22, `api-v1-to-v2-mapping.md`). Whatever you put here is what the user's `locale` claim will say (Quirk 53), so a seed that hardcodes `pt` makes every seeded account Portuguese.
- `email.isVerified: true` is required if you want the user to log in immediately without an SMTP-sent verification link.
- `password.changeRequired: false` skips the forced password-change wizard on first login. Useful for dev seeds; **never** for production users. The password must carry all four character classes (Quirk 39).
- Whitelist policies (e.g., `enforce-acme-email-whitelist`) intercept this call. If the user creation 422s, check your `pre_creation_user` Action.

---

## Prove a user's password without a browser (Session API v2)

A seeded or test account is only useful if its credential actually opens a session — and finding out inside a Playwright run costs a 20 s login timeout that reads like an IdP or redirect problem. The Session API answers the same question in one call, with no Login UI, no OIDC app and no redirect URI:

```bash
PAT=$(cat <volume>/admin.pat); API=http://<external-domain>
LOGIN=user@example.com   # the loginName; the password comes from wherever you stored it
# Build every body with `jq --arg` so the password never lands in argv or in your terminal.
SID=$(jq -n --arg u "$LOGIN" --arg pw "$PW" '{checks:{user:{loginName:$u}, password:{password:$pw}}}' \
  | curl -sS -X POST "$API/zitadel.session.v2.SessionService/CreateSession" \
      -H "Authorization: Bearer $PAT" -H 'Content-Type: application/json' -d @- \
  | jq -r '.sessionId // empty')
[ -n "$SID" ] && echo "password ok" || echo "password REJECTED"
# Clean up: the probe session is real, delete it.
jq -n --arg s "$SID" '{sessionId:$s}' \
  | curl -sS -X POST "$API/zitadel.session.v2.SessionService/DeleteSession" \
      -H "Authorization: Bearer $PAT" -H 'Content-Type: application/json' -d @- > /dev/null
```

- A `sessionId` back means the user exists, is active and the password matched. Anything else is a failure — read `.message` before assuming it was the password.
- It proves the **credential**, not the app: roles, redirect URIs and the `locale`/role claims are still the OIDC flow's business (→ Quirk 44 for the credential-free client check, Quirk 52 for the role loop).
- Measured on v4.15.0 (2026-09-27): used to validate a freshly created e2e account before the suite ran; the Playwright login that followed passed first time.
- **It works with a forced change pending, and does not consume it.** For an account created with `password.changeRequired: true`, the session opened (`201`) and `GET /v2/users/{userId}` still showed `human.passwordChangeRequired: true` afterwards, so a provisioning script can prove the temporary password it hands out. A wrong password answers `400 Password is invalid (COMMAND-3M0fs)`. Measured on v4.15.0 (2026-11-09).
- **Each wrong password is a strike under the lockout policy** (Quirk 58): prove only a password you have just set, never one its owner may already have changed.

---

## Provision real accounts by script

Creating people's accounts in a batch (managers, directors) differs from seeding a test user: the IdP may already hold some of them, through another app, and the passwords go to real people. The order below is what a throwaway run on v4.15.0 (2026-11-09) proved, with the accounts deleted afterwards.

1. **The PAT must belong to an instance member** (Quirk 57). An org-scoped PAT answers the email search with an empty `200` for accounts in other orgs. Probe before the first search, and stop on `403 No matching permissions found (AUTH-5mWD2)`:

   ```http
   POST /admin/v1/orgs/_search
   { "query": { "limit": 1000 } }
   ```

   When no admin PAT is reachable (the bootstrap PAT may live only as a CI secret), create a machine user with a PAT that expires in a few days, write the token straight to a `0600` file and never print it. These two calls answered `200`, in the org named by the header:

   ```http
   POST /management/v1/users/machine
   x-zitadel-orgid: ${orgId}

   { "userName": "provisioning-batch", "name": "Provisioning", "description": "one-off batch", "accessTokenType": "ACCESS_TOKEN_TYPE_BEARER" }
   ```

   ```http
   POST /management/v1/users/${machineUserId}/pats
   x-zitadel-orgid: ${orgId}

   { "expirationDate": "${expiresAt}" }
   ```

   `expiresAt` is an RFC 3339 instant a few days ahead. The response carries `tokenId` and `token`. The org membership (`POST /management/v1/orgs/me/members` with `{"userId": …, "roles": ["ORG_OWNER"]}`, also `200`) is the one that is **not** enough. Make the machine user an instance member with `IAM_OWNER` instead. The API call for that was not measured; the Console path was, in production on 2026-11-10: the instance's administrators page (pt-BR "Administradores", `/ui/console/instance/members`), "Adicionar um Administrador", role `IAM_OWNER`. With that PAT the org probe above listed 2 orgs, and the batch created 4 accounts and added a role by union to 2 more. The page opens only for an instance member: in a dev instance, an account with no instance role that opened `/ui/console/instance/members` landed on the Console home, with no error. Who holds an instance role, with no PAT: `SELECT u.username, m.roles FROM projections.instance_members4 m JOIN projections.users14 u ON u.id = m.user_id AND u.instance_id = m.instance_id`.

   When the batch is done, `DELETE /v2/users/${machineUserId}` answered `200`, and the `GET` then `404`. Deactivating keeps the account on record instead: in production, the machine user's own PAT answered `200` to `POST /v2/users/${machineUserId}/deactivate` (empty JSON body), and the next call with that PAT got `401`; the projection then read state `2`. The user stays an instance member, inactive. Reactivating it brings the account back, but not its PATs: they are dead for good (Quirk 63), so the next batch generates a new one.

   **Send the PAT from a file, too, never as an argument.** A `curl -H "Authorization: Bearer $PAT"` puts the token in the process list and in any tool transcript that records the command. Build a header file once, `0600`, pass it with `-H @file`, and delete it when the batch ends:

   ```bash
   umask 077; H=$(mktemp)
   printf 'Authorization: Bearer %s\n' "$(tr -d '[:space:]' < "$PAT_FILE")" > "$H"
   curl -s -o /dev/null -w '%{http_code}\n' -H @"$H" "$IDP/v2/users/$USER_ID"
   rm -f "$H"
   ```

   The `tr` drops the newline that pasting into the token file adds. Measured 2026-11-19 on v4.15.0: the `DELETE /v2/users` and the `GET` of step 3 answered `200` and `404` this way.

2. **Generate the temporary password to the policy the instance reports, and check it before sending** (Quirk 39). Every class has its own error id, so a check before the call turns a generator regression into a refusal, instead of a `400` in the middle of the batch:

   ```http
   GET /v2/settings/password/complexity
   ```

   It returns `{"settings": {"minLength": "8", "requiresUppercase": true, "requiresLowercase": true, "requiresNumber": true, "requiresSymbol": true, …}}`. `minLength` is a **string** in v2. The v1 twin (`GET /management/v1/policies/password/complexity`) names the flags `hasUppercase`, `hasLowercase`, `hasNumber` and `hasSymbol`.

3. **Search by email before creating**, with `TEXT_QUERY_METHOD_EQUALS_IGNORE_CASE`.
   - **When the list's e-mails were derived from names**, the exact search cannot see the person's existing account under another spelling (Quirk 60). Confirm each address where the person receives mail, and run the census by name stem from the projections (`troubleshooting.md §"The bootstrap logs reuse for everything"`) for every row before creating.
   - **An account the person made by self-registration** lives in the instance's default org, in state `6`, unverified and with no grant (Quirk 62). Only the instance-member PAT of step 1 can find it (Quirk 57). Roles alone do not let the person in: the code screen comes from the unverified e-mail, not from the grants. Delete it, then create the account in the project's org with the same e-mail. First prove, with no PAT, that nobody used it: zero rows for its `user_id` in `projections.user_grants5` and in `projections.sessions8`, and a `change_date` equal to its `creation_date` in `projections.users14`. Then `DELETE /v2/users/${userId}`: it answered `200`, and the `GET` then `404`. The username (the e-mail) is free again, and step 4 creates the new account with it. Measured 2026-11-19 on a v4.15.0 staging instance.
   - **More than one match:** stop (Quirk 54).
   - **One match:** do not create. Add the roles to the existing grant by union, never replacing the other apps' roles (§"User grants", Quirk 55). Leave the password alone, and do not probe it (Quirk 58).
   - **One match, and the person never logged in:** an old account with no password login belongs to someone who does not know the password, and the batch leaves passwords alone. Count the logins read-only in `eventstore.events2`, split by the event's `creator`. Every Session API check writes `user.human.password.check.succeeded`, the batch's own proof of step 4 included, so a raw count reads `1` for an account nobody used. The proof's creator is the provisioning machine user; a login through Login v1 is `LOGIN`. Never select the `payload`: the one of `user.human.password.changed` carries the password hash. The suffixes are the v4.15.0 ones (Quirk 61), and the SQL goes in a file to `docker exec -i -e PGOPTIONS='-c default_transaction_read_only=on' <postgres-idp-ctr> psql -U zitadel -d zitadel`:

     ```sql
     select u.username,
            count(*) filter (where e.event_type = 'user.human.password.check.succeeded' and e.creator <> m.id) as logins,
            count(*) filter (where e.event_type = 'user.human.password.changed' and e.creator <> m.id) as changes,
            count(*) filter (where e.event_type = 'user.human.password.changed' and e.creator = m.id) as resets
       from projections.users14 u
       join projections.users14 m on m.instance_id = u.instance_id and m.username = 'provisioning-batch'
       left join eventstore.events2 e
         on e.aggregate_id = u.id and e.instance_id = u.instance_id and e.aggregate_type = 'user'
      where u.username in ('<email>')
      group by 1;
     ```

     No row at all means the machine user has another username. With `logins` and `resets` at `0`, give a temporary password with a forced change, generated and stored as in steps 2 and 4: `POST /v2/users/${userId}/password` with `{"newPassword": {"password": "…", "changeRequired": true}}`. It answered `200`, the re-read showed `passwordChangeRequired`, and the stored value passed the Session API. The reset and its proof are the machine user's too, so the account then reads `resets` `1` and `logins` `0` until the person logs in: do not reset it again, or the password they received stops working. Measured 2026-11-25 on a v4.15.0 production instance, read-only: five accounts the batch created read `0` logins, each with one check by the machine user a second after its creation; an account with two Login v1 logins, both with creator `LOGIN`, read `2`; the reset account read `0` logins and `1` reset. A time window after the creation, in place of the creator, would also drop a real login made inside it.

4. **Create, then prove in the destination**, in this order:
   - Create with `username` equal to the email (Quirk 33), `email.isVerified: true` when the instance has no SMTP (Quirk 35) and `password.changeRequired: true`.
   - Store the temporary password where its owner will get it.
   - Grant the roles.
   - Prove the **stored** value through the Session API (§"Prove a user's password without a browser").
   - Re-read the account with `GET /v2/users/${userId}`: verified, change pending, language. Right after the create it already returned the new values (Quirk 56).

   Storing before the grant means a failure leaves an account whose password someone has, rather than one nobody can open. A second run then finds every account and writes nothing.

---

## Re-reading bootstrap output after volume reset

A `docker compose down -v` (or any "reset Zitadel" workflow) wipes the IdP database and the next boot regenerates **all** numeric IDs: `orgId`, `projectId`, `clientId`, even `appId`. Anything in your stack that cached the old IDs starts misbehaving silently — most painfully, JWT validation on the backend fails 100% with `aud` mismatch, and the SPA goes into a silent-renew storm (see `troubleshooting.md §"401 storm with apparently-valid JWT"`).

**The rule**: never hardcode IDs from the bootstrap output anywhere. Always re-derive on every boot.

The bootstrap script writes a JSON like this each run (the actual path varies — search where your CI / dev script invokes the bootstrap):

```json
{
  "orgId": "100000000000000006",
  "projectId": "100000000000000007",
  "appId": "100000000000000008",
  "clientId": "100000000000000009",
  "redirectUris": ["..."]
}
```

Pipe it into your dev launcher / deploy step before starting the backend or the frontend dev server:

```bash
JSON="infra/docker/zitadel/local/bootstrap.json"
PROJECT_ID="$(jq -r .projectId "$JSON")"
CLIENT_ID="$(jq -r .clientId "$JSON")"

# Backend — audience MUST be the projectId, not the clientId
sed -i "s|^AUTH_AUDIENCE=.*|AUTH_AUDIENCE=${PROJECT_ID}|" packages/backend/.env
sed -i "s|^OIDC_AUDIENCE=.*|OIDC_AUDIENCE=${PROJECT_ID}|" packages/backend/.env

# SPA
sed -i "s|^VITE_OIDC_CLIENT_ID=.*|VITE_OIDC_CLIENT_ID=${CLIENT_ID}|" .env.local
```

Equivalent in Docker Compose:

```yaml
services:
  backend:
    environment:
      AUTH_AUDIENCE: ${PROJECT_ID:?run load-bootstrap.sh first}
```

…paired with a `load-bootstrap.sh` in your project's scripts folder (the skill does not ship one) that exports the values from the JSON before `docker compose up`.

**What invalidates on every reset** (if you cache any of these, refresh them):

| Field | Used by |
|-------|---------|
| `projectId` | Backend `AUTH_AUDIENCE` / `OIDC_AUDIENCE`; ID-token `aud` check; project-scoped grant calls |
| `clientId` | SPA `VITE_OIDC_CLIENT_ID`; the OIDC `client_id` query parameter |
| `appId` | Management API calls that update OIDC config (e.g. `PUT /apps/{appId}/oidc_config`) |
| `orgId` | Every Management API request (`x-zitadel-orgid` header) |

The PAT under `<volume>/admin.pat` also rotates on reset — anything that reads it must re-read after each boot, not just at process start.

---

## Login policy tweaks (instance-wide UX)

Settings you'll likely want to override from defaults:

### `mfaInitSkipLifetime: "0s"` — disable the MFA setup re-prompt

Default is **30 days**: even with `forceMfa: false`, Zitadel re-asks every user to set up MFA when their last "Skip" expires. Set to `0s` to skip permanently (or use a number to extend the silence window).

```bash
PAT=$(cat <volume>/admin.pat); ORG=<orgId>
# 1) Fetch current policy (PUT requires the full body)
curl -sS "http://<external-domain>/admin/v1/policies/login" \
  -H "Authorization: Bearer $PAT" -H "x-zitadel-orgid: $ORG"

# 2) PUT with the merged change
curl -sS -X PUT "http://<external-domain>/admin/v1/policies/login" \
  -H "Authorization: Bearer $PAT" -H "x-zitadel-orgid: $ORG" -H 'Content-Type: application/json' \
  -d '{ ...current values..., "mfaInitSkipLifetime":"0s" }'
```

### `loginV2.required: false` — use the bundled Login UI v1

This is an **instance feature**, not a login policy. Default `true` in newer Zitadel, but Login UI v2 needs a separate Next.js deployment. See `troubleshooting.md §"Hosted UI returns 404"` for the full diagnostic and fix.

```bash
curl -sS -X PUT "http://<external-domain>/v2/features/instance" \
  -H "Authorization: Bearer $PAT" -H 'Content-Type: application/json' \
  -d '{"loginV2":{"required":false}}'
```

### Instance lockout policy — lock after N wrong passwords

Read and write use **different paths**: `GET /admin/v1/policies/lockout`, `PUT /admin/v1/policies/password/lockout`. Swapping them answers `405`. Two more traps in the `PUT`:

- Repeating the current values answers `400 Errors.Instance.LockoutPolicy.NotChanged (INSTANCE-0psjF)`, not Quirk 14's `COMMAND-1m88i`. Compare first and write only on a difference.
- It replaces both counters: a body with only `maxPasswordAttempts` erased a stored `maxOtpAttempts`. Send the two.

In the response the counters are strings, and a counter that is `0` is absent.

```bash
PAT=$(cat <volume>/admin.pat); API=http://<external-domain>; WANT=5
CUR=$(curl -fsS "$API/admin/v1/policies/lockout" -H "Authorization: Bearer $PAT") || exit 1
if [ "$(jq -r '.policy.maxPasswordAttempts // "0"' <<<"$CUR")" != "$WANT" ]; then
  jq --argjson n "$WANT" '{maxPasswordAttempts: $n, maxOtpAttempts: (.policy.maxOtpAttempts // "0" | tonumber)}' <<<"$CUR" \
    | curl -fsS -X PUT "$API/admin/v1/policies/password/lockout" \
        -H "Authorization: Bearer $PAT" -H 'Content-Type: application/json' -d @-
fi
```

Measured 2026-12-29 on v4.15.0. An org with its own lockout policy does not follow this one; to free an account it locked, see Quirk 58.

---

## Token lifetimes (instance-wide)

There is one set of lifetimes per instance, shared by **every** app on it; the OIDC app has no lifetime field. Defaults on v4.15.0: access and id token `43200s` (12h), refresh token idle `2592000s` (30 days) and absolute `7776000s` (90 days). `GET` and `PUT` use the same path, `/admin/v1/settings/oidc`, and need an instance-level PAT (`iam.read` / `iam.write`).

- The `PUT` wants the **four** values: a body with only `accessTokenLifetime` answers `400 Errors.Invalid.Argument (INST-10sxks)` and changes nothing.
- Repeating the current values answers `400 No changes (COMMAND-0pk2nu)`, one more ID that is not Quirk 14's. Compare first.
- Only tokens issued after the change get the new lifetime; the ones already out live to their own `exp`.

```bash
PAT=$(cat <volume>/admin.pat); API=http://<external-domain>; WANT=900s
CUR=$(curl -fsS "$API/admin/v1/settings/oidc" -H "Authorization: Bearer $PAT") || exit 1
if [ "$(jq -r .settings.accessTokenLifetime <<<"$CUR")" != "$WANT" ]; then
  jq --arg w "$WANT" '.settings | {accessTokenLifetime: $w, idTokenLifetime, refreshTokenIdleExpiration, refreshTokenExpiration}' <<<"$CUR" \
    | curl -fsS -X PUT "$API/admin/v1/settings/oidc" \
        -H "Authorization: Bearer $PAT" -H 'Content-Type: application/json' -d @-
fi
```

**Before shortening it, check that every app on the instance renews its session**: `offline_access` in the scope, the refresh-token grant on the app, a renewal on expiry or `401`, and no screen that unmounts while it runs (`spa-recipes.md` §"Recipe — Renew without unmounting the screen"). With 12h tokens an app that never renews looks healthy, and the shorter lifetime logs its users out mid-task.

Measured 2026-12-30 on a throwaway v4.15.0: after the `PUT` with `900s`, a new `client_credentials` token came with `expires_in: 899` (43199 before).

---

## User grants (assign / revoke project roles)

This is the single biggest endpoint trap. There are TWO paths that look like they should both work:

| Path | Status |
|------|--------|
| `POST /management/v1/users/{userId}/grants/_search` | ❌ `405 Method Not Allowed` |
| `POST /management/v1/users/grants/_search` | ✅ Works — pass userId via query filter |

Use the global path with a `userIdQuery` filter:

```http
POST /management/v1/users/grants/_search
x-zitadel-orgid: ${orgId}

{ "queries": [{ "userIdQuery": { "userId": "${zitadelUserId}" } }] }
```

Response: `{ "result": [{ "id": "grantId", "projectId": "...", "roleKeys": ["..."] }] }`.

**Which org goes in `x-zitadel-orgid`: the org that owns the project, not the user's** (Quirk 55). With the user's own org (the `details.resourceOwner` of `POST /v2/users`) a grant on a project owned by another org does not come back, and the empty `result` reads as "no grant". Resolve the project's org first: `POST /admin/v1/orgs/_search`, then `POST /management/v1/projects/_search` with each org id in the header, then `POST /management/v1/projects/{projectId}/roles/_search` (Quirk 49) to recognise the project by one of its role keys. Use that org on the search and on the `PUT`/`POST` below. An empty search is not proof of absence until the header is the project's org.

A user has at most one grant per project per org. Implement assign/revoke as **search-then-update**:

1. Search for an existing grant on `(userId, projectId)`.
2. If exists: PUT to update `roleKeys` (union for assign, set-minus for revoke).
3. If not exists: POST a fresh grant (assign only).
4. If revoking and `roleKeys` would become empty: DELETE the grant.

Endpoints:

```http
POST   /management/v1/users/{userId}/grants                    # create grant
PUT    /management/v1/users/{userId}/grants/{grantId}          # update roleKeys
DELETE /management/v1/users/{userId}/grants/{grantId}          # remove grant
```

Body for create:

```json
{ "projectId": "${projectId}", "roleKeys": ["inventory.operator"] }
```

Body for update:

```json
{ "roleKeys": ["inventory.operator", "inventory.admin"] }
```

Why this matters: a naive implementation that POSTs a new grant on every assign produces duplicate grants which Zitadel **rejects** (the second call returns `ALREADY_EXISTS`). Search-then-update is required for idempotency.

### Read-only PAT: a backend that only reads grants

A backend that only **reads** another user's grants does not need the `IAM_OWNER` PAT above (Quirk 64). Give its machine user a project membership with the viewer role, with the project's org in the header:

```http
POST /management/v1/projects/{projectId}/members
x-zitadel-orgid: ${projectOrgId}

{ "userId": "${machineUserId}", "roles": ["PROJECT_OWNER_VIEWER"] }
```

Then prove the PAT's reach without writing anything:

1. `POST /auth/v1/permissions/zitadel/me/_search` with the new PAT lists its permissions. Each entry ends in `:<projectId>` (project scope); `user.grant.read`, `user.read` and `user.global.read` are there, and no `*.write`.
2. The grant search above, with `${projectOrgId}` in the header, answers `200` with the grant.
3. A `PUT` of an existing grant with the **same** `roleKeys` answers `403 No matching permissions found (AUTH-5mWD2)`. Nothing changes either way: with write permission the call would only reach the grant's no-op `COMMAND-Rs8fy` (`Errors.UserGrant.NotChanged`), not Quirk 14's `COMMAND-1m88i`: the no-op ID changes per endpoint (Quirk 20). Read in Zitadel's `internal/command/user_grant.go`, not measured.

---

## Change an existing user's language

The language is account data (Quirk 53): to show someone the other language, change their
`preferredLanguage` in the IdP. There is no partial update of the profile in v1, so read the
current profile first and send it back whole, changing only the language:

```http
# 1) read the profile (v2 search, or GET /v2/users/{userId})
POST /v2/users
{ "queries": [{ "emailQuery": { "emailAddress": "${email}", "method": "TEXT_QUERY_METHOD_EQUALS_IGNORE_CASE" } }] }
# -> result[0].userId, result[0].details.resourceOwner (the user's org),
#    result[0].human.profile.{givenName, familyName, nickName, displayName, preferredLanguage, gender}

# 2) write it back with the new language
PUT /management/v1/users/${userId}/profile
x-zitadel-orgid: ${userOrgId}

{ "firstName": "${givenName}", "lastName": "${familyName}", "nickName": "${nickName}",
  "displayName": "${displayName}", "preferredLanguage": "pt", "gender": "${gender}" }
```

- **Short code** (`pt`, `en`), as everywhere else (Quirk 22).
- Measured 2026-10-15 on a v4 instance: `200`, and the user's next login opened the app in the new
  language (an e2e suite that clicks labels in that language passed with the account). The app sees it
  **at the next login** (Quirk 53), not in the open session.
- **The re-read can lag** (Quirk 56): a `POST /v2/users` right after the `PUT` still returned the old
  language, and the new one about a minute later. Poll with a deadline before calling the write ignored.
- When the admin PAT lives only on the IdP host, run the calls **on that host** (a script that reads the
  token from the host's env file and never prints it), so the token never travels to the workstation.

---

## Working bootstrap reference

The full idempotent bootstrap script for Org/Project/Roles/App is at `assets/bootstrap-zitadel.ts`. It implements all the patterns in this cheatsheet. Copy it into a new project's `scripts/` directory and adjust the constants at the top.

---

## Rate limiting and pagination

- Search endpoints take optional `query: { offset, limit, asc }` for pagination. Default limit is 100; max varies by endpoint (often 1000).
- There's no published rate limit on self-hosted, but be defensive: in bootstrap scripts, single-thread the operations rather than parallelizing — the events pipeline can fall behind on bursts.

---

## v3 → v4 breaking changes worth knowing

- `OrganizationService.AddOrganization` (v2 Connect) was added in v3 and remains in v4. If you target v3 clusters, also test that endpoint exists.
- The Login UI v2 (`zitadel-login` Next.js container) was promoted in v4 and uses `IAM_LOGIN_CLIENT` role. The v1 login UI is still bundled in the binary at `/ui/login/`. → see `migration-v2-to-v4.md §2` for compose-level implications.
- Some response field names migrated from `id` to `<resource>Id` (e.g., `appId`, `organizationId`). Read the actual response, don't assume.

## v2.66 → v4 upgrade?

If you're not adding callers but **upgrading the IdP itself** from v2.66.x to v4.x, this cheatsheet is the wrong starting point — you want `migration-v2-to-v4.md`, which covers pre-flight (Postgres requirement, masterkey, snapshot), the schema migration that runs automatically in v4's `setup` phase, the new `zitadel-login` container, validation, and rollback. Direct v2.66 → v4 is supported when Postgres is already in place; no v3 stop required.

---

## Going further

_Sibling files in this folder; SKILL.md routes each one directly._

- Token validation patterns in your backend: `token-validation.md`.
- Mapping domain `tenantId` to numeric `orgId`: `tenant-org-mapping.md`.
- Stuck on an error: `troubleshooting.md`.
