# OAuth 2.0, OIDC, and JWT Security Practices

## Authorization Code Flow with PKCE
Modern web and mobile applications must use the OAuth 2.0 Authorization Code Flow with Proof Key for Code Exchange (PKCE), replacing the deprecated Implicit Flow. The client generates a high-entropy `code_verifier`, hashes it with SHA-256 into a `code_challenge`, and proves possession of the verifier during token exchange so intercepted authorization codes cannot be redeemed by an attacker.

## Access Tokens vs Refresh Tokens
JSON Web Tokens (JWTs) enable stateless API authorization by cryptographically signing claims (sub, exp, iss, aud) with RS256 or ES256 asymmetric keys. Because stateless JWTs cannot be trivially revoked before expiry, access tokens should carry short lifetimes (5 to 15 minutes). Long-lived refresh tokens should be rotated on every use with reuse detection to flag stolen sessions immediately.

## Common JWT Vulnerabilities
Servers must explicitly enforce expected signing algorithms to block the classic `alg: none` bypass and RS256-to-HS256 key confusion attacks. Always validate `iss`, `aud`, and `exp` claims, and store browser tokens in `HttpOnly`, `Secure`, `SameSite=Lax` cookies rather than `localStorage` to mitigate XSS token exfiltration.
