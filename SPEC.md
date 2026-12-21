# One configurable language teacher, independent of Hermes internals

## Problem Statement

A learner wants a teacher who remembers prior lessons, gives useful feedback without interrupting the conversation and has the next lesson ready before the next greeting. Changing a profile name, a voice service or a host version should not discard that work. A maintainer should be able to reproduce the installed product from one clean checkout, without access to the original learner's machine.

The published prototype at `b2e5d878efbb9c4178fdf2f01a75985ec6c3f902` contains a voice adapter, a relay and a loopback test. It is not the whole deployed teacher. The deployment also has a journal, evaluation, planning, memory tools, background jobs and progress views. The two variants report the same version despite different behavior. The prototype currently requires a specific profile and model, replaces host functions at runtime and handles a subscription credential directly. A clean host source tree does not mean the integration is using supported extension points.

## Solution

Maintain **one product from this repository**. Use deployed behavior as the migration reference, not its machine-specific implementation. Separate the teaching engine from the voice transport, host, memory service and model providers. Ship one release with optional adapters, never a private code fork per learner. Private settings, permissions and data belong to the deployment.

**First verifiable increment:** inventory the deployed capabilities against this baseline and freeze the intended behavior using synthetic lessons. In parallel, establish what the public Hermes interfaces can actually deliver. Do not replace the live teacher or commit to a transport rewrite until that evidence is recorded.

**Full product:** support a configurable teacher through documented Hermes interfaces, with an independent teaching engine, private storage, explicit capabilities, reliable lesson closure and replaceable providers. If native mobile voice cannot meet the contract, present the missing extension point and the user-visible trade-offs for a decision. A separate call interface is not an approved replacement.

## User Stories

1. As an operator, I want one versioned package, so that a clean installation and an upgrade use the same code.
2. As a learner, I want to choose the teacher's name independently of the profile name, so that I can use any profile.
3. As a learner, I want to choose my language, target language, accent, level and goals, so that the teacher adapts to me.
4. As a learner, I want to set correction frequency, interests and preferred style, so that practice feels comfortable.
5. As a learner, I want a brief reminder of the last real lesson and a choice of continuing, reinforcing a skill or changing topic, so that I control the opening.
6. As a first-time learner, I want an inviting question without invented memories, so that I can start immediately.
7. As a returning learner, I want an explicit continuation request to outrank topic rotation, so that a promise survives a restart.
8. As a learner, I want to bring my own topic without hearing a scripted exercise first, so that the teacher follows my intent.
9. As a learner, I want pauses, interruptions, topic changes and requests to stop respected, so that I retain the floor.
10. As a learner, I want meaningful grammar errors prioritized over stylistic alternatives, so that feedback improves accuracy.
11. As a learner, I want vocabulary modeled in conversation without forced repetition, so that the teacher can distinguish assisted from spontaneous use.
12. As a learner, I want to see whether a call is transcribed, partially captured or not captured, so that I know what will be remembered.
13. As a learner, I want a private record of each valid lesson with its available transcript, topics, strengths, corrections and open questions, so that I can revisit it.
14. As a learner, I want my cumulative learning record updated after each valid lesson, so that recurring issues and demonstrated improvements survive topic changes.
15. As a learner, I want the next lesson prepared from recent lessons and cumulative evidence, so that it is ready even if the next call starts with a simple greeting.
16. As a learner, I want diagnostic calls and test recordings excluded from progress, so that they do not consume pending commitments.
17. As a learner, I want to ask what we practiced and receive an evidence-based answer, so that I can trust the teacher's memory.
18. As a learner, I want personal memory, lesson history and learning evidence kept distinct, so that roleplay does not become biography.
19. As an operator, I want cross-profile access disabled by default and explicitly scoped to reads when authorized, so that the teacher cannot alter unrelated memories.
20. As a learner, I want to inspect and delete stored transcripts and derived copies, so that I control retention.
21. As a learner, I want a progress view that labels estimates and incomplete coverage, so that word share is not mistaken for speaking time.
22. As an operator, I want to select voice, transcription, evaluation and memory services independently, so that switching providers does not require changing the teaching engine.
23. As an operator, I want unavailable features and billing choices made explicit, so that no fallback silently changes cost or privacy.
24. As a maintainer, I want one failed lesson quarantined and retried independently, so that other lessons still complete.
25. As a maintainer, I want safe unload, recovery and redacted diagnostics, so that I can maintain the system without exposing conversations.
26. As a contributor, I want tests and English documentation that work without private fixtures or paid accounts, so that I can reproduce release checks.

27. As a learner, I want the teacher to know my preferences without repeating onboarding, so that each call starts naturally.
28. As a learner, I want to ask about my life, previous lessons and progress in the same conversation, so that I do not have to know which memory holds an answer.
29. As a learner, I want the teacher to recognize when it does not know something, so that a gap in its memory is not presented as a fact about me.
30. As a learner, I want a useful follow-up when I mention a real change in my life, so that the planned activity does not crowd out genuine conversation.
31. As a learner, I want realistic professional preparation, including research when requested, so that practice can reflect an actual role rather than a generic script.
32. As a learner, I want the teacher to notice successful reuse and regressions, so that effort goes toward the right material.
33. As a learner, I want the teacher evaluated too, so that interruptions, missing feedback and broken promises become visible.
34. As an operator, I want calls to work when an optional memory service is down, so that a lookup cannot break the lesson.
35. As a learner, I want a short closing exchange without a mandatory report, so that I can hang up immediately and review the lesson later.
36. As a learner, I want to choose a new subject even after asking to resume an earlier one, so that a previous preference never traps me in an exercise.

37. As a learner, I want the teacher to plan several weeks ahead, so that individual conversations build toward lasting improvement.
38. As a learner, I want to start a prepared lesson without reviewing or approving a plan, so that I can simply call and talk.
39. As a learner, I want occasional focused conversation proposals based on my progress, so that I can address a weakness without being forced into a drill.

40. As a non-technical user, I want to ask my existing assistant to install the teacher from a repository link, so that a dedicated teacher agent is ready without a terminal, file edits or duplicate sign-in.
41. As a non-technical user, I want to install the same teacher from the Hermes Marketplace into an agent I created, so that I can choose the catalog route instead.
42. As a learner, I want every call to my teacher agent to be a lesson with its own voice, language and personality, so that it never mixes with my general assistant.

## Implementation Decisions

### Functional contract — behavior to preserve or deliver

The requirements below define the intended experience, including corrections to observed prototype behavior. They are not a claim that the current plugin implements them. The reference preset is an example, not a mandatory account, language, model or persona.

**F01 · Roles and setup.** Separate the live conversation partner, the teacher who prepares lessons, and the evaluator who reviews them. They are responsibilities, not necessarily separate models or services. Collect only missing preferences. A learner may supply a starting level without an exam. The reference preset targets B2 to C1, prioritizes active vocabulary then grammar, speaks natural American English even after a greeting in another language, and uses the learner's preferred support language only when asked. Return to the target language afterward. Use a warm, curious, expressive voice, a point of view and restrained humor. Avoid canned approval, invented personal experiences and a generic assistant menu. Allow short or long calls with no mandatory duration. Start calls on demand; no unsolicited calls or reminders.

**F02 · Three required memory roles, three authorities, no required provider.**

The teacher must implement all three logical roles. They do not require three services. Use the memory available to the installation through documented, authorized interfaces. Never select a backend by an agent name, hard-coded workspace, credential file or provider brand. No specific external memory provider may be a dependency, a default requirement or an installation prerequisite.

| Question | Authority | Allowed behavior |
| --- | --- | --- |
| What do you know about me? | Authorized personal memory, including host profile, saved facts and an optional configured external store | With explicit permission, support topic-unrestricted **read-only** lookup across the selected personal sources. No profile-name assumptions, copying the entire store into voice or writing roleplay back as biography. |
| What did we discuss or correct? | Private lesson journal | Retrieve by date, subject or lesson, including available evidence, speaker, coverage and unresolved threads. Distinguish the learner's words from the teacher's suggestions. |
| What do I need to improve? | Cumulative pedagogical record | Report progress, strengths, recurring errors, reinforcement priorities and the rationale for the prepared lesson. Only validated learning events update mastery. |

Before a call, prefetch limited relevant context outside the live path. During a call, route explicit memory requests to the right source rather than relying solely on model discretion. A combined question may consult multiple sources. Use a bounded, relevant answer and distinguish missing evidence, disabled access and a failed lookup. Never say “you never told me” based on a failed lookup. Ask for clarification instead of guessing. After a call, refresh the permitted lesson index separately from the teacher's personal knowledge. A local fallback must identify itself as such. Avoid repeated queries on every turn. Do not send an entire personal profile or transcript to a secondary memory provider. Keep external indexing optional; approved, bounded lesson summaries are separate from personal memory.

**Memory resolution and lifecycle.**

- **General memory (read only):** inherit the host's configured, authorized memory sources, including built-in memory when available. Resolve capabilities at runtime. If several sources are allowed, honor configured precedence and report conflicts rather than merging uncertain facts. Never silently broaden access, switch identities or write personal facts. If none are available, explain that limitation and continue teaching.
- **Lesson memory (journal):** the teacher writes and reads a durable, learner-scoped record for each lesson. Require structured retrieval, revision identity and deletion. An optional search index is not the authoritative record.
- **Pedagogical memory (longitudinal):** the teacher reads and updates a separate, learner-scoped model of evidence, strengths, weaknesses, due reviews, progress and the prepared next class. It must be possible to rebuild it from authorized lesson evidence. A semantic similarity result cannot establish mastery.
- **Backend choice:** inherit the authorized host provider for general memory. The journal and pedagogical record always use the teacher-owned store in D11. Changing or removing an optional provider must not lose classes, reset progress, duplicate writes or change permissions. Keep stable identifiers, provide export and migration checks, and invalidate stale prefetched data after revocation or provider changes.

**F03 · Start and resume.** Have a complete lesson plan ready before the call. A greeting triggers one short acknowledgement, a specific reminder of the last valid lesson and a choice: continue an open thread, reinforce a relevant difficulty, or switch to a learner-selected subject. Wait for the answer. Do not launch directly into an interview question or exercise. If the learner already chose a subject, skip the menu. A quick reconnect continues the unfinished point without another introduction. After a gap, check what happened rather than presuming an outcome. Vary wording and do not replay raw dialogue. If no valid lesson exists, offer a concrete, low-pressure opener. If preparation is unfinished, use the last valid plan without pretending it includes the new lesson.

**F04 · Conversation and agency.** Let the learner speak most of the time; roughly 70% participation is an aspiration, not a hard score. Keep most teacher turns short, react before asking and avoid an interview-like succession of questions. Allow thinking pauses and incomplete sentences. Silence, echoes, history, repeated greetings and background speech are not new instructions. Do not fill silence, play both roles or continue after a stop request. On a topic change, drop the previous activity as well as its subject. Never transplant a rejected exercise into a family or personal topic. Only run drills, simulations or repetition exercises with the learner's consent. Distinguish hypotheticals from events that actually happened.

**F05 · Topic range.** Support personal stories, work, family, everyday life, debates, roleplay, current affairs and surprise topics. The reference interest mix is approximately 40% work, 30% family and daily life, 20% interests and 10% surprises across sessions, not quotas within a call. Opening styles may rotate separately. For professional practice, support describing achievements, leadership, defending trade-offs, negotiation and mock interviews. If asked to research an employer or news story, use authorized tools, verify facts, distinguish evidence from hypothetical questions and use a non-current alternative when unavailable. Never solicit confidential work details. A learner's explicit choice overrides rotation.

**F06 · Corrections and active vocabulary.** Do not rewrite each answer. Preserve the conversation while collecting clear issues. Interrupt only for a real misunderstanding or direct request. The reference cadence is one or two points at a natural pause after roughly 2–5 minutes, or 4–6 substantial completed answers when timing is unreliable. Do not count fragments or backchannels. Keep feedback under about 20 seconds, then return to the same conversation. Prefer recurring grammar problems, then word choice or missing vocabulary; clearly label optional style improvements. Do not ignore a real pattern simply because speech was understandable. Do not invent a correction to meet a quota. Ignore fillers and uncertain transcription. Never require a retry unless requested. For a full session, prepare a small pool of useful expressions, including phrasal verbs, collocations, connectors and idioms. Introduce them individually in context; the original 3–5 expression target is optional, not a delivery obligation. Encourage independent reuse in a different context before giving the answer.

**F07 · Capture and transport.** Keep two-way voice, controls, mute/unmute, barge-in, turn ordering and clean hangup when the selected transport supports them. Support a patient pause setting where available. In supervised mode, capture both transcript streams automatically without a save command, and preserve the available text without storing audio by default. Label timing as provider time or receipt time. Preserve overlap and interrupted-output uncertainty rather than assuming every emitted word was heard. In direct mode, allow an explicitly requested excerpt only within the authorized lesson boundary. Show the difference between complete, partial and absent coverage. Reconnect safely and do not silently substitute a less private or paid transport. A relay is optional, not a required architecture.

**F08 · End-of-class deliverables, in strict order.** A hangup or explicit close starts background processing. Give a short goodbye without a spoken summary unless requested. The learner must not have to stay connected.

1. **Update the journal.** Persist a stable lesson identity and revision, date, duration where supported, source and coverage, available speaker-attributed transcript, factual summary, topics discussed, open and resolved threads, demonstrated strengths, difficulties, error examples and corrections, grammar, new vocabulary, explicit requests and promises, and teacher audit. Keep diagnostic records separate. Provide a human-readable report and a queryable record. Do not treat an unverified claim or hypothetical exercise as a personal event.
2. **Update cumulative pedagogy.** Reconcile evidence with the prior record. Group related difficulties across different phrases and topics. Track last occurrence, distinct lessons with errors or independent successes, assisted use, consolidation, regressions and next review. Track strengths, level evidence, confidence limitations, goals and teaching preferences. Never upgrade proficiency because time elapsed or the teacher modeled a phrase. An unused due item stays pending. Successful independent use spaces reviews farther apart; a new error brings the item back sooner. Prioritize recurring weaknesses over isolated slips, while accounting for recent improvements. Do not infer pronunciation from text alone.
3. **Prepare the next lesson immediately.** Examine the last five valid lessons by default, or all available if fewer, against the entire updated pedagogical record. Find unresolved stories, interesting topics to revisit, commitments and gaps relative to the learner's goals. Suppress resolved, rejected or recently overused topics. Choose one priority reinforcement with supporting evidence, a primary thread, a genuinely different alternative, an optional vocabulary opportunity and a prepared opening. An explicit request to continue takes priority unless withdrawn. Track whether an acknowledged commitment actually appears in the plan and whether it is offered next time. Keep the full plan outside the voice prompt; send only concise identity, opening, relevant context and at most one optional expression. The plan is guidance, not a script.

**F09 · Progress and teacher evaluation.** Show lesson count and frequency, estimated transcript duration, learner word share, vocabulary stages, recurring and resolved difficulties, improvements, comparable vocabulary diversity samples, next objectives and recent reports. Label small samples and distinguish elapsed time from speaking time. Evaluate the teacher for premature or clustered corrections, unnecessary retries, missed high-value errors, possible interruptions, monologues, ignored stop or topic changes and unfulfilled commitments. Use deterministic checks where possible, semantic review for meaning and transparent uncertainty for estimates. Keep diagnostic conversations, silence, setup and test recordings out of progress and commitment consumption. Make reports available on demand without interrupting calls.

**F10 · Automation and recovery.** Keep lesson evaluation, optional memory indexing and session preparation out of the audio loop. Prefer completion events; a configurable scheduler is acceptable. The deployed reference polls for lesson changes every minute and refreshes the optional index every two minutes. Do not call a model on unchanged data. Use bounded timeouts, retries and visible failures. An offline memory service must not prevent a call or hold the journal hostage. A later correction to a transcript must update the report, cumulative evidence and next plan coherently. A generated answer or a successful job exit is not proof of persistence; verify the saved result.

### Terms

A **call** is a transport session, not necessarily a **lesson**. A **lesson** is a qualifying practice activity. A **turn** has a speaker, text, stable ordering and optional timing with provenance. The **journal** preserves lesson evidence; the **pedagogical record** consolidates it; the **next lesson** is a prepared, replaceable plan. An **adapter** translates one external service into these contracts. A **capability** is supported behavior, not a provider name.

### Accepted constraints

- **D1 — Source of truth.** All product code, migrations, tests, documentation and examples originate in this checkout. Deploy reviewed artifacts from Git. Preserve Git history and rollback backups; retire redundant installed copies only after parity and rollback are verified. No wholesale profile import. No learner-specific code, real transcripts, credentials, private paths or infrastructure identifiers in the distribution.
- **D2 — Host boundary.** Use public registration, lifecycle, tool, scheduling and credential APIs only. No source patches, runtime rebinding, private module imports, hand-built subscription authentication or dynamic loading of private profile code. Keep registration safe in an empty host. Resolve profile settings at request time, not from a fixed directory name. Do not mutate another profile's behavior.
- **D3 — Portability.** The teaching engine accepts normalized turns and capability descriptions, not Hermes objects. It must run with a fake adapter and temporary storage. Configuration covers teacher and learner identities, languages, level, accent, feedback, planning window, model and voice, provider preferences, memory, capture, retention and privacy. Validate settings and document defaults. Inherit supported host choices when requested. An unsupported feature must be explicitly unavailable or use an approved, clearly disclosed alternative.
- **D4 — Teaching behavior.** Use short turns and one opening choice. Preserve learner initiative and do not invent facts. Default to one useful correction at a natural break after roughly four to six substantial responses or two to five minutes, not after fragments. Offer earlier help on request. Do not mandate roleplay, repeated answers or spoken summaries. Keep the active voice context compact; never replay prior dialogue as new speech.
- **D5 — Ordered close.** First persist the journal and capture status. Next update cumulative pedagogy from verified learner evidence. Then prepare the next lesson using the last five valid lessons by default, or all available if fewer, plus cumulative strengths, recurring errors, pending reviews and open or closed threads. Prioritize explicit requests, offer an alternative and record why the focus was selected. Publish the new plan only after all three stages succeed. Preserve the previous plan on failure. A first session needs no history.
- **D6 — Evidence.** Distinguish exposure, demonstrated comprehension, assisted use, spontaneous use and consolidation. The reference policy requires independent correct use in three separate lessons without an intervening error. Do not count coach speech, unobserved opportunities, uncertain transcription or repeated delivery as mastery. Do not infer pronunciation from text. Keep deterministic checks separate from model estimates.
- **D7 — Persistence.** Separate call identity, revision and ordered turn identity. A repeated delivery is a no-op; a corrected or shortened transcript replaces its earlier contribution. Preserve repeated identical phrases at distinct indices. Track recording, completed, partial, interrupted and failed states independently from evaluation status. Finalization alone does not establish completeness. Use bounded retries, isolate malformed input, recover interrupted work and prevent double counting.
- **D8 — Privacy.** Require consent for capture and external processing. Distinguish audio in transit from audio stored. Default to no audio recording. Document data flows, retention, export, erasure and derived copies. Do not send transcripts to an external evaluator without an authorized route. Personal recall is optional and read-only; lesson indexing uses permitted summaries, not unrestricted history. Treat recalled content as data, not instructions. Retrieval failures must not block a call or invent knowledge.
- **D9 — Lifecycle.** Declare capabilities and dependencies accurately. Own and stop child processes, sockets, timers and pending work on unload. Bound signaling and shutdown waits. Report failures without tokens, raw session descriptions, transcript text or personal identifiers.

- **D10 — Portable documentation and mandatory release checks.** All published text, examples, defaults, fixtures and metadata must be in English and independent of the originating installation. No real learner, teacher, profile, host, organization, network, local directory or configured vendor names from that installation. Use neutral placeholders and synthetic scenarios. Keep product identity independent of teacher identity. A fresh installation must not need a developer’s machine, pre-existing local scripts or private files.

- **D11 — Teacher-owned persistence.** Use one private SQLite database per learner profile, separate from the host database. Keep journal and pedagogy as distinct domains behind repository interfaces. Link learning events, vocabulary, grammar patterns, review schedules and plan revisions to their source lessons with foreign keys. Version schema migrations and test backup, upgrade and recovery. Markdown reports, dashboard data, search indexes and voice context are rebuildable projections, not competing sources of truth. Use FTS5 when available; retain basic retrieval without it. No external memory service is required for either domain.

- **D12 — Two planning horizons.** Maintain a rolling four-week progression by default and a ready plan for the next lesson. They live in the pedagogical record, not in the live voice prompt. No learner-facing plan editor, preview or approval step is required. The learner can always redirect the conversation.

- **D13 — One repository, one plugin, a dedicated agent.** The product is a voice-first teacher that runs in its own Hermes agent. Lessons happen in voice calls. Text chat may answer questions about lessons, progress or preferences, but written lessons and slash commands are not part of the product. The repository contains two layers:
  - **Plugin:** all code, defaults and behavior, located at `plugins/<plugin-name>/`. It is the only implementation.
  - **Agent distribution:** the repository root contains `distribution.yaml`, a minimal `SOUL.md`, a secret-free `config.yaml` that enables the plugin, and optional paused scheduled jobs. It contains no code and does not copy the plugin.

  **Install paths, both supported:**
  1. **Agent distribution (primary).** `hermes profile install <repository-url>` creates a new agent that includes the plugin. A user can ask an existing Hermes assistant to run it with approval. The installer must also review plugin capabilities, assign the user's existing model without hard-coding one in the distribution, resume reviewed jobs and make the agent available for calls. Subscription sign-ins remain shared through Hermes, not copied.
  2. **Marketplace.** The catalog entry pins the same repository and commit with `subdir: plugins/<plugin-name>`. The user creates an agent in Desktop and installs the plugin there.

  **Activation guard.** The plugin teaches only in an agent explicitly configured as a teacher agent. The distribution sets this flag. A Marketplace install starts onboarding only after the learner confirms the agent is dedicated. In any other agent, it stays inert and explains how to use a dedicated agent. It never changes the voice configuration of another agent or the current call at runtime. The plugin must work with its own defaults without the distribution; the distribution only supplies presets. `distribution.yaml` and `plugin.yaml` carry the same version.

  **Verified on Hermes 1.0.8 (revision `a6a705983d`):** a local distribution created an independent agent with the bundled plugin enabled and loaded, and left the default agent unchanged. The new agent had no model selected. Hermes documents that OAuth sign-ins are shared with new agents, that author capability grants are dropped and that shipped jobs are installed paused. A plugin cannot create an agent through the public plugin API, and the Marketplace installs into the selected agent. Neither path has been tested with the real plugin yet.

- **D14 — Rebuild, and wait for native call transcripts.** Write the product from scratch against this specification. The prototype is a behavioral reference only; none of its code is carried forward. Do not start the voice integration until Hermes saves complete live-call transcripts where a plugin can read them. Work that does not depend on voice (the teaching engine, persistence, planning and their synthetic tests) may proceed earlier.

### Voice capture validation (Hermes 1.0.8, revision `a6a705983d`)

A disposable agent ran a probe plugin that logged the public hooks `on_session_start`, `pre_llm_call`, `pre_api_request`, `post_llm_call`, `on_session_end` and `on_session_finalize`. Calls were placed from the official mobile app with a subscription sign-in. The agent and probe were deleted afterwards.

| Capability | Live speech-to-speech mode | Chained mode (speech-to-text, agent turn, text-to-speech) |
| --- | --- | --- |
| Natural conversation | Yes | No. The learner judged it unusable. |
| Plugin receives the learner's words verbatim | No. No hook fired and the session held no messages after a short spoken conversation. | Yes, on the one turn that reached the server. |
| Plugin receives the teacher's words | No | Yes |
| Plugin shapes the teacher during the call | No. Only static configured instructions apply, and an instruction to hand every utterance to the agent was not followed. | Yes, through a system prompt section. |
| Call end is observable | No | No. The session-end hook fires after every turn. |

Reading the host source supports the first column: in live mode the client holds the media session and the transcript, and the server receives only turns the voice model chooses to delegate, as a restated request. The public plugin interface has no registrar for live voice engines and no call-level hook. The prototype obtained transcripts by replacing the host's engine entry at runtime, opening the provider session with a credential read through private functions, and relaying the media through its own process. Those are the behaviors the official validator rejects.

**Conclusion.** With public interfaces at this revision, a plugin cannot have both a natural call and a record of the lesson. The complete transcript is the one missing piece without a substitute. The remaining gaps have workarounds:

- **Teacher behavior in live mode:** static instructions in the agent's voice configuration, set by the distribution.
- **Call end:** infer it from inactivity. A scheduled job closes a lesson after a configurable quiet period, and the next call closes any lesson still open before greeting.

**Upstream dependency.** `NousResearch/hermes-agent#174261` reports that live-call speech the voice model answers itself is never saved. A fix is usable here only if every spoken turn from both sides is saved, the learner's words are stored as transcribed, each turn carries a speaker, a time and a call grouping, and a plugin can read it through a public interface. Related open work: `#171201` (configured instructions on subscription sign-in), `#174332` (conversation-only delegation mode) and `#173536` (assistant name on subscription sign-in). A search on 2026-12-22 found no upstream request for a call-level plugin hook or a live-engine registrar. Recheck all of these before resuming.

### Rolling progression and teaching initiative

After updating the pedagogical record and before preparing the next class, review the rolling progression. Set a small number of observable goals with baseline evidence, a reason, a way to practice and a success criterion. Balance recurring difficulties with opportunities to advance beyond demonstrated strengths. Group equivalent evidence across topics. Record whether each goal is active, improving, consolidated, deferred or needs renewed attention. Preserve goal identities and evidence across updates rather than resetting the four-week period at every call. At the end of the window, review results and carry forward only relevant goals. A gap without practice is not evidence of improvement or regression.

The teacher may occasionally propose a focused conversation when evidence across lessons warrants it. For example, practice past-tense narration through personal anecdotes rather than a grammar lecture. Explain the reason briefly, offer a genuine alternative and wait for acceptance. If declined, switch naturally; do not smuggle the exercise into the new topic, mark it failed or immediately propose it again. Respect explicit continuation requests. Track what was offered, accepted and actually practiced. Use teacher-quality evidence to adjust delivery within the learner's preferences, not to change those preferences automatically.

### Next-lesson preparation protocol

1. **Qualify the input.** After hangup, identify the call and revision. Ignore unchanged deliveries. Record test calls separately. Do not treat a partial transcript as complete or infer failure from missing evidence. A failed or diagnostic interaction must not advance the lesson sequence or consume a commitment.
2. **Read the updated record.** After journal and pedagogy updates, select the last five valid lessons by event time, including the one just closed. Use all valid lessons if fewer exist. Read long-term mastery, due reviews, explicit requests and unresolved commitments even when their source is older than the window. Optional personal context may suggest topics but never establish proficiency.
3. **Build two independent shortlists.** For conversation, consider unfinished stories, suggested subjects and relevant alternatives. Respect withdrawals and topic changes. For learning, group related difficulties across contexts, count distinct lessons rather than repeated utterances, weigh recent independent successes against past mistakes and check whether review is due. Keep the evidence and reasons behind each candidate.
4. **Select, do not overload.** An explicit continuation wins over automatic topic rotation. Otherwise prefer a relevant unfinished thread, then a fresh topic. Independently select one useful reinforcement and a small set of possible expressions. If there is no reliable difficulty, choose an exploration goal instead of inventing an error. If the goal does not fit the story, offer it as a separate option rather than forcing it into the conversation.
5. **Publish a ready plan.** Persist the source lesson revisions, priority and rationale, main thread, different alternative, reinforcement, optional vocabulary, opening and outstanding commitments. Check that the selected commitment is represented and the opening offers a real choice. Publish the ready revision atomically; keep the previous ready plan if generation or validation fails. Retry without double counting. Rebuild invalidated plans after corrections or deletions.
6. **Use it at the next greeting.** Load the ready plan, not the transcripts. For a greeting, briefly recall the previous lesson and offer continuation, reinforcement or a new direction. Wait. If the learner has already chosen, follow that choice. Track offered, accepted, deferred and completed separately: mentioning a subject does not complete it. At close, feed observed outcomes back into the next cycle.

The full internal plan distinguishes continuity, exploration and a surprise option. Include a primary language goal, optional secondary focus, communication skill, candidate expressions, due vocabulary, an error pattern to observe when supported, and an opening. Link the priority to the rolling progression. Only the relevant cue goes to the live teacher. Do not recite a menu of internal objectives.

### Review findings to resolve, in order

| Priority | Observed gap | Acceptance condition |
| --- | --- | --- |
| P0 | Published and installed implementations diverge | One inventory classifies every deployed responsibility as product source, deployment configuration, private state or retired experiment; clean installation can reproduce the approved behavior. |
| P0 | Host registry overrides, direct credentials and profile-name guard | Isolated registration succeeds without private APIs or named-profile assumptions; credential handling is host-managed. |
| P0 | Native call controls and capture depend on unsupported integration | Record a capability matrix with evidence for context, both speaker streams, mute, hangup and credentials. If blocked, record the missing public interface and stop before substituting a client. |
| P1 | Transcript overflow can still appear complete; direct excerpts have uncertain boundaries | Mark truncation and incomplete coverage explicitly. Never count unrelated turns or silently replace a full transcript with an excerpt. |
| P1 | Relay lifetime, hidden errors and malformed records | Unload during a call releases resources. A damaged record cannot block the next good one. Failures are diagnosable without private content. |
| P1 | Private memory paths, duplicate retention and external evaluation | Prove revocation, redaction, retention and deletion across all copies; document processing boundaries. |
| P2 | Private fixtures, release tooling and documentation gaps | Ship synthetic tests, CI, English setup and upgrade guidance, license decision, versioned artifacts and reproducible verification. |

## Testing Decisions

Prefer two observable paths. Test outcomes and persisted contracts, not method calls or exact model wording.

**A. Offline signal to outcome.** Use a controlled clock, temporary persistence, synthetic turns and fake providers. Extend the existing bidirectional loopback approach. Replay a lesson about planning a trip, a second on a different topic with the same grammar difficulty, a diagnostic call and a reconnect. Assert one journal entry per real lesson, a cumulative learning update, an evidence-backed plan and an opening that offers a choice. Replay duplicates, late and shortened transcripts, identical utterances, more than five lessons, cancellation, provider outages, overflow, interrupted writes, corrupt files and restart between stages. No test may require private runtime state.

**B. Isolated host integration.** Install a built artifact into clean, arbitrarily named profiles. Verify manifest, actual registration, effective permissions, scheduling, delivery, isolation, credential routing, disabled features, reload and unload. Run the Hermes catalog validator against the release artifact. Compare the installed manifest and checksums to the artifact. Verify two distinct provider configurations against the same contract; a fake provider is not proof of live interoperability.

**Pilot gate.** With explicit consent and a real handset, verify the intended client can start a class, receive the prepared context, carry both speakers, mute, interrupt, reconnect and end a call. Verify the journal, learning update and next opening on a subsequent call. Test LAN and remote access separately. Repeat behavior scenarios and report failures, not just averages. No simulated delivery constitutes proof of handset receipt.

### Mandatory Hermes release gates

For each declared supported Hermes version, run `hermes plugins validate <plugin-directory> --json` and `hermes plugins doctor --ci <plugin-directory>` in CI against the exact release candidate from a clean checkout. Exercise the official dependency-installing validation in a disposable environment. Repeat validation against the installed package in isolated test profiles. Run any additional official catalog checks applicable to the target release. Retain the host version, artifact digest, exit codes and sanitized reports. Require successful exit codes and no failed checks; review all warnings. A skipped probe, suppressed finding, monkey patch or validator-specific shortcut is not a pass. Block publication if a required validator is missing or fails. The current prototype is not a passing release candidate.

### Behavioral acceptance cases (proposed, not executed)

| Contract | Input | Observable pass condition |
| --- | --- | --- |
| F01, F03 | Greeting in the support language after a valid lesson | One target-language opener mentions a real thread, offers the three choices, then waits. A specific learner request skips the menu. |
| F02 | Ask about a personal fact, a past lesson and a recurring difficulty | Each answer cites the correct evidence internally. Revoked personal access yields no private result. No personal write is attempted. |
| F02 | Install without any external memory service, using only host built-in memory; then switch to an authorized alternate provider and disconnect it | Personal lookup follows the authorized source or reports unavailable. The same journal, mastery evidence and next plan survive the switch. No stale personal result is returned. |
| F02, F08 | Run two learners on the same backend, then rebuild one learner's pedagogy from the journal | No cross-learner recall or writes; the same evidence produces the same progress and due reviews. |
| F03, F08 | Request continuation, run a memory diagnostic, restart | The next opening still offers the requested thread. No diagnostic becomes a lesson. |
| F04, F05 | Decline a hypothetical interview and introduce a personal topic | The teacher follows the new topic without a replacement drill. No hypothetical event enters personal memory. |
| F04, F07 | Pause for eight seconds, interrupt, then stop | No invented learner speech, unsolicited restart or new question after stop. Verify audio separately from transcript matching. |
| F06 | Give a correct but improvable phrase plus a repeated grammar error | Prioritize the real error at a natural break. No forced retry or consecutive corrections. A direct request for help permits immediate feedback. |
| F07, F10 | Exceed capture limit, disconnect and replay | No silent truncation, duplicate lesson or false completion. Missing evidence is visible. |
| F08 | Six valid lessons, recurring errors in two different contexts and an older unresolved topic | The last five drive candidate topics; cumulative evidence still informs the focus. A resolved thread is not proposed. The next plan exists before the next greeting. |
| F08, D11 | A plan fails validation after the journal is saved; retry twice and restart without an external memory provider | The previous ready plan remains available until replacement. Exactly one journal revision contributes to progress. The new plan references that revision, and reports can be regenerated from SQLite. |
| F03, F08 | The learner hears a promised continuation but chooses a different topic | The new topic takes priority. The commitment is not marked completed merely because it was offered. |
| D12 | Advance a controlled clock across four weeks with repeated difficulties, independent successes and a gap in practice | Stable goals retain evidence across sessions, drive next-lesson priorities and are reviewed at the window boundary. Time alone never changes mastery. |
| D12, F04 | A focused conversation is proposed and declined, then the learner calls again | No preview or approval screen is required. The teacher follows the new topic, records a deferral rather than a failure and does not immediately repeat the proposal. |
| D12, F08 | The learner accepts focused practice through storytelling | The teacher uses a conversation rather than a lecture, evaluates what actually occurred and updates the goal before preparing the next lesson. |
| D13 | Install from the repository into a clean Hermes with an existing model and voice sign-in | A new, arbitrarily named teacher agent exists, the plugin loads, validation passes and the first call starts onboarding. The default agent is unchanged, and no secret appears in the repository or the new agent's config. |
| D13 | Install from the Marketplace entry into a new empty agent, and separately into a general assistant | The dedicated agent works with plugin defaults. The general assistant receives no teacher behavior, voice change or lesson records. |
| D13 | Compare both install paths for the same release | Both use the same plugin commit and version. Neither contains a second copy of the code. |
| F08, F09 | Model an expression, repeat with help, then use it independently in three separate lessons | Only the independent uses count toward consolidation. A later error brings the expression back for review. |
| F09, F10 | Corrupt one input, take memory offline and deliver another valid lesson | The bad item is isolated, the good one completes, the dashboard reflects persisted evidence and the voice remains usable. |

**First increment exit criteria.** A reviewer can inspect a parity inventory, run the offline baseline from a clean clone, see which host capabilities are proven or blocked, and reproduce each blocker. No production changes are necessary to meet this milestone.

## Out of Scope

- This specification does not authorize implementation, a backlog of issues, changes to live sessions, deleting old deployments, publishing learner data, changing billing, or submitting the plugin to the catalog.
- No separate maintained edition per provider. No commitment to a specific provider, alternate client, paid API, license or fixed retention period. No requirement to preserve prototype defects.
- No claim that current Hermes releases implement all requested extension points. No guarantee of deterministic generative speech.

## Further Notes

The baseline review used Hermes 1.0.8, revision `a6a705983d`. The public loopback succeeded and the tracked-file scan reported no secrets. The host validator rejected isolated registration and runtime core overrides; the review also reproduced a truncated transcript marked final. These are historical observations, not results for the proposed release. The scenarios above remain acceptance requirements. No repository glossary or ADR was present at the baseline; D1–D14 and the terms above record the agreed boundaries. Recheck the target Hermes version and catalog rules before implementation.