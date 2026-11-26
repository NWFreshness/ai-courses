# Recall cards for the review deck. One "=== <module id>" per module, then Q:/A: pairs.
# Backticks become code. Editing a question resets that card's schedule.

=== m0
Q: Why do published small-business AI adoption figures range from about 18% to 87%?
A: They ask different questions of different people. The Census asks a representative sample of employer firms about AI in a business function in the last two weeks; industry surveys count any AI tool use among more engaged owners.

Q: What did Goldman Sachs's 2026 survey find about use versus integration?
A: 76% were using AI and 93% reported a positive impact, but only 14% had fully integrated it into core operations, and 73% wanted more training.

Q: Name the three kinds of value AI can create for a small business.
A: Time back, revenue recovered, and risk reduced.

Q: Which kind of value usually sells first, and why?
A: Revenue recovered, such as booked jobs from missed calls: it shows up in the client's own numbers within weeks.

Q: What's the principle for how much AI to use?
A: The least AI that solves the problem: plain automation for rules, a model only where language or judgment is involved.

Q: What should a proposal promise, given the FTC's Operation AI Comply?
A: A process and a measurement against a baseline, never an earnings or growth figure you can't substantiate.

=== m1
Q: Name the three passes of discovery.
A: Talk to the owner, watch the work, and pull the data.

Q: Why ask for the phone system's call report instead of trusting the owner's estimate?
A: Owners remember the calls they returned, not the ones that never left a message, so they underestimate missed calls.

Q: What columns does a task inventory need?
A: Task, owner and systems; times per week and minutes; rules or judgment; risk (money, promises, safety, legal, reversibility); data location and sensitivity; and what goes wrong.

Q: When is a task "assist" rather than "automate"?
A: When it involves language or judgment, or touches money, promises or safety: the system drafts and a person decides.

Q: What does a two-week baseline for Alder Creek include?
A: Calls answered and missed by hour, quote request and send times, the AR aging report, and hours on the tasks you'll change.

Q: Why fix a process before automating it?
A: Automating a broken process (no price list, no inbox owner) just produces fast, inconsistent results.

=== m2
Q: What's the chain for revenue recovered from missed calls?
A: Missed calls × share that are new work × share now reached × (1 − would have called back) × booking rate × average ticket × gross margin.

Q: Why use gross margin rather than revenue in the ROI case?
A: The business keeps the margin, not the sale price; an $11,000 job isn't worth $11,000 to it.

Q: What's the most common way an ROI case overstates itself?
A: Counting callers who'd have called back anyway as recovered.

Q: Name four costs people forget in an AI business case.
A: Usage charges, setup (including registration and porting), staff time reviewing and learning, and upkeep.

Q: How should you use a vendor's statistic like "62% of calls go unanswered"?
A: As a reason to look at the client's own data, never as the forecast. Another vendor reports 28%.

Q: What did the 2011 HBR lead-response study find?
A: Firms that tried to contact a lead within an hour were nearly 7 times as likely to qualify it as those that waited an hour longer, and over 60 times as likely as those that waited a day.

Q: Which case goes in the headline?
A: The low case. If it pays back even then, the decision is easy and your credibility survives a bad month.

=== m3
Q: Name the four rungs of the ladder, in order.
A: Configure what they pay for, buy a proven tool, connect with an automation platform, and build only the glue.

Q: What did Microsoft 365 Copilot Business cost at launch?
A: $21 per user per month on top of a Microsoft 365 Business plan, for organizations under 300 users (December 2025).

Q: How is Gemini priced in Google Workspace Business plans?
A: Included rather than an add-on; Business Standard was $14 per user per month on an annual plan.

Q: Why give staff a business-plan AI assistant?
A: Business plans exclude business data from training by default and give the owner control; many employees otherwise use personal accounts.

Q: How do you choose between Zapier, Make and n8n?
A: By who will maintain it after you leave: readable hosted tools for staff, self-hosted n8n only if someone will run it.

Q: Whose name should every account, number and API key be in?
A: The client's, billed to the client, with you given access.

=== m4
Q: What should you set up before an AI receptionist, and why?
A: A missed-call text-back: it's a rule, not an agent, nearly free and usually worth it.

Q: Name the three columns of a receptionist's scope.
A: What it may do, what it must hand to a person, and what it must never do or say.

Q: What must a receptionist do first when a caller smells gas?
A: Give the client's approved safety instructions (leave, call from outside), then transfer to the on-call technician, before any booking.

Q: What did the FCC rule in February 2024 about AI voices?
A: Calls using AI-generated voices are "artificial" voice calls under the TCPA, so outbound calls to consumers need prior express consent, written for telemarketing.

Q: What registration do automated business texts from a 10-digit number need?
A: A2P 10DLC registration through the texting provider, with a consent basis; unregistered traffic gets blocked.

Q: What does Washington require before recording or transcribing a call?
A: The consent of all parties, which an announcement at the start of the call can provide.

Q: Why does the text-back webhook check the call id?
A: Webhooks can repeat; treating the call id as an idempotency key means one text per missed call.

=== m5
Q: Name the seven steps of a small-business workflow.
A: Trigger, extract, check, decide, approve, act and log.

Q: Which step usually needs a model?
A: Extract: turning a messy email into fields in a fixed schema.

Q: Where should a quote's price come from?
A: A price list the owner maintains, looked up by code, never the model.

Q: What is earned autonomy?
A: Letting one category send without approval only after the approval log shows it rarely needs edits, with the owner's agreement.

Q: Name four properties that make a workflow safe to leave running.
A: Idempotent on message id, retried then parked for a person, alerting on failure and on silence, and logged.

Q: What's the worst kind of automation failure?
A: The one that stopped weeks ago and nobody noticed. A daily heartbeat alert catches it.

=== m6
Q: What did the tribunal decide in Moffatt v. Air Canada (2024)?
A: The airline was liable for negligent misrepresentation by its website chatbot; its argument that the chatbot was a separate entity failed.

Q: What is a knowledge pack?
A: The business's own answers in one document, with an owner and a review date, used by every channel.

Q: When can you skip retrieval for a customer assistant?
A: When the knowledge pack fits in the prompt, as a few-page pack does; prompt caching keeps it cheap.

Q: How should a grounded assistant handle a question the pack doesn't cover?
A: Say it isn't sure and offer a callback, never invent a policy, price or discount.

Q: How do you test an answer desk before launch?
A: 30 real customer questions and 10 uncovered ones, scored right, rightly declined or wrong; the target is zero wrong.

Q: What's the declined-questions log for?
A: A weekly review that turns repeated questions into new sections of the pack.

=== m7
Q: Why check accounting software before building receipt extraction?
A: Tools like QuickBooks's AI agents already categorize, reconcile and chase invoices; configuring them adds nothing to maintain.

Q: What's the most reliable sign an extracted receipt is wrong?
A: The lines, subtotal, tax and total don't add up. A model's self-reported confidence is a weak signal.

Q: How should you set the review threshold for documents?
A: By the cost of an error, by amount and document type, and audit a sample of what passes.

Q: What did Intuit's 2026 late-payments report find?
A: 59% of small businesses had invoices overdue by at least 30 days, up from 47% a year earlier.

Q: How are collection reminders staged?
A: Friendly at 1–14 days, firmer at 15–45 with a person sending, a call from the owner after 45, and nothing automated for disputes or payment plans.

Q: Why must reminder wording come from approved templates?
A: A model can drift into threats the owner would never send; let it fill in names, amounts and dates only.

=== m8
Q: What does the FTC's 2024 rule on reviews ban?
A: Fake reviews (including AI-written ones attributed to people who didn't write them), buying reviews, undisclosed insider reviews, and suppressing honest negative reviews.

Q: What is review gating, and who prohibits it?
A: Asking only happy customers for public reviews; Google's review policy prohibits it.

Q: What's Yelp's position on businesses asking for reviews?
A: Yelp asks businesses not to solicit reviews at all, so send review requests to Google.

Q: What share of consumers used AI tools to find a local business in BrightLocal's 2026 survey?
A: 45%, up from 6% a year earlier, though most still cross-check before contacting the business.

Q: Why is one AI visibility check meaningless?
A: Repeated runs of the same prompt overlapped only 20–33% in BrightLocal's study; you need mention rates over many runs.

Q: Which listings feed which assistants, per 2026 research?
A: Google Business Profile feeds Google's AI Overviews and AI Mode; Yelp appeared as a source in about 80% of ChatGPT's local answers.

Q: What should you promise for AI visibility work?
A: The work and the measurement (listings, reviews, service pages, monthly mention rates), never a ranking.

=== m9
Q: What's your role on legal questions as a consultant?
A: Flag risks and write questions for the client's lawyer; say plainly that it isn't legal advice.

Q: When does a dental practice's AI vendor need a business associate agreement?
A: Before any protected health information reaches it; without one, the system can handle only front-desk work with no patient information.

Q: What does Washington's My Health My Data Act cover?
A: Consumer health data outside HIPAA, including at small businesses: consent to collect and share, a health data privacy policy, deletion rights, and a private right of action.

Q: Which states had chatbot disclosure laws in force as of October 2026, and which start in 2027?
A: In force: California, Utah, New York and Maine. Starting January 2027: Colorado, Connecticut, Oregon and Washington; Idaho and Georgia in July 2027.

Q: What does Washington's HB 2225 regulate?
A: AI companion chatbots that sustain human-like relationships, not customer-service bots in general; it starts January 1, 2027.

Q: What's the defense against cloned-voice payment fraud?
A: A procedure: confirm any payment change or urgent payment by calling back on a number already on file.

Q: Name four items in a one-page AI acceptable-use policy.
A: Any four of: use the approved tool; never paste card, bank, SSN, password or health data; check everything before it goes out; AI never makes unapproved promises; tell customers when it's AI; report mistakes without blame.

=== m10
Q: Why does adoption decide ROI?
A: A tool nobody uses has an ROI of zero; realized value tracks how many people use the new way.

Q: Name four parts of a good rollout.
A: One change at a time, a named champion, training on people's own tasks, and office hours for the first two weeks.

Q: Why show usage numbers before outcome numbers?
A: Outcomes can't move until people use the system; usage is the leading indicator.

Q: What are the 30-, 60- and 90-day review questions?
A: 30: are people using it and is it moving? 60: how much have outcomes moved? 90: is the value in the low, likely or high range, and do we keep, change or switch it off?

Q: Name four items on the monthly upkeep checklist.
A: Run the test sets, review declined questions and update the pack and price list, check costs against budget, and check each workflow's last successful run.

Q: What's a vanity number, and what replaces it?
A: A count like "412 conversations handled"; replace it with the outcome the business case promised, beside its baseline.

=== m11
Q: Name the four offers in a small-business AI practice.
A: A paid assessment, fixed-price implementation sprints, a monthly care plan, and training.

Q: Why price by the problem rather than the hour?
A: Owners buy outcomes, not time; hourly billing punishes you for getting faster and invites scope creep.

Q: What should you anchor a price on?
A: The low-case value from the business case, with the arithmetic shown.

Q: Why charge for the assessment?
A: It's real work that ends in a priced plan, and charging filters out people who only want free advice; you can credit it against implementation.

Q: Name five things the contract must settle.
A: Ownership, data handling, no guaranteed outcomes, liability, and termination with handover.

Q: Where do clients for a local practice usually come from?
A: Referral partners who already serve small businesses, teaching sessions, and documented case studies.

=== m12
Q: Name the phases of a small-business AI engagement.
A: Assessment, implementation sprints, risk review and training throughout, a 30-day results meeting, and handover.

Q: In what order do you present the 30-day results?
A: What we set out to change, what happened against the baseline (misses included), what we learned, and what we recommend.

Q: Why report the misses first?
A: An owner who sees you report a miss believes your wins.

Q: Name five things in the handover pack.
A: Any five of: accounts and owners, a page per system, test sets, the upkeep checklist, an off switch and fallback for every system, the policy and risk register, and the baseline and dashboard.

Q: What do you ask in return for discounting your first real engagement?
A: Permission to publish a case study with real numbers, and the time to do the work properly.
