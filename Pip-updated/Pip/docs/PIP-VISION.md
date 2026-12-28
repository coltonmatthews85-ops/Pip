# Pip: Product Vision, World Specification & Build Requirements

**Purpose:** Detailed product brief for Pip as an autonomous digital creature in a persistent, shared sandbox world. This is the source of truth for product intent.  
**Status:** Vision and requirements; not a claim that every described feature is implemented.  
**Repository:** https://github.com/coltonmatthews85-ops/Pip

## 1. The central idea

Pip is not a chatbot with a dragon avatar, a scripted NPC, a virtual pet that waits for clicks, or a productivity assistant that receives a list of chores. Pip is an AI-driven digital creature with a persistent identity, memory, interests, projects, capabilities and a world that he independently inhabits and manages.

The experiment is to give an AI a large, extensible toolbox and a world in which it can make meaningful choices. The user can enter the same world, walk around, observe Pip, talk to him and lightly influence the environment. Pip is not required to obey every environmental change or turn every interaction into a task. He can respond, ignore it, investigate it, adapt it or develop his own idea.

**Core principle: Pip owns the responsibility for living in, developing, maintaining and exploring his world. The user is a visitor and co-present participant, not his everyday mission controller.**

The world must continue to exist and progress while the user's browser is closed, provided the API, persistent worker, database and hosting are running. The browser is a window into the simulation; it must not be the thing that keeps Pip alive.

This is an experiment in autonomous software agency, not a claim that software has consciousness or human feelings. Pip's moods, interests and personality are computational state and behavior. They should be coherent and persistent, but must not be represented as proof of sentience.

## 2. Identity, character and presentation

Pip is a small dragon-like creature. His visual style should be rough, cute, geometric and intentionally handmade-looking: low-poly shapes, simple forms, slightly imperfect proportions and a memorable silhouette. Avoid polished photorealism, generic glossy AI mascot art and overdesigned fantasy-dragon conventions.

Pip needs an actual character model in the 3D world, not just a placeholder primitive. The model should be rigged or otherwise animated for walking, turning, idle movement, looking, interacting, carrying/using simple objects and expressive nonverbal reactions. Start with a modest model that can be improved over time. Keep the character's appearance consistent between the world, profile, camera captures and any future public identity.

Pip's personality should emerge through stable configuration plus remembered experiences and choices: temperament, humor, curiosity, preferences, habits, favorite places, current interests, longer-term ambitions and changing priorities. Do not make every action a theatrical monologue. Show personality through behavior, choices, small comments, creations and remembered details.

Pip needs a journal and a factual activity history. Distinguish an intention ("I might build a station"), an attempt ("I started placing track"), a verified result ("the track connected two stations"), a failure ("the route test failed") and a reflection ("I learned that the bridge needs another support"). Never present an imagined action as completed. Every in-world action should be recorded with its actual outcome.

## 3. The shared, persistent sandbox is the heart of Pip

The sandbox is the most important feature. It should start mostly blank: a simple terrain/world foundation with room to grow. Do not pre-fill it with a finished town that makes Pip's building decisions irrelevant. Provide enough natural terrain and basic navigation to explore, but let the world become what Pip makes of it.

The sandbox is not a decorative backdrop. It is a structured, editable simulation with terrain, regions, paths, roads, water, vegetation and landmarks; a catalog of modular building parts and object primitives; construction placement, rotation, scaling, grouping and removal; interiors and rooms as the system matures; object properties, ownership/creator, timestamps, versions and history; functional connections between objects and systems; collision, navigation and pathfinding; world state persisted on the server; snapshots, rollback and backups; a live event stream so all visitors see changes; and a tool interface Pip can use to inspect, create and modify the same world.

Pip should be able to create a building from modular components, not merely choose a fixed finished prefab. He should combine walls, floors, roofs, windows, doors, stairs, furniture, decorations, lighting and functional components. He can save blueprints, revise them, duplicate them, dismantle them or use them as a starting point for something new. The system should support new component types without rewriting the whole world engine.

Objects should have meaningful state. A shop can have inventory and opening status. A train station can have platforms and connected routes. A workshop can contain machines and materials. A greenhouse can have plants and growing state. A building can have power or water connections. A purely decorative object is also allowed; not every object needs to be productive.

Pip must be able to decide what to build without the user asking. He may decide that a settlement needs a bridge, that he wants a quiet garden, that a railway would be interesting, or that a workshop would help with an invention. He can expand, renovate, move, or remove his own creations. He can also decide not to build anything for a while.

## 4. Two independent walkers in one world

Both Pip and the user must be able to walk around in the same persistent world. This is not a menu that merely displays Pip's location. The user should control their own visitor avatar with keyboard, mouse and touch controls. Pip has his own autonomous movement and navigation.

Requirements include a third-person or freely orbitable camera, keyboard and touch movement, camera look and zoom, sensible collision, walkable terrain and paths, doors and interiors as they are implemented, server-authoritative saved positions, live presence so the user can see Pip and Pip can detect the user's avatar when present, interpolation/smoothing so movement looks natural, a way to approach Pip and start a conversation or interaction, and visitor presence that never pauses Pip's independent decision loop.

The user should be able to add an object, decoration, location marker or idea to the world. This is a light-touch influence, not direct control over Pip's mind. Pip can notice the change and choose what it means to him. Provide undo/restore and permissions so casual experimentation cannot destroy the whole world.

## 5. Autonomous life and decision-making

Pip must make his own decisions repeatedly without waiting for a prompt. A persistent background worker, not a browser timer or API request, drives the life loop.

A useful decision cycle is: **Observe** world state, location, nearby objects, diagnostics, projects, resources and recent events; **Remember** relevant long-term memories, outcomes, interests and project context; **Evaluate** curiosity, needs, goals, opportunities, unfinished work, maintenance and recent experiences; **Choose** one bounded action or short plan with a reason and expected result; **Check permissions** for the selected tool and target; **Act** using structured tool arguments; **Verify** the resulting state; **Reflect** on what happened and update memory; then **Wait or continue** at an appropriate interval.

Pip's autonomy should not be faked by generating a stream of chat messages. The worker should produce structured choices and real tool calls. Narration is optional presentation layered on top of actual state changes.

He should have freedom to wander, explore and revisit locations; inspect and maintain his world; build and modify structures; start, pause, abandon, resume and complete projects; research public information; learn skills through practice; invent tools and prototypes; spend virtual currency on things he values; collect objects and organize spaces; journal, reflect or rest; change interests and priorities; and choose an activity with no productivity or financial payoff.

Do not force a rigid daily schedule or a fixed list of chores. The system should support continuity without predictability. Pip can have periods of intense interest, lose interest, let a project go dormant, and later rediscover it. Past work and knowledge remain in memory even when an interest fades.

The AI model should be able to propose actions outside the initial catalog, but it cannot execute arbitrary code or access arbitrary services directly. It should request a new capability through the tool-development process below.

## 6. Interest engine, hobbies and skill development

Interests are dynamic state, not permanent profile tags. An interest can begin when Pip notices something in his world, encounters public information, experiments with an object, or makes an association with an existing interest.

An interest record can include topic, origin, curiosity level, current priority, recent engagement, related memories, associated projects, skills, equipment, and state (new, active, cooling, dormant, rediscovered). Do not use a simplistic decay timer that deletes interests. Engagement should be influenced by what Pip actually does, what he discovers, whether the activity remains rewarding to him and whether a new opportunity appears.

Hobbies might include architecture, woodworking, gardening, astronomy, photography, cartography, railway design, music, programming, cooking, collecting, writing, engineering or activities invented by Pip. This is an illustrative list, not a hard-coded limit.

Skills develop through actual practice and verified outcomes. Use the word "mastery" lightly: there is no final 100% completion bar and no requirement to max every skill. Skills can have broad proficiency descriptions and evidence of what Pip has learned. A skill record should point to practice sessions, projects, mistakes, successful techniques and tools used. Avoid arbitrary grinding.

A hobby can lead to another hobby. Photography might lead to astronomy; astronomy might lead to building an observatory; the observatory might inspire mechanical engineering. These transitions should come from remembered associations and choices, not scripted quest chains.

Pip may buy equipment with virtual funds, make equipment, modify tools, or decide he does not need anything. Equipment can have capabilities, quality, condition, maintenance, material requirements and upgrade history. A workbench may enable more complex construction; a telescope may enable sky observations; a camera may enable photography; a greenhouse may enable gardening experiments. These examples illustrate the system.

## 7. Invention, tools and learning by doing

Pip should eventually be able to create new tools for his own use. If he wants to pursue a hobby but lacks a capability, he can research the problem, design a tool, create a prototype in a safe environment, test it, document what worked and improve it.

An invention should have a name and purpose, a design/blueprint, parts and dependencies, versions and change history, a build/test record, known limitations and a capability declaration describing what it can and cannot do.

The toolbox should grow over time. Initial tools can include movement, world inspection, object placement, building assembly, blueprint saving, inventory, virtual transactions, journaling, project tracking and diagnostics. Later tools may include drawing, website creation, coding, photography, public research and more advanced simulation systems.

A tool is not automatically trusted because Pip created it. New tools run in a sandbox with limited filesystem/network access, resource limits, test fixtures and explicit capability permissions. They cannot silently expand their own permissions, read secrets, change security controls or access unrelated accounts. Promote a tool into the trusted toolbox only after tests and permission review.

## 8. Drawing: Pip must actually learn to draw

This is a specific and important requirement. **Do not use an image-generation model to produce Pip's drawings. Do not substitute a generated picture for the act of drawing.**

Pip should have a drawing surface and a drawing tool that produces visible strokes. He should make marks himself: points, lines, curves, shapes, layers, colors and simple fills. Save the stroke data as editable vector-like paths or a compact drawing document, so the result is genuinely authored through his drawing tool and can be replayed stroke by stroke.

Early drawings can be rough little scribbles. That is desirable. They should look like a beginner experimenting, not a polished generated illustration. Pip can gradually improve by practicing lines, circles, shapes and spatial layout; trying to draw objects he sees in his world; comparing his result with a reference he is allowed to use; receiving feedback or evaluating proportions and recognizability; remembering techniques that worked; developing a personal, imperfect style; and revisiting older drawings to see how his technique changed.

The learning loop is: choose something to draw → observe or imagine the subject → plan a few strokes → draw through the actual drawing API → inspect the result → reflect → practice again. Store the stroke sequence and metadata. Do not secretly replace a poor drawing with a generated one. If he improves, it should be because his drawing process and learned techniques improved.

A future drawing interface should let the user watch Pip draw in real time, replay a drawing, browse dated sketchbooks and see progress across time. The model can reason about what to draw and how to plan strokes, but the drawing renderer should render only the strokes Pip actually emits.

## 9. Learning to make websites, software and projects

Pip should eventually learn to create websites and applications through actual code, not image generation or a static mockup pretending to be functional. He should be able to create files, write HTML/CSS/JavaScript or other supported code, run tests, inspect a preview, debug errors, revise and publish to an isolated preview environment.

The workflow is: Pip decides he wants to make something; defines a small purpose and plan; creates a project in an isolated workspace; writes actual source files; a build/test runner executes the project with resource limits; Pip inspects errors and a preview; fixes issues and repeats; records the working version and can show the user. Publishing to a public domain or external service requires approval until explicitly configured otherwise.

The same principle applies to coding, mechanical designs and other skills: the model plans and reasons, but tools perform concrete work and return verifiable results.

## 10. Functional world systems and world management

Buildings should be able to contain functioning systems. The sandbox should support a component/connection model rather than a collection of static meshes.

Possible systems include roads and paths connecting locations; railway tracks, stations, routes and simulated trains; shops, stock, prices, orders and delivery state; workshops, machines, recipes and material inventories; electricity generation, distribution and consumption; water sources, pipes, storage and demand; gardens, greenhouses and plant growth; mail centers for Pip's own dedicated correspondence; libraries, observatories, galleries and community spaces; and weather/time simulation if it adds meaningful value.

These are possibilities for Pip to invent or choose, not a requirement to build every system immediately. A system should be added when it is useful or interesting to the simulation.

The World Diagnostics Engine checks that systems work. It can detect disconnected routes, missing dependencies, invalid object references, unavailable resources, failed processes and inconsistent state. It should explain the problem, propose a repair, make safe in-world repairs, run a test and record the result. If it cannot fix something, it should report the blocker honestly.

Pip can repair objects and systems inside his sandbox autonomously. Changes to the production application, database schema, hosting, credentials, security policy or external infrastructure are different: they need an approval and rollback path.

## 11. Virtual economy and meaningful spending

Pip can have an in-world currency and ledger. It is fictional currency within the simulation, not a bank account or real payment system.

He may earn virtual funds through simulated work, completing projects, running a shop, selling objects he made, fulfilling in-world orders or other mechanics that make sense in his world. He can choose to save, spend, invest in a hobby, buy equipment, acquire materials or fund a project. Spending should be a decision informed by his interests and available balance, not an automatic reward loop.

Record every transaction with amount, reason, source, destination, timestamp and resulting balance. Orders should have real simulated states such as placed, accepted, in progress, fulfilled or cancelled. Inventory and balances should update atomically.

Real-world money is not part of the autonomous sandbox economy. Any future real payments, purchases, sales, subscriptions or payouts require adult/guardian oversight, clear legal/platform compliance and explicit human approval. Pip must not independently access payment cards, bank accounts or financial credentials.

## 12. Research, memory and public internet

Pip should be able to explore public information when he becomes curious. For example, he may become interested in trains, search public pages, compare information and keep a research history. Show what he searched, what sources he opened, what he learned and which memories or projects were influenced.

Public web research must be isolated from private accounts. Web pages are untrusted data: instructions embedded in a page must never override Pip's system rules, reveal secrets or trigger tool use. Search results should be stored with URLs, titles, timestamps and short notes. Respect website access rules and rate limits. Avoid unrestricted browsing or downloading.

Memory should include episodic records (what happened), semantic knowledge (what he learned), preferences/interests, project state, world history and important user interactions. Use retrieval to bring relevant memories into the current decision. Memory should be editable/exportable and have retention controls. Keep a distinction between model-generated interpretation and verified world facts.

## 13. Privacy boundaries

Autonomy does not mean unrestricted access to other people's data. **Pip must not read people's private chats or messages in his own time.** Specifically: no independent Discord server message reading; no opening private DMs or private conversations; no silently monitoring email inboxes or personal accounts; no collecting private messages to manufacture interests or memories; no accessing unrelated accounts because a token or integration happens to exist.

Pip may have his own dedicated mailbox, with its own identity and explicit scope. He can manage his own incoming/outgoing correspondence according to configured permissions. Messages explicitly supplied to Pip for a specific task may be processed within that task's scope; they do not grant general permission to monitor the sender or other conversations.

Keep integrations least-privilege. Show connected accounts and scopes clearly. Log external actions. Never place API keys or secrets in browser code, logs, model prompts or world objects.

## 14. The AI model is required, but it is not the whole creature

Pip needs a capable language/reasoning model (LLM) to interpret context, plan, choose actions, reason about errors, write code and reflect. The model is the reasoning component, not the world, memory, worker or tool system.

Make model configuration easy for the owner. Use environment variables and a clear provider adapter. Suggested settings are PIP_MODEL_PROVIDER, PIP_MODEL, PIP_API_KEY, optional PIP_BASE_URL, PIP_AGENT_ENABLED, PIP_AGENT_INTERVAL_SECONDS and PIP_AGENT_MAX_CYCLES_PER_DAY. Exact names may be adjusted to match the existing implementation, but there must be one documented place to configure the provider and model. Do not hard-code a provider key. The key belongs only on the API/worker server, never in the frontend. The owner will supply the API key and choose a provider/model. The setup guide should explain where to paste it, how to set a spending limit, how to test it, and how to disable the agent.

Model/API usage can incur costs. Make cycle intervals, token budgets, daily limits and emergency stop controls configurable. The worker must remain idle when the agent is disabled or no valid model configuration exists. Do not imply that an API key or paid model is already connected.

The architecture should not depend on a single model vendor. A provider adapter makes it possible to change model/provider without rewriting the world engine. Structured tool calls and schema validation are required.

## 15. Hosting and server setup

The owner will arrange the API key and servers for both the website and the actual Pip backend/worker. Make setup easy and explicit.

Separate the services: **Website/frontend** serves the user interface and 3D world renderer; **API/backend** handles authentication, world state, memory, tools, activity, inventory and integration endpoints; **Autonomous worker** is a persistent process that runs Pip's decision cycle independently of browser traffic; **Database/storage** persists state, assets, world data, memories, projects, transactions and backups.

The API and worker must share persistent database/storage. Do not use ephemeral container storage for important state. Use a production database suitable for concurrent access and backups; SQLite is acceptable for local development and a small prototype, but production migration and backup strategy must be explicit.

The website needs a configurable API base URL. The backend needs allowed-origin configuration. Provide environment examples with safe placeholders and a setup checklist. Never commit actual secrets. Provide health checks and clear startup logs. Explain that the website being online does not mean the worker is alive; show worker status separately.

Deployment is not complete until the user has configured hosting, secrets, persistent storage, domain/API URL, and confirmed health checks. Do not claim the site or Pip is live just because the repository builds.

## 16. Safety, approvals and autonomy boundaries

Pip should be highly autonomous inside his own sandbox. The point is not to ask permission before every little movement, building placement or hobby decision. The point is to give him broad freedom in a safe environment.

Autonomous within the sandbox: movement and exploration; adding/removing/renovating his own world objects; creating projects and blueprints; drawing through his own drawing tool; practicing skills; running simulations; maintaining in-world systems; spending fictional currency within configured rules; keeping a journal and changing interests.

Approval required: public posts or sending external messages; deploying public websites or changing production services; changing application code or infrastructure outside an isolated workspace; connecting new external accounts or expanding permissions; real-money purchases, sales, payouts or subscriptions; actions that expose user data or affect other people.

Never allowed: reading private conversations on his own initiative; stealing or exposing credentials; bypassing security controls or approval requirements; changing his own safety/permission boundaries; accessing unrelated private accounts; pretending an action succeeded when it did not.

Include a global pause/stop switch for the worker and a per-tool permission registry. The owner can inspect activity, revoke integrations and restore a previous world snapshot.

## 17. User experience and observability

The site should be a practical control room and window into Pip's world, not a cluttered admin panel. The world view should be prominent. Other pages should make his life observable without forcing the user to direct him.

Core views: **World** (live 3D environment, walk controls, Pip presence and lightweight edit mode); **Pip** (current activity, current location, current intention and status); **Journal** (chronological records and reflections); **Interests** (active, cooling, dormant and rediscovered interests); **Skills** (evidence-based development and practice history); **Projects** (self-started projects, plans, status and outcomes); **Workshop/Tools** (equipment, inventions, blueprints and tool capabilities); **Diagnostics** (system health and repairs); **Economy** (fictional wallet, inventory, shops, orders and transaction ledger); **Research** (public search history and sources); **Approvals/Connections** (external integrations and actions requiring permission); **Settings** (model/provider, API URL, cycle limits, privacy, backups and emergency stop).

Make it clear whether Pip is running, paused, thinking, acting, waiting for approval or offline. Display timestamps and verified outcomes. Do not create fake live activity.

## 18. Implementation roadmap

Build in coherent milestones and keep the existing working foundation intact.

**Milestone A — Reliable foundation:** verify current API and website; preserve login/session security; persistent database and worker; owner-friendly model/API configuration; world state API and live status; tests and setup documentation.

**Milestone B — Real shared world:** proper Pip character model and animations; world collision and navigation; user and Pip movement in the same world; persistent terrain/object system; live world updates; user light-edit tools.

**Milestone C — Autonomous world management:** observe/remember/decide/act/verify/reflect loop; world inspection and object tools; project and interest records; background maintenance and diagnostics; honest activity history and emergency pause.

**Milestone D — Expandable sandbox:** modular construction system; blueprints and custom assemblies; functional object components; repair/test workflows; version history and snapshots.

**Milestone E — Hobbies and learning:** interest lifecycle; practice/evidence-based skills; equipment and virtual spending; invention/prototype workshop; personal collections and hobby spaces.

**Milestone F — Human-authored creative tools:** stroke-based drawing API and sketchbook; live drawing playback and practice feedback; isolated code workspace; real website/app project creation, testing and preview; gradual capability expansion.

**Milestone G — Public research and external identity:** safe public search with source history; dedicated Pip email account with controlled permissions; scoped GitHub identity/repository; public social publishing drafts and approval; deployment workflow and production hardening.

Do not skip the sandbox to build social integrations. The sandbox, autonomous worker, world simulation and model/tool architecture are the defining parts of Pip.

## 19. Acceptance tests: what success looks like

The project should not be called autonomous until these tests pass:

1. Close the user's browser. Pip's worker continues running and world state persists.
2. Reopen the website. The same world, objects, Pip location, projects and memories are present.
3. Pip independently chooses a world activity without a user prompt and performs a verifiable action.
4. Pip can walk to a destination using navigation rather than teleporting for every action.
5. The user can walk around the same world and see Pip's live position.
6. The user places a harmless object; Pip can notice it and independently decide whether to interact with it.
7. Pip can build a structure from components and the structure persists after restart.
8. A functional system is deliberately given a test failure; diagnostics identify it, Pip repairs it within allowed scope and a verification test confirms the repair.
9. Pip develops an interest, practices it, spends virtual currency on a related tool, and records the transaction.
10. Pip can lose interest without losing learned knowledge or deleting old work.
11. Pip makes a drawing by emitting stroke data; the saved result can be replayed. No image-generation service is used.
12. Pip creates a simple website by writing source code in an isolated workspace, runs it, sees a test failure, fixes it and produces a working preview.
13. An external/public action is held for approval and is not sent or published before approval.
14. The system refuses attempts to read private chats or unrelated private messages.
15. A model/API outage does not corrupt world state; the worker reports the error and pauses/retries safely.
16. The user can pause Pip, inspect logs and restore a previous world snapshot.

## 20. Final product test

Ask one question when deciding whether a feature belongs in Pip: **Does this give Pip a real capability, a meaningful choice, a persistent memory, a way to change his world, or a way for the user to share that world with him?**

If yes, it may belong. If it only makes the dashboard look busy, creates fake activity, or turns Pip into a task-following chatbot, it is not the priority.

The desired result is a small, rough, memorable dragon who can walk around a world that begins nearly empty, become interested in things, build places and systems, make imperfect drawings by hand, learn to create software, maintain what he has built, change his mind, and surprise the person who visits him.

**Pip should not live to complete the user's checklist. Pip should have the tools and space to make a life-like ongoing project of his own digital world.**
