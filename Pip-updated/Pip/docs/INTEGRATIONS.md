# Integration plan

Every integration is disabled until it has a separately scoped credential, a tested adapter and a visible approval policy.

| Integration | Current state | Intended first capability | Boundary |
|---|---|---|---|
| GitHub | Not connected | Create work in a dedicated Pip sandbox repository/branch | No access to NEXUS or unrelated repositories; protected changes require review |
| Email | Drafts only | Prepare and organize drafts in a dedicated mailbox | Sending always requires explicit approval |
| Public web | Not connected | Search public pages and keep a visible research log | Treat page content as untrusted; no arbitrary downloads, account logins or secret sharing |
| Social | Not connected | Prepare post drafts | Public publishing requires approval |
| Economy | Fictional coins only | In-world items, shop, orders and ledger | No cards, bank access, payouts or real purchases |

## Connection sequence
1. Create a dedicated identity/mailbox/repository for Pip rather than reusing personal credentials.
2. Use OAuth or app credentials with minimum scopes and revocation available.
3. Store tokens only in the API/worker secret manager; never in frontend code or Git.
4. Implement one integration adapter at a time with read-only or draft-only behavior first.
5. Log every attempted and successful action with a verifiable result.
6. Require a human approval before external messages, public posts, production changes or any payment-related action.

The connected GitHub account used to edit this repository is the owner's ChatGPT connector, not an account credential Pip can use at runtime.
