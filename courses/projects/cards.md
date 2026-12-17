# Recall cards for the review deck. One "=== <module id>" per module, then Q:/A: pairs.
# Backticks become code. Editing a question resets that card's schedule.

=== m0
Q: What does a portfolio project need to show, beyond the fact that it ran once?
A: How well it works, how you know, what it costs, where it breaks, and what you decided along the way.

Q: Name the seven parts of a proof pack.
A: A headline with a number, a 90-second video, a live URL or one-command run, an evaluation table, architecture and decision records, cost/latency/limits, and a write-up.

Q: What two things must every reported evaluation result include?
A: A baseline to compare against and the sample size n.

Q: How do you check a model grader before trusting it?
A: Grade about 30 outputs by hand, run the model grader on the same ones, and report agreement; below roughly 85%, fix the grader.

Q: Why keep a held-out split in the evaluation set?
A: If you tune against every case, the score measures memorization of the test; held-out cases show real performance.

Q: What are the five beats of the three-minute demo?
A: The problem, the happy path live, a failure shown on purpose, the evidence, and what you'd do next with a real user.

Q: Why show a deliberate failure in a demo?
A: It shows you anticipated risky cases and built safe behavior, answering the reviewer's unspoken worry.

Q: What is a decision record?
A: Half a page: context, options considered, the choice, and its consequences.

=== m1
Q: Why design MCP tools from operators' questions rather than from the backend APIs?
A: A small set of specific tools, each answering a real question and safe with any arguments, beats exposing every endpoint or a raw command line.

Q: What should every netops-mcp tool have built in?
A: Typed arguments, a time window, a row cap, and a shaped result (counts first, a truncated flag, untrusted text labeled).

Q: What is the structural defense against an instruction injected into a syslog message?
A: The server has no tool that changes anything, and its backend credentials are read-only, so the injection has nothing to call.

Q: Under the 2026-07-28 MCP spec, what OAuth role does a remote MCP server play?
A: An OAuth 2.1 resource server: it validates tokens issued by a separate authorization server; it doesn't issue them.

Q: Which RFC must MCP servers implement so clients can discover the authorization server?
A: RFC 9728, OAuth 2.0 Protected Resource Metadata (served at `/.well-known/oauth-protected-resource`).

Q: Why must the server check a token's audience?
A: Tokens are bound to the server's canonical URI; checking audience stops a token issued for another service being replayed here.

Q: What changed about sessions in the 2026-07-28 spec?
A: The `Mcp-Session-Id` header is gone; the transport is stateless, so any instance can serve any request behind a plain load balancer.

Q: Name the three layers of least privilege in netops-mcp.
A: Read-only backend credentials, a tool surface with no write path, and per-backend token scopes checked inside each tool.

Q: Why is the NetOps triage agent a separate service from the MCP server?
A: The server is a read-only tool layer; orchestration (parallel gathering, approvals, rechecks, actions) belongs in a layer above it, with its own scoped credentials for any action.

Q: How do you make a LangGraph run wait an hour?
A: Pause it with `interrupt` and have a scheduler resume threads whose time is due; LangGraph has no built-in timers.

Q: In the triage extension, which change can go live automatically and which only as a proposal?
A: Confirmed examples can join automatically behind the held-out gate and a canary; prompt changes are only proposed for a person to approve.

Q: Why sample alerts the model closed by itself?
A: People only give feedback on alerts routed to them, so misses in the auto-closed branches would otherwise never be seen.

=== m2
Q: Why chunk board policies by section rather than fixed token counts?
A: Sections are the unit people cite, and fixed chunks split rules from their exceptions mid-sentence.

Q: What should a policy chunk carry besides its text?
A: Policy number, title, kind (policy or procedure), adopted and revised dates, legal references, and a short header prepended to the text.

Q: When does keyword search beat vector search for policy questions?
A: For exact identifiers like policy numbers and statute citations, which embeddings handle poorly.

Q: What does reciprocal rank fusion do?
A: Combines several rankings by summing 1/(k + rank) for each item, so items ranked high by either search rise to the top.

Q: How do you guarantee each claim in an answer is supported?
A: Return structured claims with chunk ids and quotes, check in code that each id was retrieved and each quote appears in that chunk, drop failures, and abstain if none survive.

Q: Why show the revised date on every citation?
A: Policies change; the date lets readers judge currency and protects you when a policy changes after the last ingest.

Q: What are the four configurations to compare in the policy evaluation?
A: No retrieval, keyword only, vector only, and hybrid with reranking.

Q: Why use the district's own published policies instead of WSSDA's model policies?
A: WSSDA's library is a subscription service for districts and agencies; each district's adopted policies are public and are the ones that govern.

Q: Is a reader's flag a label?
A: No. It's a lead: you sort it (retrieval miss, misread, not covered, mistaken) and only confirmed failures become evaluation cases.

=== m3
Q: Why can't one vector search answer "which of our devices are affected by this month's advisories"?
A: The answer needs a join with the inventory, version comparisons, configuration conditions and a ranking; similarity search does none of those.

Q: In exposure analysis, what does the model do and what does code do?
A: The model plans and reads prose conditions; code compares versions, joins data and checks the report against the evidence.

Q: What is the evidence ledger in an agentic retrieval loop?
A: A record of every tool call and result; the report may only state what the ledger shows, and it doubles as an audit trail.

Q: What must a report do when the loop stops on its budget?
A: Say so, and list the sub-questions it didn't finish; a partial answer presented as complete is the dangerous failure.

Q: What does the Cisco openVuln API let you query by version?
A: Its Software Checker integration: advisories affecting a given version of ASA, FMC, FTD, FXOS, IOS, IOS XE, NX-OS or ACI-mode NX-OS.

Q: What does absence from the CISA KEV catalog tell you?
A: Only that CISA hasn't listed evidence of exploitation; the device may still be affected and need patching.

Q: Why weigh recall above precision for affected devices?
A: A missed affected device is worse than a false alarm.

Q: How can the exposure evaluation grade itself?
A: A deterministic script computes the correct affected sets, KEV flags and fixed versions from the frozen snapshot.

Q: What does `Send` do in LangGraph?
A: Starts one branch of a node per item, each with its own payload, all in the same super-step: map-style fan-out.

Q: Why can a subgraph duplicate your ledger?
A: If it shares a key with an appending reducer, returning its state re-appends the parent's entries; keep new items in a separate key and return only those.

Q: Why can't the improver raise MAX_STEPS?
A: The budget is a limit you set; an improver allowed to raise it would "fix" every failure that way.

=== m4
Q: Why measure your agreement with the labeling model before fine-tuning?
A: The student can only be as good as the labels; below about 90% agreement on actions, fix the guide or prompt first.

Q: Why split log data by template family rather than randomly?
A: Lines from the same template in both train and test inflate scores; holding out whole templates measures generalization to new message types.

Q: Why not report accuracy as the headline for syslog triage?
A: The important "page" class is rare, so a model that never pages can score over 99%; report macro F1 and page recall.

Q: What does LoRA train?
A: A small set of adapter weights instead of all the model's weights, which is why it fits on modest hardware.

Q: How does a triage cascade work?
A: The fine-tuned small model labels everything and escalates low-confidence lines to a large model.

Q: What does raising the cascade's confidence threshold trade?
A: More lines escalate: higher cost and latency, usually fewer missed pages.

Q: What gap is most worth explaining in the write-up?
A: The difference between scores on seen and unseen templates.

Q: When is automatic model promotion reasonable?
A: When people supply the labels, the metric is measured directly, frozen tests and a recall floor gate it, a shadow run comes first, and rollback is quick and automatic.

Q: What does a random sample add to uncertainty sampling?
A: It catches confidently wrong predictions, which uncertainty sampling never surfaces, and gives an unbiased estimate of live accuracy.

=== m5
Q: What is durable execution?
A: Saving a workflow's progress at key points so it can pause and resume exactly where it left off, even after failures or long waits.

Q: In LangGraph, what does `interrupt()` need, and how do you resume?
A: A checkpointer (durable in production) and a thread ID; resume by invoking with `Command(resume=...)` on the same thread.

Q: What happens to code before an `interrupt()` in the same LangGraph node when the run resumes?
A: It runs again, because the node re-executes from its beginning; keep side effects out of it.

Q: What does Temporal add beyond LangGraph checkpoints?
A: The run itself survives a process crash and another worker continues it; human steps can wait for days at no cost.

Q: What is an idempotency key for?
A: Letting the system that performs a side effect recognize a repeat and return the first result instead of acting twice.

Q: Why should the server that applies changes check the approval itself?
A: A bug, misrouted call or injected instruction could skip the workflow's step; the component with power to act is the last line of defense.

Q: How do you prove a workflow survives crashes?
A: Kill the worker process at every step boundary, restart, finish, and check every device's final state and that each was changed exactly once.

Q: Why is an in-memory checkpointer a trap?
A: It works in tests and loses every pending approval on redeploy.

Q: Why is deploying a graph risky while runs are paused?
A: Checkpoints store state and the next node names; renaming or removing nodes, or changing state meaning, can strand or break paused runs.

Q: Name three strategies for changing a graph with paused runs.
A: Additive changes only, a version in the state routed to the old path, or draining runs before deploying (migrating checkpoints as a last resort).

=== m6
Q: What is the average gap between turns in human conversation?
A: About 200 milliseconds.

Q: How is voice-agent latency defined?
A: Mouth to ear: from when the caller stops speaking to when the first audio of the reply reaches them.

Q: What starting targets did Twilio give for STT and model time to first token?
A: STT 350 ms (upper limit 500); model time to first token 375 ms (upper limit 750).

Q: About how much does a tool call add to a voice turn?
A: Roughly a second; one 2026 comparison measured 0.9 to 1.1 s in every architecture.

Q: How do you hide tool latency in a voice turn?
A: Speak a short natural line while the tool runs, prefetch once intent is clear, and keep tools fast.

Q: Which parts of a receptionist must never be left to the model's judgment?
A: AI disclosure, recording notice, emergency handling, and prices, hours and promises (from data files).

Q: How should voice agents be tested before customers hear them?
A: Scripted simulated callers through the text path first, then synthesized voice runs, then real calls including interruptions and bad connections.

Q: What may a feedback loop change in the receptionist?
A: Nothing in rules.py. Failed calls only add test callers; prompt and answer fixes are yours.

=== m7
Q: How often did repeated AI runs return the same brand list in the SparkToro study?
A: Less than 1% of the time; the same list in the same order less than 0.1%.

Q: What should an AI visibility tracker measure instead of rank?
A: A mention rate across many runs and prompts, with a confidence interval.

Q: Why build the prompt panel around intents with paraphrases?
A: Real people phrase needs very differently, but assistants return similar brand sets for the same intent.

Q: What did a 2026 variance study find was the largest systematic source of variation in brand answers?
A: Query language (26.5% of the variance).

Q: At a 25% rate with 360 answers, what's the margin of error?
A: About plus or minus 4.5 points (95% interval).

Q: Why use official APIs rather than scraping chat apps?
A: APIs are permitted and reproducible with documented settings; state clearly that you measured the API, not the app.

Q: Why store every raw answer?
A: The extractor will improve and you'll want to re-score old runs; raw answers also make the report auditable.

=== m8
Q: Where must tenant isolation be enforced in a multi-tenant copilot?
A: Below the model: the tenant comes from the authenticated session and is enforced by the database (row-level security) and tenant-scoped tool tokens.

Q: What does `FORCE ROW LEVEL SECURITY` plus a role without BYPASSRLS achieve?
A: Every query, even a buggy one, only sees rows for the tenant set in the session.

Q: How should ticket text be treated?
A: As attacker-controlled input: quarantined in the prompt as data, and unable to reach any action without technician approval.

Q: How does triage decide between classic and agentic retrieval?
A: Routine categories take the fast single-search path; investigation categories go to a budgeted agent.

Q: Which actions belong in a first version of the copilot?
A: Low-risk, reversible ones like restarting a named service, after technician approval; privileged, destructive and financial actions stay with people.

Q: What does it mean for evaluations to gate deploys?
A: CI runs every suite on each change and fails the build if any result drops below its bar.

Q: Name four operational features that make a copilot enterprise grade.
A: Tracing per ticket, cost per ticket with budgets, service levels with a fallback when the provider fails, and SSO with roles and an audit log.

Q: Why use thread IDs like `tenant:ticket` in the copilot?
A: So runs, checkpoints and traces can never be confused across client companies.

Q: Why judge a shared prompt change tenant by tenant?
A: An average can rise while one client gets worse; no tenant may drop more than the threshold.

Q: How does a kind of change earn automatic mode?
A: A run of approvals without edits plus a rehearsed rollback; any automatic rollback sends it back to proposals.

=== m9
Q: Under RCW 42.56.520, what must an agency do within five business days of a records request?
A: Respond: provide the records, point to them online, acknowledge with a reasonable time estimate, ask for clarification, or deny.

Q: What reasons can justify additional time for a records response?
A: Clarifying the request, locating and assembling records, notifying affected third parties, or determining whether information is exempt.

Q: May an agency require a requester to explain why they want records?
A: No; agencies may not distinguish among requesters or require a purpose (with narrow exceptions).

Q: Why does the navigator flag possible exemptions rather than redact them?
A: Both wrongful release and wrongful withholding are costly; the accountable records officer decides and cites the basis.

Q: How do you catch sensitive passages the flagger misses?
A: Run code detectors for patterned identifiers first, and have the officer review a random sample of unflagged passages.

Q: Why keep a ledger of every search query in records work?
A: So the agency can show the search was reasonable if a requester or court asks.

Q: What does WaTech's DATA-04 policy require of state agencies?
A: Use AI responsibly, incorporate the state's AI principles into AI-enabled systems, and consider the state's generative AI procurement, deployment and monitoring guidelines.

Q: What accessibility standard applies to state and local government web content under ADA Title II?
A: WCAG 2.1 Level AA; in April 2026 DOJ extended the compliance dates by a year.

Q: Why might the navigator's own logs and drafts matter legally?
A: They may themselves be public records, so retention should follow the agency's schedule.

Q: LangGraph versus Temporal for the records deadline?
A: LangGraph needs a scheduler you build to resume paused threads; Temporal has durable timers built in. Either is defensible with a decision record and a fake-clock test.

Q: Why can't the records navigator learn to flag less?
A: Learning only from unnecessary flags drifts toward releasing private information; the threshold is the records officer's setting.
