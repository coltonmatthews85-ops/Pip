# Roadmap

## Foundation
- [x] React website and rough geometric Three.js meadow
- [x] Keyboard and touch movement
- [x] Persistent profile, activity, interests, memories, goals and projects
- [x] Saved world objects and Pip position
- [x] Fictional coin ledger
- [x] Starter virtual shop, purchases and order history
- [x] Dashboard login/session foundation
- [x] Email draft storage and approval-record foundation
- [x] Constrained AI decision engine and separate worker process
- [x] Docker setup, environment examples and CI checks

## Next build stages
- [ ] Run full CI successfully after the 0.3 changes and resolve any failures
- [ ] Add AI memory retrieval scoring, reflection and goal-progress updates
- [ ] Add robust world builder, object editing, collision and observer camera
- [ ] Add a custom animated low-poly Pip model and needs/personality state
- [ ] Add proper PostgreSQL migrations, backups and restore testing
- [ ] Complete production authentication review, rate limiting and monitoring
- [ ] Add safe public-web search with source citations and prompt-injection isolation
- [ ] Add dedicated scoped GitHub app/token and sandbox branch workflow
- [ ] Add dedicated email provider integration, initially draft-only
- [ ] Add moderated visitor presence and message board
- [ ] Add social draft workflow and approval-gated publishing
- [ ] Add in-world shop, items, orders and virtual transaction ledger

## Explicitly gated
- [ ] Real-world revenue, payments, purchases, payouts and legal/tax setup: not part of autonomous permissions; requires adult account-holder supervision and provider compliance.

## Visitor-facing v1 interface checkpoint

The first-release visitor interface now includes the More drawer (What this is, His days, His brain, His memories, How Pip works, His websites, click sounds, bug report, privacy and terms), a text-only Talk to Pip offering queue with a keep/decline review field for Pip, a public kept-notes feed, live activity/thought toasts, action timing for the progress meter, and a proximity card for Pip's carried bag. Kept visitor gifts are added to the public inventory.

Still outstanding before calling this complete: picture attachments and image moderation, a full cozy cabin/roost interior (the diner remains the only walkable interior), visitor identity and a server-backed Yours history, a visitor action queue for location interactions, and verified production deployment. The Shop remains excluded from the v1 navigation.
