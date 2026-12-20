# Authentication

Relay uses token-based authentication to protect user accounts and private resources.

Users can register, log in, manage their sessions, and access their own webhook endpoints and captured requests.

## 1. User Registration

A new user registers with their name, username, email, and password.

Relay hashes the password using Argon2 before storing the user account in PostgreSQL.

After registration, Relay generates an email verification token and sends a verification link to the user's email address.

## 2. Login

Users can log in using either their email address or username.

After successful authentication, Relay issues:

- **Access Token:** A short-lived JWT used to access protected API routes.
- **Refresh Token:** A longer-lived token stored securely in an HTTP-only cookie.

The refresh token is stored as a hash in PostgreSQL rather than as plain text.

## 3. Refreshing Sessions

When an access token expires, the client can use its refresh token to obtain a new session.

Relay rotates refresh tokens during this process:

1. The existing refresh token is validated.
2. The old token is revoked.
3. A new access token and refresh token are generated.
4. The new refresh token is stored as a hash.

If an already revoked refresh token is reused, Relay treats it as possible token theft and revokes the user's active refresh tokens.

## 4. Logout

During logout, Relay revokes the refresh token and clears the refresh token cookie.

The existing access token remains valid until it expires because JWT access tokens are stateless.

## 5. Email Verification

Relay sends a verification email during registration.

Verification tokens are temporary, single-use tokens. Their hashes are stored in PostgreSQL.

Users can verify their email by submitting the token received in the verification link.

## 6. WebSocket Authentication

WebSocket connections use a separate authentication process.

Since WebSocket connections cannot conveniently use the normal authorization flow in every browser environment, Relay uses short-lived, single-use tickets.

The client first obtains a ticket through an authenticated API request and then uses it to establish a WebSocket connection.

## Security Measures

Relay includes several security measures:

- Argon2 password hashing.
- Short-lived JWT access tokens.
- Refresh token rotation and revocation.
- HTTP-only refresh token cookies.
- Single-use WebSocket authentication tickets.
- Redis-backed rate limiting on authentication endpoints.
- User ownership checks for protected resources.
