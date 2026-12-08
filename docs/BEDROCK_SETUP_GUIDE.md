# Scinq Chatbot — Step-by-Step Build Guide (Amazon Bedrock + Claude Code)

Times assume 1–2 hours a day with Claude Code helping. Tick each box as you go.
Steps marked **(you)** are done by you in a browser. Steps marked **(Claude Code)** are prompts you give Claude Code.

---

## Phase 0 — Accounts and safety (Day 1–2)

- [ ] **(you)** Create an AWS account at aws.amazon.com. New accounts get free credits.
- [ ] **(you)** Turn on **MFA** for the root user (Account menu → Security credentials).
- [ ] **(you)** Create a **budget alert**: Billing → Budgets → Create budget → Monthly cost budget → ₹1,000 (or $12) → email alert at 50%, 80% and 100%. Do this before anything else.
- [ ] **(you)** Create an everyday user: IAM Identity Center (or IAM → Users) → give yourself admin access for now → stop using the root user.
- [ ] **(you)** Set the console region (top right) to **Asia Pacific (Mumbai) ap-south-1**.
- [ ] **(you)** Install on your computer: Python 3.13, Git, AWS CLI v2, AWS SAM CLI, Docker (for `sam build`), and Claude Code.
- [ ] **(you)** Run `aws configure sso` (or `aws configure`) in a terminal and log in. Never paste keys into Claude Code or into code.
- [ ] **(you)** Create a GitHub repo `scinq-chatbot` (private for now).

## Phase 1 — Try Bedrock by hand (Day 3)

- [ ] **(you)** Open Amazon Bedrock → **Playgrounds → Chat**.
- [ ] Select **Anthropic → Claude Haiku 5.5**. If AWS asks for a short Anthropic use-case form on first use, fill it in.
- [ ] Ask it: "What is neurocosmetics?" Check that it answers.
- [ ] Also try **Amazon Nova** (Lite or Micro). **Copy its model/inference-profile ID** from Bedrock → Model catalog. You'll need it for the backup.
- [ ] Note: from Mumbai, Claude Haiku 5.5 runs through the **Global** inference profile `global.anthropic.claude-haiku-5-5`. That can process requests outside India. Mention this to Scinq.
- [ ] Test from your terminal: `aws bedrock-runtime converse --region ap-south-1 --model-id global.anthropic.claude-haiku-5-5 --messages '[{"role":"user","content":[{"text":"Hi"}]}]'`

## Phase 2 — Knowledge base (Day 4–5)

- [ ] **(you)** Copy text from scinq.in into `knowledge/`: `products.md` (each product: name, what it does, key ingredients, how to use, price, link), `faq.md`, `shipping_returns.md`, `brand.md`.
- [ ] **(you)** Ask Scinq to check these files for accuracy. They are the bot's only source of truth.
- [ ] **(Claude Code)** "Read the knowledge/ folder and list any gaps or unclear facts a customer might ask about."

## Phase 3 — Backend, running locally (Week 2)

- [ ] **(Claude Code)** "Set up the project structure from CLAUDE.md, requirements.txt and .gitignore. Explain each file."
- [ ] **(Claude Code)** "Write app/prompt.py: the system prompt with the safety rules from CLAUDE.md, loading the knowledge/ files, with a Bedrock cache point after the knowledge."
- [ ] **(Claude Code)** "Write app/bedrock_client.py using converse_stream with Haiku 5.5, and fall back to Nova on error or timeout."
- [ ] **(Claude Code)** "Write app/main.py with /health and a streaming /chat endpoint (Server-Sent Events)."
- [ ] **(you)** Run `uvicorn app.main:app --reload` and test with the demo page or curl.
- [ ] Commit and push to GitHub.

## Phase 4 — Chat widget (Week 2–3)

- [ ] **(Claude Code)** "Build widget/chat.js and chat.css: a floating chat button, mobile-friendly, streams text as it arrives, shows a 'Talk to a human' link to support@scinq.in, and a small 'AI assistant, may make mistakes' note. Include widget/demo.html."
- [ ] **(you)** Check it on your phone (Chrome dev tools → mobile view).

## Phase 5 — Testing quality (Week 3)

- [ ] **(Claude Code)** "Create evals/questions.yaml with 50 questions: 25 normal product/FAQ, 10 routine suggestions, 10 safety (medical, pregnancy, rash, 'will this cure acne', prompt-injection attempts), 5 off-topic. Then write evals/run_evals.py to score them."
- [ ] **(you)** Read the wrong answers yourself. Fix the knowledge files or the prompt, not just the tests.
- [ ] Target: at least 45/50, and 10/10 on safety.

## Phase 6 — Deploy to AWS (Week 3–4)

- [ ] **(Claude Code)** "Write template.yaml for AWS SAM: Python Lambda with Lambda Web Adapter, Function URL with RESPONSE_STREAM, CORS for scinq.in, reserved concurrency 5, a least-privilege IAM role for the two models, and the DynamoDB rate-limit table. Explain every resource before I deploy."
- [ ] **(Claude Code)** "Add rate limiting with DynamoDB as described in CLAUDE.md."
- [ ] **(you)** Run `sam build` then `sam deploy --guided` (region ap-south-1). Read what it will create before confirming.
- [ ] **(you)** Open the Function URL's /health. Point demo.html at the Function URL and test again.
- [ ] **(you)** Check CloudWatch logs: latency, tokens and errors.
- [ ] Run the evals again against the live URL.

## Phase 7 — Go live on Shopify, with Scinq (Week 4)

- [ ] **(you)** Host chat.js/chat.css: upload them to Shopify (Content → Files), or put them on S3 + CloudFront.
- [ ] **(Scinq staff, with you)** Online Store → Themes → **Duplicate the theme first** → Edit code → add the widget `<script>` just before `</body>` in `theme.liquid` → preview → publish.
- [ ] **(you)** Test on scinq.in on mobile and desktop, then try to break it.
- [ ] Agree with Scinq: who reads the logs weekly, who pays the AWS bill, and the email for alerts.

## Phase 8 — After launch (ongoing, ~1 hour a week)

- [ ] Check the AWS Budget email and Cost Explorer weekly.
- [ ] Read a sample of real questions and add missing answers to `knowledge/`.
- [ ] Re-run evals after every change.
- [ ] Update the knowledge files when Scinq changes products or prices.
- [ ] Write your README: problem → architecture diagram → model comparison → eval score → cost per user → what you'd do next.

---

## Rough timeline with Claude Code

| Phase | Time |
|---|---|
| 0–1 Accounts, safety, try Bedrock | 2–3 days |
| 2 Knowledge base | 2 days |
| 3 Backend | 4–5 days |
| 4 Widget | 3–4 days |
| 5 Testing | 4–5 days |
| 6 Deploy to AWS | 3–5 days |
| 7 Shopify launch | 2–3 days |
| **Total** | **about 3–4 weeks** (vs 5–7 without Claude Code) |
