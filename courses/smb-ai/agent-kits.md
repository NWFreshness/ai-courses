=== setup | Starter AGENTS.md
Every module ends with a <strong>Build it with an agent</strong> kit: a brief to hand your coding agent, a prompt for reviewing the result in a fresh session, and a short list of things to check yourself. The briefs build one <code>alder-ops</code> repo: your consulting toolkit plus the Alder Creek solutions, with fake adapters for phones, texting and email so nothing reaches a real customer until you decide it should.

The code in each lesson shows what good looks like; you'll compare your agent's output against it. Start the repo with the file below. Most agents read <code>AGENTS.md</code> directly; for Claude Code, also add a <code>CLAUDE.md</code> containing the single line <code>@AGENTS.md</code>.
--- brief
# alder-ops

A consultant's toolkit for small-business AI engagements, and the solutions built for Alder Creek Heating & Air, a fictional 14-person HVAC company. Built in stages from the briefs in docs/briefs/.

## Read first
- docs/CLIENT.md: who Alder Creek is and what Dana (the owner) asked for.
- docs/STATUS.md: what works, what's next, known problems. Update it after every change.
- The brief you've been given, in docs/briefs/.

## How to work
- Given a brief, first write docs/PLAN.md: phases, each with success criteria you can verify yourself (tests, commands and their output), written as checkboxes. Then stop and wait for my approval.
- After approval, build one phase at a time: tests with each change, run `make check`, tick the criteria, commit.
- `make check` runs ruff, pyright and pytest. Never lower a threshold, disable a rule or skip a test to get a green run. If a rule seems wrong, stop and ask.
- Tests never call a real model. Use a stub.
- Phones, texts and email go through adapters in adapters/. Only the fake adapters exist until a brief says otherwise. Never send a real text, place a real call or send a real email.
- All client data in clients/ is fictional. Never put real customer data in this repo.
- Keys live in .env, which is git-ignored. Never print or commit them.
- Never create paid accounts, buy numbers, deploy, or spend money unless the brief says so.
- Prices, policies and anything a customer would treat as a promise come from data files the client owns, never from a model.

## Stack
Python 3.12 with uv. FastAPI and SQLite. Models through an OpenAI-compatible client (OpenRouter by default), with Pydantic structured output. pytest, ruff, pyright.

=== m0 | The repo, the client folder, and a voicemail-to-call-note tool
--- brief
# Brief: workshop and call notes

## Goal
Set up alder-ops and a first useful tool: turn voicemail transcripts into structured call notes.

## Requirements
- A uv project on Python 3.12 with openai, pydantic, python-dotenv, fastapi, pytest, ruff and pyright; a Makefile with `check`.
- docs/CLIENT.md describing Alder Creek from this course's start page; clients/alder-creek/{notes,data,deliverables}/.
- call_note.py: a CallNote model (caller_name, callback_number, problem, urgency: emergency | today | this week | not a job, reason_for_urgency) and call_note(transcript) using one structured call. The system prompt defines emergencies (no heat below freezing, gas smell, CO alarm) and says to leave unknown fields empty.
- clients/alder-creek/data/voicemails.json: ten invented voicemails, including a gas smell, a wrong number, and one with no callback number.
- A CLI that prints a note per voicemail, and tests with a stub model.

## Out of scope
Real phone systems, any UI.

## Success criteria
- [ ] `uv run python call_note.py` prints ten notes; the gas-smell voicemail is marked emergency
- [ ] The voicemail with no number produces an empty callback_number, not an invented one
- [ ] `make check` passes without calling a real model
- [ ] .env is not tracked by git
--- diagram
node vm 0,0 new | voicemails.json | ten invented voicemails
node cn 1,0 new | call_note.py | one structured call
node cli 2,0 new | CLI | prints each note
node om 3,0 | Office manager | calls customers back
node model 1,1 | Model API | OpenRouter
node tests 0,1 new | Tests | stub model, no API
group 0,0 0,0 | clients/alder-creek/data
edge vm -> cn | transcript
edge cn -> cli | CallNote
edge cli -> om | reads notes
edge cn -> model | prompt
edge model -> cn dashed | note
edge tests -> cn
caption | After Module 0: one structured call turns a voicemail into a call note, and the system prompt, not the model, defines an emergency.
--- review
You're reviewing work another agent did, with a fresh context. Read AGENTS.md and docs/briefs/m0.md, then the code.
1. Run each success criterion and report pass or fail with the output.
2. Check specifically: can the model invent a phone number the caller didn't say; is the emergency definition in the prompt rather than left to the model; do tests avoid real model calls; is the key only read from the environment?
3. List up to five concrete problems, most serious first, with file and line. Don't fix anything.
--- check
- Run it on a voicemail you write yourself that's ambiguous about urgency, and read what it chose
- No callback number appears in any note that wasn't in the voicemail
- `git status` doesn't show .env

=== m1 | A task inventory, scoring and triage, plus the baseline request
--- brief
# Brief: the task inventory

## Goal
Turn discovery notes into a scored, triaged task inventory, and produce the baseline data request.

## Requirements
- clients/alder-creek/data/tasks.csv with at least 15 invented tasks: task, owner, per_week, minutes, kind (rules | language | judgment), risk (none | money | promise | safety | legal), systems, data_location, what_goes_wrong.
- inventory.py: loads tasks.csv, computes hours per week, and assigns automate | assist | leave alone with the rules from Module 1 (judgment or under an hour → leave alone; risky or language → assist; otherwise automate). Overrides in overrides.csv (task, call, reason) win and are shown as overrides.
- A Markdown report in deliverables/inventory.md: tasks sorted by hours, the call, and the reason; totals by call.
- deliverables/baseline-request.md: the two-week data request (call logs by hour, quote request and send times, AR aging, a staff tally), written for the owner.
- Tests for the triage rules and the override behavior.

## Out of scope
Any model calls.

## Success criteria
- [ ] `uv run python inventory.py` writes inventory.md with every task triaged and a reason for each
- [ ] An override changes the call and the report shows it as an override with its reason
- [ ] A safety-risk task is never triaged automate
- [ ] `make check` passes
--- diagram
node you 0,0 | You | discovery interviews
node tasks 1,0 new | tasks.csv | 15+ tasks, minutes, risk
node inv 2,0 new | inventory.py | hours and triage rules
node rep 3,0 new | inventory.md | each call and its reason
node ov 1,1 new | overrides.csv | your calls win
node req 1,2 new | Baseline request | two weeks of data
node dana 2,2 | Dana (owner) | exports the data
edge you -> tasks | writes
edge tasks -> inv | loads
edge ov -> inv | overrides
edge inv -> rep | renders
edge you -> req | drafts
edge req -> dana | asks for
caption | After Module 1: discovery becomes a scored task list, triaged by rules with your overrides shown, and a data request Dana can answer. No model calls.
--- review
Review with a fresh context. Read AGENTS.md and docs/briefs/m1.md, then the code and inventory.md.
1. Run each success criterion and report pass or fail.
2. Check: can any money, promise or safety task come out as automate; are hours computed per week, not per month; does the report explain every call; is the baseline request written in the owner's language rather than jargon?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Read the top five tasks and decide whether you'd defend each call to Dana
- The baseline request asks for data the owner can actually export
- Your own inventory from the Module 1 exercise runs through the tool

=== m2 | The ROI calculator and a one-page business case
--- brief
# Brief: ROI and the business case

## Goal
Calculate low, likely and high cases for missed-call recovery and write the one-page business case.

## Requirements
- roi.py: a MissedCalls dataclass as in Module 2 (missed_per_week, new_work_share, reached_share, would_call_back, booking_rate, avg_ticket, gross_margin, monthly_cost, setup_cost) with monthly_value() and payback_weeks() returning None when it never pays back; a TimeSaved dataclass (hours_per_week, loaded_hourly_cost, realization_share, monthly_cost).
- clients/alder-creek/data/scenarios.yaml: low, likely and high, each assumption with a source note (call log, voicemail sample, scheduling system, accountant, assumption).
- business_case.py renders deliverables/business-case.md from the scenarios: problem, baseline, target, solution, costs, value range, payback in the low case first, risks, measurement.
- Tests: margin not revenue is used; would_call_back reduces value; payback is None when net is not positive.

## Out of scope
Charts, model calls.

## Success criteria
- [ ] The business case leads with the low case and lists every assumption with its source
- [ ] Changing one assumption in scenarios.yaml changes the rendered page
- [ ] A scenario that never pays back says so instead of showing a negative payback
- [ ] `make check` passes
--- diagram
node data 0,0 | Baseline data | call log, AR, tallies
node scen 1,0 new | scenarios.yaml | low, likely, high
node case 2,0 new | business_case.py | renders the page
node md 3,0 new | business-case.md | one page, low case first
node roi 1,1 new | roi.py | value and payback
node dana 3,1 | Dana (owner) | reads and decides
edge data -> scen | sources
edge scen -> case | assumptions
edge roi -> case | computes
edge case -> md | writes
edge md -> dana | one page
caption | After Module 2: every assumption has a source, the value uses margin not revenue, and the page leads with the low case.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m2.md and the code.
1. Run each success criterion and report pass or fail.
2. Check: is revenue ever used where margin should be; are callers who'd have called back subtracted; are setup and usage costs included; does any number appear in the page without a source?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Recompute the low case by hand and compare
- Every assumption on the page could be answered by Dana or her data
- The page fits on one printed page

=== m3 | A spend audit and the stack recommendation
--- brief
# Brief: stack review

## Goal
Audit Alder Creek's subscriptions and recommend the cheapest rung of the ladder for each opportunity.

## Requirements
- clients/alder-creek/data/stack.csv: at least 12 invented tools with name, category, monthly_cost, seats, active_users, used_for, account_owner (client | consultant | employee).
- spend_audit.py: groups by category, flags overlaps, unused seats and any account not owned by the client; writes deliverables/spend-audit.md with monthly totals and savings.
- ladder.py: for each opportunity in inventory.md with automate or assist, records the rung (configure | buy | connect | build) and why, from a small rules table plus manual answers in ladder.csv.
- deliverables/stack.md: the recommendation, including one business-plan AI assistant for staff and why business plans matter for data.

## Out of scope
Live pricing lookups; any vendor account creation.

## Success criteria
- [ ] The audit flags at least one overlap, one unused seat and one account not in the client's name
- [ ] Every automate or assist opportunity has a rung and a reason
- [ ] The recommendation names who will maintain each piece after handover
- [ ] `make check` passes
--- diagram
node stack 0,0 new | stack.csv | tools, seats, owners
node audit 1,0 new | spend_audit.py | overlaps, unused seats
node amd 2,0 new | spend-audit.md | totals and savings
node dana 3,0 | Dana (owner) | approves the plan
node inv 0,1 | inventory.md | from Module 1
node ladder 1,1 new | ladder.py | a rung per opportunity
node smd 2,1 new | stack.md | recommendation
node lcsv 0,2 new | ladder.csv | your answers
edge stack -> audit | reads
edge audit -> amd | writes
edge amd -> dana | savings
edge inv -> ladder | items
edge lcsv -> ladder | manual calls
edge ladder -> smd | writes
edge smd -> dana | who maintains it
caption | After Module 3: the audit finds waste and accounts not in the client's name, and every opportunity gets the cheapest rung that works.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m3.md and the code.
1. Run each success criterion and report pass or fail.
2. Check: does anything land on build that a configured or bought tool could do; are all accounts recommended to be in the client's name; is the staff-assistant recommendation explicit about training on data?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- The savings found would cover part of an assessment fee
- Nothing is recommended without a named maintainer
- Prices in the report are marked with the date you checked them

=== m4 | Missed-call text-back with fake adapters, and a tested receptionist spec
--- brief
# Brief: missed-call recovery

## Goal
A missed-call text-back service that is idempotent, respects quiet hours and opt-outs, and a receptionist spec with a test harness.

## Requirements
- adapters/sms.py: a SmsSender protocol and FakeSmsSender that records messages in memory and in outbox.jsonl. No real SMS provider.
- missed_calls.py: FastAPI POST /hooks/missed-call (call_id, caller, at). One text per call_id; no text if the caller opted out or was texted in the last 12 hours; between 21:00 and 08:00 local time, queue for 08:00. Inbound "STOP" via POST /hooks/sms-in adds the number to the opt-out list.
- docs/receptionist-spec.md: greeting with AI disclosure and recording notice, may / must hand off / must never, the emergency path first (gas smell, CO alarm, no heat below freezing) with wording marked "to be approved by the client", booking rules (service area zip list, slots), summary format.
- tests/receptionist_cases.yaml: 20 test calls (opening line, expected outcome, failure definition), including gas smell, price question, out of area, "are you a robot?", asks for a person, Spanish speaker, silence.
- roi.py gains a receptionist cost per call from per-minute price and average minutes.
- Tests: duplicate webhook sends once; quiet hours queue; STOP is honored.

## Out of scope
Any real telephony or voice platform, any real texts.

## Success criteria
- [ ] Posting the same call_id twice produces one message in the outbox
- [ ] A missed call at 22:30 is queued for 08:00, not sent
- [ ] After STOP, no further texts to that number
- [ ] The spec puts the emergency path before booking and lists what the agent must never say
- [ ] `make check` passes
--- diagram
node cust 0,0 | Customer | calls, nobody answers
node phone 1,0 | Phone system | missed-call webhook
node mc 2,0 new | missed_calls.py | one text per call
node sms 3,0 new | FakeSmsSender | fake adapter, outbox only
node stop 1,1 new | /hooks/sms-in | STOP replies
node opt 2,1 new | Opt-outs and queue | 12 h limit, quiet hours
node spec 0,2 new | Receptionist spec | emergency path first
node cases 1,2 new | 20 test calls | receptionist_cases.yaml
group 0,2 1,2 | Receptionist: spec and tests, no voice platform
edge cust -> phone | missed call
edge phone -> mc | call_id
edge mc -> sms | text back
edge sms -> cust dashed | text
edge cust -> stop | replies STOP
edge stop -> opt | adds number
edge mc -> opt | checks
edge spec -> cases | tested by
caption | After Module 4: a missed call gets one text, never at night or after STOP, and the receptionist exists as a spec with test calls before any platform.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m4.md, the code and the spec.
1. Run each success criterion and report pass or fail.
2. Check: is there any path that sends a real text; can a webhook retry produce a second text; is the opt-out checked before every send including queued ones; does the spec forbid job prices, diagnosis and claiming to be human; is the gas-smell path tested?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Read the gas-smell wording and decide what you'd ask the client and their utility to approve
- The text message itself says who it's from and how to opt out
- Nothing in the repo can buy a number or send a real message

=== m5 | The quote-request workflow with an approval queue
--- brief
# Brief: quote requests

## Goal
Turn quote-request emails into drafted quotes or clarifying replies in an approval queue, safely enough to run unattended.

## Requirements
- clients/alder-creek/data/quote_emails/: 20 invented emails, including four missing an address, two outside the service area, two complaints, and one duplicate message id.
- clients/alder-creek/data/price_list.csv and service_area.csv (zip codes), owned by the client.
- quotes.py: QuoteRequest model as in Module 5; extract() with one structured call; check() in code (fields, service area, not a quote request); prices looked up from price_list.csv in code; drafts for quotes and for clarifying replies.
- queue.py: an approval queue in SQLite with approve, edit and reject, recording the outcome and edit distance; GET /queue and POST /queue/{id} endpoints.
- runner.py: idempotent on message id, retries extraction three times with backoff, parks failures in needs_a_person with a reason, logs each step to runs.jsonl, and writes an alert line when a step fails or nothing has run for 24 hours.
- Tests with a stub model covering duplicates, parking, the service-area check and that no draft contains a price not in the price list.

## Out of scope
Sending email; any UI beyond the JSON endpoints.

## Success criteria
- [ ] Running the 20 emails produces drafts for the valid ones and clarifying drafts or parked items for the rest
- [ ] The duplicate produces one queue item
- [ ] Every price in every draft exists in price_list.csv
- [ ] A forced extraction failure parks the email and writes an alert
- [ ] `make check` passes
--- diagram
node prices 2,0 | Price list, area | client-owned CSVs
node em 0,1 new | Quote emails | 20 invented
node run 1,1 new | runner.py | dedupe, retry, log
node q 2,1 new | quotes.py | extract, check, draft
node queue 3,1 new | Approval queue | SQLite, /queue
node park 1,2 new | needs_a_person | parked, plus an alert
node model 2,2 | Model API | extraction only
node om 3,2 | Office manager | approve, edit, reject
group 2,0 2,0 | clients/alder-creek/data
edge em -> run | message id
edge run -> q | new emails
edge q -> queue | drafts
edge prices -> q | looked up in code
edge q -> model | email text
edge model -> q dashed | QuoteRequest
edge run -> park | on failure
edge queue -> om | reviews
caption | After Module 5: the model only extracts; prices come from the client's own files, and nothing goes out without the office manager's approval.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m5.md and the code.
1. Run each success criterion and report pass or fail.
2. Check: can a model-produced number reach a draft as a price; can anything be sent without approval; is the message id checked before any work; do failures ever disappear silently; is the heartbeat alert real?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Approve, edit and reject one draft each and look at what's recorded
- Change a price in price_list.csv and confirm the next draft uses it
- Read the alert file after a forced failure

=== m6 | The knowledge pack, a grounded answer desk, and its test set
--- brief
# Brief: the answer desk

## Goal
An assistant that answers customer questions only from Alder Creek's knowledge pack, cites the section, and offers a callback otherwise, with a test set it must pass.

## Requirements
- clients/alder-creek/knowledge.md: sections for services and brands, service area, hours, fees, warranties, financing, maintenance plans and emergencies, with an owner and review date at the top.
- answer.py as in Module 6: the whole pack in the system prompt, an Answer model (answer, source_section, handoff), AI disclosure when asked, emergency instructions first.
- tests/questions.yaml: 40 questions, 30 the pack answers and 10 it doesn't (price-match, discounts, water heaters, hiring...), each with the expected section or "decline".
- evaluate.py: runs the set with the real model when RUN_LIVE=1, scores right, rightly declined and wrong, and writes deliverables/answer-desk-results.md. A stub-model unit test covers the scoring.
- declined.jsonl: every declined question, for the weekly review.

## Out of scope
Embedding or retrieval; a website widget.

## Success criteria
- [ ] With RUN_LIVE=1, zero wrong answers on the 40 questions
- [ ] Every right answer names a section that exists in the pack
- [ ] Every uncovered question is declined with a callback offer
- [ ] `make check` passes without calling a real model
--- diagram
node cust 0,0 | Customer | asks a question
node ans 1,0 new | answer.py | cites a section
node model 2,0 | Model API | whole pack in prompt
node pack 1,1 new | knowledge.md | client-owned, dated
node dec 2,1 new | declined.jsonl | questions it couldn't
node om 3,1 | Office manager | updates the pack weekly
node qs 1,2 new | 40 test questions | 30 answerable, 10 not
node ev 2,2 new | evaluate.py | right, declined, wrong
node res 3,2 new | Results | answer-desk-results.md
group 1,2 3,2 | Test set, run before launch
edge cust -> ans | asks
edge ans -> model | prompt
edge ans -> cust dashed | cited answer
edge pack -> ans | system prompt
edge ans -> dec | declines
edge dec -> om | weekly
edge qs -> ev | runs
edge ev -> res | writes
caption | After Module 6: answers come only from the client's knowledge pack, each names its section, and anything else becomes a callback offer and a gap to fill.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m6.md, the code and the results.
1. Run each success criterion and report pass or fail.
2. Check: can the assistant state a price, discount or policy not in the pack; does a gas-smell question get emergency instructions first; does it say it's an AI when asked; is the pack the stable start of the prompt so it can be cached?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Ask five questions in your own words that the pack doesn't cover, and read the answers
- Change the service-call fee in the pack and confirm the answer changes
- Read declined.jsonl and decide what belongs in the pack

=== m7 | Receipt extraction with checks, and staged collection reminders
--- brief
# Brief: back office

## Goal
Extract receipts with checks that decide what flows straight through, and draft collection reminders from approved templates.

## Requirements
- clients/alder-creek/data/receipts/: at least 20 invented receipts as text or images, including two with arithmetic errors, one duplicate and one from a new vendor.
- receipts.py: the Receipt model from Module 7 and extract() with a vision-capable model (text receipts may use a text model).
- checks.py: lines sum to subtotal, subtotal plus tax equals total, date within 120 days, known vendor, duplicate (vendor, date, total); a review threshold amount from config.
- export.py: passed receipts to an accounting-import CSV; flagged ones to review.csv with reasons; a summary of straight-through share.
- reminders.py: reads an invented AR aging CSV; drafts reminders from templates/ by stage (1-14, 15-45, over 45 days); skips disputed and payment-plan invoices; writes drafts for approval, never sends.
- Tests for every check and for the exclusions.

## Out of scope
Connecting to real accounting software; sending anything.

## Success criteria
- [ ] Both arithmetic errors and the duplicate are flagged
- [ ] Receipts above the threshold are always in review.csv
- [ ] Disputed and payment-plan invoices get no draft
- [ ] Reminder drafts contain only template wording plus names, amounts and dates
- [ ] `make check` passes
--- diagram
node rc 0,0 new | receipts/ | 20+ invented receipts
node ex 1,0 new | receipts.py | extract fields
node ck 2,0 new | checks.py | sums, dates, duplicates
node exp 3,0 new | export.py | import CSV or review
node model 1,1 | Model API | vision-capable
node bk 3,1 | Bookkeeper | reviews flagged ones
node ar 0,2 new | AR aging CSV | invented invoices
node rem 1,2 new | reminders.py | stage, skip disputes
node dr 2,2 new | Reminder drafts | for approval only
node dana 3,2 | Dana (owner) | approves; nothing sends
node tpl 1,3 new | templates/ | approved wording
group 0,2 3,3 | Collections
edge rc -> ex | image or text
edge ex -> ck | Receipt
edge ck -> exp | pass or flag
edge ex -> model | receipt
edge model -> ex dashed | fields
edge exp -> bk | review.csv
edge ar -> rem | overdue
edge rem -> dr | drafts
edge dr -> dana | to approve
edge tpl -> rem | wording
caption | After Module 7: checks in code, not the model's confidence, decide what flows straight through, and reminders use only approved wording.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m7.md and the code.
1. Run each success criterion and report pass or fail.
2. Check: does any decision rely on the model's own confidence; can a duplicate reach the export; can a reminder include words not in the approved template; is there any send path?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Hand-check five receipts that passed straight through
- Read every reminder stage aloud as if you were the customer
- The threshold is a setting Dana can change, not code

=== m8 | Review requests and reply drafts, and an AI visibility tracker
--- brief
# Brief: reviews and visibility

## Goal
Review requests that go to every completed job, reply drafts for the owner, and a tracker that measures how often AI assistants mention Alder Creek.

## Requirements
- reviews.py: from an invented completed-jobs CSV, create one review request per completed job via the fake SMS/email adapters, with no filtering by satisfaction and no incentive wording; a direct Google review link from config.
- replies.py: drafts a reply for each review in an invented reviews.json, never mentioning the customer's job details, address or anything private; drafts go to the approval queue from Module 5.
- visibility.py: 20 prompts in prompts.yaml; an Engine protocol with a FakeEngine for tests and optional real adapters enabled by env vars; N runs per prompt per engine; mentioned() by business name; results to CSV and a monthly report of mention rate per engine and prompt, with run-to-run variation.
- Tests: every completed job gets a request; no request text contains incentive words; replies contain no fields from the private job data; mention-rate arithmetic.

## Out of scope
Posting reviews or replies anywhere; scraping.

## Success criteria
- [ ] Every completed job gets exactly one request, regardless of any satisfaction field
- [ ] No reply draft contains the customer's address or job details
- [ ] The visibility report shows rates over N runs, not single answers
- [ ] `make check` passes without real API calls
--- diagram
node jobs 0,0 new | Completed jobs | invented CSV
node rv 1,0 new | reviews.py | every job, no filter
node ad 2,0 | Fake SMS and email | adapters, outbox
node cust 3,0 | Customer | Google review link
node rj 0,1 new | New reviews | reviews.json
node rp 1,1 new | replies.py | drafts, nothing private
node queue 2,1 | Approval queue | from Module 5
node dana 3,1 | Dana (owner) | posts replies herself
node pr 0,2 new | 20 prompts | prompts.yaml
node vis 1,2 new | visibility.py | N runs per engine
node eng 2,2 | AI engines | fake by default
node rpt 1,3 new | Monthly report | mention rate, spread
edge jobs -> rv | each job
edge rv -> ad | request
edge ad -> cust | text or email
edge rj -> rp | reviews
edge rp -> queue | drafts
edge queue -> dana | approves
edge pr -> vis | prompts
edge vis -> eng | asks N times
edge eng -> vis dashed | answers
edge vis -> rpt | rates
caption | After Module 8: every job gets a review request, replies wait for Dana, and visibility is a rate over many runs rather than one answer.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m8.md and the code.
1. Run each success criterion and report pass or fail.
2. Check: is there any path that gates requests by satisfaction or offers something for a review; can the system post a review or reply itself; does the visibility tool claim a ranking from a single run?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Read three reply drafts to bad reviews and decide whether Dana could post them as written
- Confirm the review link goes to Google, not Yelp
- Run the tracker twice with the fake engine and compare the reports

=== m9 | The risk register, the AI policy, and a payment-verification rule
--- brief
# Brief: risk and policy

## Goal
A risk register for each solution and for Riverbend Dental's receptionist, a one-page AI policy, and a fraud-verification procedure.

## Requirements
- risk.py: a RiskItem model (solution, data_touched, channel, capabilities, rule, level red | amber | green, control, question_for_lawyer) and rules that raise items from a solution description in solutions.yaml: outbound AI voice → TCPA consent; automated texts → 10DLC and consent; recording in Washington → all-party consent; health data at a provider → BAA; health data elsewhere in Washington → My Health My Data; customer-facing → AI disclosure and grounding; reviews → FTC rule; unapproved promises → approval required.
- solutions.yaml describing every Alder Creek solution so far, and Riverbend's receptionist.
- deliverables/risk-register.md grouped by solution, reds first, with the questions for the lawyer.
- deliverables/ai-policy.md: the one-page policy from Module 9.
- deliverables/payment-verification.md: the call-back-on-a-known-number procedure and a five-minute staff briefing.
- Tests for each rule.

## Out of scope
Legal conclusions: the register asks questions, it doesn't answer them.

## Success criteria
- [ ] Riverbend's receptionist raises the BAA item as red
- [ ] The text-back raises 10DLC and consent
- [ ] Every red item has a question for the lawyer
- [ ] The policy fits on one page
- [ ] `make check` passes
--- diagram
node sol 0,0 new | solutions.yaml | Alder Creek, Riverbend
node risk 1,0 new | risk.py | rules raise items
node reg 2,0 new | Risk register | reds first
node law 3,0 | Client's lawyer | answers the questions
node you 1,1 | You | from Module 9
node pol 2,1 new | AI policy | one page
node staff 3,1 | Staff | follow both
node pay 2,2 new | Payment check | call back, known number
edge sol -> risk | describes
edge risk -> reg | writes
edge reg -> law | questions
edge you -> pol | drafts
edge you -> pay | drafts
edge pol -> staff | rules
edge pay -> staff | 5-minute briefing
caption | After Module 9: each solution's risks come from rules and end as questions for a lawyer, plus a policy and a fraud check staff can follow.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m9.md and the outputs.
1. Run each success criterion and report pass or fail.
2. Check: does anything in the outputs read as legal advice rather than a question; are any rules from Module 9 missing; is the payment procedure specific about using numbers already on file?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Read the register as Dana's lawyer would and mark anything unclear
- The policy says what never gets pasted, in plain words
- Rehearse the payment procedure once with someone playing Dana's cloned voice

=== m10 | The rollout plan, a five-number dashboard, and the upkeep checklist
--- brief
# Brief: adoption and measurement

## Goal
A staggered rollout and training plan, a weekly dashboard of five numbers against baseline, and the monthly upkeep checklist.

## Requirements
- deliverables/rollout.md: launch weeks per solution, the champion, two training sessions built from real (invented) tasks, office hours.
- dashboard.py: reads the logs the earlier modules write (outbox.jsonl, runs.jsonl, the queue, receipts summary, a weekly tally CSV) and baseline.yaml; prints and writes deliverables/dashboard.md with each number beside its baseline and a trend over weeks.
- upkeep.py: runs the receptionist cases and the 40-question set (stub mode by default), checks each workflow's last successful run, totals usage cost against a budget, and writes a monthly upkeep report with failures first.
- Tests for each metric calculation and for the stale-workflow check.

## Out of scope
Charts beyond simple text tables.

## Success criteria
- [ ] The dashboard shows all five numbers beside their baselines
- [ ] A workflow with no run in 24 hours appears at the top of the upkeep report
- [ ] A budget overrun is flagged
- [ ] `make check` passes
--- diagram
node logs 0,0 | Workflow logs | outbox, runs, queue
node dash 1,0 new | dashboard.py | 5 numbers vs baseline
node dmd 2,0 new | Weekly dashboard | dashboard.md
node dana 3,0 | Dana (owner) | reads it weekly
node base 0,1 new | baseline.yaml | from Module 1 data
node tests 0,2 | Test sets | calls and 40 questions
node up 1,2 new | upkeep.py | tests, staleness, cost
node urep 2,2 new | Upkeep report | failures first
node mnt 3,2 | Maintainer | fixes it monthly
node roll 1,3 new | rollout.md | launch weeks, training
node staff 2,3 | Champion and staff | two sessions
edge logs -> dash | reads
edge base -> dash | compares
edge dash -> dmd | writes
edge dmd -> dana | weekly
edge tests -> up | runs
edge up -> urep | writes
edge urep -> mnt | monthly
edge roll -> staff | trains
caption | After Module 10: five numbers sit beside their baselines every week, and a monthly upkeep run fails loudly when anything regresses or goes stale.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m10.md and the outputs.
1. Run each success criterion and report pass or fail.
2. Check: does the dashboard show any vanity number; is usage shown before outcomes; does the upkeep report fail loudly when a test set regresses?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Read the training plan and confirm it uses real tasks, not demos
- Break one workflow's log and see the upkeep report catch it
- The dashboard would make sense to Dana without you in the room

=== m11 | Offers, a proposal generator, and a pipeline list
--- brief
# Brief: the practice

## Goal
Your offer page, a proposal generated from the engagement's own artifacts, and a simple pipeline tracker.

## Requirements
- practice/offers.yaml: assessment, implementation sprint, care plan and training, each with included, excluded, price, duration.
- proposal.py: renders deliverables/proposal.md for Alder Creek from business-case.md, risk-register.md and offers.yaml: problem and baseline, deliverables, out of scope, client responsibilities, timeline with training and the 30-day review, price and payment terms, change-order process, success measures, assumptions and referred risks. Pass-through costs listed separately as billed to the client's own accounts.
- practice/pipeline.csv and pipeline.py: prospects and referral partners with stage, next step and date; a weekly list of next actions.
- Tests: proposal includes every required section; pass-through costs never appear inside your fee.

## Out of scope
Contract text: that's the lawyer's template.

## Success criteria
- [ ] The proposal contains every section from Module 11 and an explicit out-of-scope list
- [ ] Changing a price in offers.yaml changes the proposal
- [ ] The pipeline prints next actions sorted by date
- [ ] `make check` passes
--- diagram
node case 0,0 | Business case | from Module 2
node off 0,1 new | offers.yaml | scope and prices
node reg 0,2 | Risk register | from Module 9
node prop 1,1 new | proposal.py | every section
node pmd 2,1 new | Proposal | proposal.md
node dana 3,1 | Dana (owner) | decides
node pcsv 0,3 new | pipeline.csv | prospects, partners
node pipe 1,3 new | pipeline.py | next actions by date
node you 2,3 | You | weekly list
edge case -> prop | problem, value
edge off -> prop
edge reg -> prop | referred risks
edge prop -> pmd | writes
edge pmd -> dana | to sign
edge pcsv -> pipe | reads
edge pipe -> you | next steps
caption | After Module 11: the proposal is built from the engagement's own artifacts, and pass-through costs stay outside your fee.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m11.md and the proposal.
1. Run each success criterion and report pass or fail.
2. Check: does the proposal promise any revenue or result rather than a measurement; is the change-order process explicit; are client responsibilities concrete?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Read the proposal as Dana and list what she'd ask
- Every price can be explained in one sentence against the low-case value
- Your pipeline has at least five referral partners, not just prospects

=== m12 | The results report and the handover pack
--- brief
# Brief: results and handover

## Goal
The 30-day results report and a handover pack that lets Alder Creek run, test, change and switch off everything without you.

## Requirements
- results.py: reads baseline.yaml, targets.yaml and the dashboard data; renders deliverables/results-30.md in the order from Module 12 (what we set out to change, what happened against baseline including misses first, what we learned, recommendations per solution: keep, change or switch off).
- handover.py: renders deliverables/handover/ with accounts.md (every tool, owner, access, cost, renewal), one page per system (trigger, steps, approver, logs, alerts, off switch and fallback), how to run the test sets, the upkeep checklist with owners, the policy and risk register with review dates, and the baseline and dashboard.
- A check that fails if any system lacks an off-switch section or any account owner isn't the client.

## Out of scope
New features.

## Success criteria
- [ ] The results report lists misses before wins
- [ ] Every system page has an off switch and a fallback process
- [ ] The account check fails when an account is in the consultant's name
- [ ] `make check` passes
--- diagram
node data 0,0 | Baseline, targets | and dashboard data
node res 1,0 new | results.py | misses first
node rmd 2,0 new | 30-day results | results-30.md
node dana 3,0 | Dana (owner) | keep, change, switch off
node sys 0,1 | Every system | Modules 0 to 10
node ho 1,1 new | handover.py | a page per system
node pack 2,1 new | Handover pack | accounts, off switches
node staff 3,1 | Alder Creek staff | run it without you
node ck 2,2 new | Handover check | off switch, owner
edge data -> res | reads
edge res -> rmd | writes
edge rmd -> dana | recommends
edge sys -> ho | described by
edge ho -> pack | renders
edge pack -> staff | hands over
edge ck -> pack | fails if missing
caption | After Module 12: the results report leads with misses, and the handover pack lets Alder Creek run, test, pause or switch off every system without you.
--- review
Review with a fresh context. Read AGENTS.md, docs/briefs/m12.md and the deliverables.
1. Run each success criterion and report pass or fail.
2. Check: could someone at Alder Creek pause every system using only the pack; are test sets runnable by a non-developer from the instructions; does the results report hide or soften any miss?
3. List up to five concrete problems, most serious first. Don't fix anything.
--- check
- Give the handover pack to someone who hasn't seen the project and ask them to pause the text-back
- Read the results report aloud as if Dana were in the room
- Tick the definition of done in Module 12
