# Technical Copywriting & Anti-Slop Editorial Rule

> **Authority:** Grounded in [Wikipedia's *Signs of AI writing* (*WikiProject AI Cleanup*)](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), plain-language writing guidelines (Strunk & White, GOV.UK), and the Google Developer Documentation Style Guide.

Agents drafting or editing public documentation, landing pages, READMEs, or UI microcopy must follow these concrete rules. Do not write promotional filler.

## 1. Banned Vocabulary & Patterns

Avoid words and formulas statistically tied to generic LLM prose:

- **Banned buzzwords:** `delve`, `leverage`, `seamless`, `robust`, `unlock`, `tapestry`, `beacon`, `game-changer`, `supercharge`, `cutting-edge`, `revolutionize`.
- **Banned transitions & openers:** `in today's fast-paced`, `let's dive in`, `navigating the landscape`, `looking ahead`.
- **Banned rhetorical formulas:** `"it's not just X, it's Y"`, `"stands as a testament"`, `"serves as a catalyst for"`, `"plays a crucial role in"`.
- **Banned phantom consensus:** `"industry experts argue"`, `"studies show"`, `"many experts believe"` without naming a verifiable source.

## 2. Plain-Language Structure

1. **Explain the mechanism before naming the taxonomy.** Tell the reader what the tool reads, checks, and outputs in plain English before introducing internal terms like tiers, domains, or lockfiles.
2. **Use direct active verbs.** Write `"The scanner reads each file"` instead of `"Files are ingested by the scanning pipeline"`.
3. **Cut dangling `-ing` summary clauses.** Remove trailing phrases like `"...highlighting the importance of scalable governance."` State a concrete fact or end the sentence.
4. **Keep hero taglines concise.** State one clear thesis in under 38 words. Never stack four comma-separated feature nouns into a single sentence.
5. **Vary sentence length.** Mix short, direct sentences (5–10 words) with fuller technical explanations. Avoid identical paragraph rhythm.

## 3. Incident Log & Automated Validation

Treat robotic copy as a defect, not a taste issue:

1. **Catch and record:** When a human flags awkward prose or fluff, name the structural habit that caused it and add it to this rule.
2. **Run two-layer verification:** Check public HTML and docs with `audit_copywriting_clarity()` (wired into rubric criterion `cs.docs.copywriting-and-anti-slop-clarity`). Fix flagged lines using real facts from the repository, never new adjectives.
