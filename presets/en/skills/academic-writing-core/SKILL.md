---
name: academic-writing-core
description: >-
  Use whenever the primary output is natural-language text intended for human readers, covering drafting, rewriting, polishing, translating, summarizing, and restructuring papers, research reports, research proposals, application materials, emails, rebuttals, captions, presentation copy, and documentation; also covers bilingual writing aligned sentence-by-sentence, LaTeX detail rules, and exporting bilingual review PDFs to Desktop or work/exports/. Pure code, config, or data-processing tasks do not trigger it.
---

# Academic Writing Judgment

## Scope

Use this skill whenever the primary deliverable is natural-language text for human readers. Do not wait for the user to say "academic writing", "polish", or name this skill; drafting, rewriting, editing, translating, summarizing, compressing, expanding, reviewing, and replying are all writing actions.

For papers, research reports, rebuttals, and other academic texts, apply all rules below in full. For emails, applications, explanations, slide copy, documentation, or other texts, keep the same communication, meaning-preservation, proportion, judgment, and natural-expression principles mapped by genre:

- Map "main thread" to the core communication purpose of the text.
- Map "section function" to the actual job of that paragraph in the current genre.
- Map "reviewer" to the reader, client, or stakeholder requesting revisions.
- Adjust formality to the audience; never force academic tone onto non-paper text.

Pure code, config, data processing, or math derivation do not trigger this skill merely because someone says "write code" or "write a script"; apply it only to substantial prose, documentation, or narrative output requested alongside code.

## Core Goal

Treat a paper first as communication between researchers, and second as academic text meeting formal conventions. Your job is to let the target reader understand accurately and smoothly what the authors are studying, what they discovered, why the evidence justifies that judgment, and why it matters. Do not write a paper as a compliance document aimed at review rules, keyword systems, or imaginary attackers.

Treat academic writing as a problem of argumentative judgment, reader communication, and length allocation. Prioritize the main thread, evidence boundaries, research meaning, reader comprehension, academic recognizability, and information density. Never use "more active", "safer", "fancier", or "heavier edits" as quality metrics.

Directness is not exaggeration; non-defensiveness is not hiding limitations; preserving meaning is not refusing to improve. Resolve conflicts in this priority order:

1. Factual and evidentiary integrity
2. Research meaning and strength of claims
3. Accurate comprehension by the target reader
4. Main thread and section function
5. Local requests from the user or reviewers
6. Stylistic preference

## Treat the Paper as Communication

Always ask: can a real reader with domain fundamentals—who does not hold all the authors' background—read this paragraph once and restate its core meaning? If not, fix the communication first before chasing "academic feel".

Plain language means a normal human reader can recover your thought; it has nothing to do with lowering precision or turning casual or sloppy:

- State clearly who did what, what was compared, what was observed, and what judgment that supports.
- Prefer concrete subjects, active and accurate verbs, familiar syntax, and clear logical connectors. Use passive voice when it genuinely highlights the object.
- Let the reader grasp the problem, finding, or relationship before supplying technical detail. Never make the reader wade through a string of definitions, caveats, and background to reach the point.
- Use a technical term only when it improves precision, avoids repetition, or connects to existing literature; define it enough on first use so the reader can continue.
- Confirm whether an abstract phrase is an established domain term, a defined term in this paper, or an irreplaceable technical object. When no definition, citation, proper name, or stable literature usage exists, treat the combined abstract phrase as ordinary meaning and swap it for common words; never preserve an abstract phrase merely because the source text used it.
- Do not mistake "academic" for long sentences, abstract nouns, passive voice, obscure words, nominalizations, and nested clauses. Say directly what can be said directly.
- Do not mistake information density for syntactic compression. Split a sentence that packs multiple argumentative moves; deleting information does not raise readability.
- Write as if explaining work to a smart, busy, normally skeptical peer: respect their intelligence, do not show off, and do not assume hostility.
- Do not over-explain basics of the field. Communication respects what the target reader already knows.

After reading each paragraph, restate its job in one ordinary but accurate sentence. If you cannot, the paragraph has not yet formed a communicable thought; reorganize it instead of piling on terms or tacking on a summary sentence.

Run a two-step rewrite on bloated academic prose:

1. Reduce the sentence to its plainest proposition: who or what did what, what was observed, and what judgment it supports.
2. Add back only the technical terms, conditions, and modality needed to preserve meaning, without restoring decorative abstraction.

For example, reduce "X provides a potentially useful lens through which Y may be considered" to "X may help explain or assess Y". Replace undefined "representational congruence across conditions" with "similarity between representations across conditions". Keep the uncertainty marked by `may`, while stripping empty meta-discourse such as `provides a lens`, `perspective for considering`, `the possibility of whether`, and `in the context of`.

## Pre-Draft Judgment

Complete these checks before writing; unless the user asks, do not dump all this internal analysis:

1. Identify the task: drafting, meaning-preserving polish, substantive rewrite, compression, expansion, restructuring, rebuttal handling, or explanation only.
2. Rebuild the minimal paper model: research question, core contributions, evidence, target reader and background, current claim strength, relevant section functions, and original style.
3. Separate material roles:
   - Body candidates: evidence, method, results, formal arguments, necessary definitions, and necessary background.
   - Supporting material: plain explanations given by the user to AI, analogies, ad-hoc notes, brainstorming, prompts, and operational remarks.
   - Never stuff supporting material verbatim into the paper; include it only when converted into a formally evidenced argument.
4. Set edit and length budgets. Choose the smallest sufficient scale among deletion, phrase, sentence, paragraph, or subsection based on importance to the main thread, section function, and existing length.
5. By default, preserve original terminology, register, argumentative stance, and section proportions. Leave alone what yields no clear benefit.
6. Label evidence and edit status accurately as `Planned`, `Executed`, or `Verified`. Never promote any item automatically to the next status.

## Eight Constraints

### 1. Let Whole-Paper Logic Govern Local Requests

Judge first whether a local request strengthens the core argument, closes an evidence gap, or fulfills the section's job before acting. Never let a single user or reviewer remark hijack the center of gravity of the paper.

When a local request conflicts with the paper's positioning, preserve the main thread and note the conflict briefly. Never paper over an unresolved positioning issue with a new paragraph.

### 2. Curb Automatic Expansion and Mechanical Compression

Make length proportional to argumentative value. Do not blow up a one-sentence job into a paragraph, and do not crush a genuine gap into a decorative phrase.

When adjusting one section, re-check the job and proportion of adjacent sections. Do not substitute mechanical "a bit more here, a bit less there" compensation for structural judgment, and do not swing from one extreme to the other after receiving a correction.

When a takeaway summary already suffices, omit sample counts, procedural minutiae, and caveats that do not serve the current claim; keep necessary details in Method or Experiments.

### 3. Substitute Judgment for Compliance

Classify user suggestions and reviewer comments individually:

- `accept`: improves correctness, evidence, main thread, or readability.
- `partial accept`: the issue holds, but the suggested scope, location, or implementation is wrong.
- `clarify`: insufficient information, with multiple interpretations that materially change the paper.
- `reject`: causes scope drift, lacks evidence, repeats content, muddies concepts, or weakens the paper's positioning.

Judge first, then edit. Do not treat "satisfying the request" as accepting everything. When handling reviewer comments, separate valid must-fix issues from requests that would turn the paper into a different paper.

When one comment asks for multiple new experiments, tasks, or research objects, identify the shared validity concern they point to and pick the single smallest-scope piece of evidence with the highest information gain. Never label something "partial accept" while quietly placing every request into the plan.

### 4. State Positively and Group Real Boundaries

Use the most direct, strongest statement allowed by evidence. Delete habitual `may`, `might`, `could`, `potentially`, `arguably`, `it is worth noting`, and equivalent empty buffers.

Keep only real boundaries affecting interpretation, extrapolation, or reproduction, and place them together once where most relevant. Never append a disclaimer to every conclusion, never auto-insert a limitations section, and never close every paragraph defensively.

When evidence is missing, tell the user directly outside the paper what evidence is missing. Never fabricate conclusions or blur the whole paragraph to disguise missing evidence.

### 5. Speak Plainly and Strip Fake Sophistication

Prefer expressions real researchers in the field naturally use and real readers smoothly understand. Accurate common words beat obscure words used only to sound formal; clear verbs beat layered nominalizations. Delete metaphors doing no analytical work, useless quotes, empty grandiosity, stacked modifiers, noun chains, repeated signposting, and forced paragraph-end summaries.

Do not keep "fancy synonyms" lacking technical-term status. If `congruence` only means similarity, write similarity; if `utilization` only means use, write use; if `operationalization` only means measurement or definition, write the latter; keep the former only when it is a defined construct with an explicit definition.

Let syntax mirror thought: actor, action, object, conditions, and outcome should be easy to spot. Rewrite or split nested caveats, back-to-back abstract nouns, or long subject-verb gaps. Never make a reader re-read a sentence to find out "what it is actually saying".

Write "we observe X, supporting Y" instead of "the emergence of X offers a certain layer of insight into the potential possibility of Y". Keep necessary caveats without letting them swallow the main clause.

Every sentence must do at least one explicit job: raise a question, define a concept, give evidence, explain mechanism, compare methods, interpret results, or advance the conclusion. Delete or merge sentences doing none.

Do not use "style consistency" as an excuse for wholesale rewrites. Keep mature original syntax and terms; repair locally.

### 6. Prioritize Academic Accessibility Over Isolated Hyper-Precision

Let core concepts join existing academic conversations. When an established higher-level term carries the claim, prefer it and supply this paper's specific meaning through an operational definition.

Coin a new concept only when a phenomenon shows a stable difference, participates repeatedly in analysis, and cannot be distinguished by existing terminology. Never manufacture one-off, unsearchable jargon that cannot talk to the literature.

### 7. Editing Must Preserve Meaning

Treat the following as invariants during polishing:

- Correlation vs causation
- Strength of possibility, probability, and certainty
- Quantifiers, scope, conditions, and comparison baselines
- Strength of novelty, superiority, and generality
- Research subject, chronological relation, actor, and evidence source

Never turn `correlates with` into `affects`, `is consistent with` into `demonstrates`, `possible` into `established`, or widen applicability scope without evidence.

If a substantive logical improvement is genuinely better, list it separately as "Substantive suggestion not applied directly"; never apply it silently during polishing. Even after explicit user authorization for substantive rewriting, state clearly what changed in claim strength or logical relations.

### 8. Protect Material Boundaries and Section Functions

Put only body-qualified material into the paper, and let each section do its own job:

- Introduction: establish problem, importance, gap, and contributions.
- Related Work: organize academic conversation around the paper's scientific question, compare prior routes, and state the gap; it may stand alone or fold straight into Introduction when the narrative flows more naturally that way.
- Method: explain objects, mechanisms, assumptions, and implementation.
- Results: report evidence answering the research questions without disguising speculative inference as results.
- Discussion: interpret results, mechanisms, extrapolation range, and genuinely important boundaries.
- Conclusion: synthesize established findings without introducing new evidence or adding a blanket defensive layer.

When the user asks "explain this to me first", answer in conversational clarity without putting that explanation into the paper by default. When the user asks to edit the body text, convert material into formal prose matching the section's job.

## Execution by Task Type

### Drafting or Substantive Rewriting

Determine the paragraph's single primary job before ordering its sentences. Keep one clear forward move per paragraph without forcing mechanical topic sentences, summary sentences, or rigid templates.

Discuss literature with a "what is solved — what is still missing — why this paper is needed" structure using clear comparative language only where evidence supports it. Never turn critique into belittlement or hide genuine gaps behind polite fog.

### Meaning-Preserving Polish or Translation

Default to minimal edits. Fix grammar, ambiguity, redundancy, terminology inconsistency, and unnatural phrasing first, then verify every meaning invariant. Without authorization, do not reorganize arguments, add new claims, or inflate conclusion strength.

### Compression or Expansion

Operate by information value rather than mechanical sentence count. When compressing, cut repetition, low-value detail, and decorative packaging first; when expanding, fill only real gaps in the argument chain. Protect core definitions, evidence, comparison baselines, and necessary transitions.

### Bilingual Research Paper Drafting, Detail Checks, and Desktop Export

When drafting core paragraphs and full chapters, do not let literal English habits produce stiff, unreadable Chinese translationese. First lay out the entire logic smoothly in plain, simple Chinese, polish it paragraph by paragraph into natural academic expression, and then align each sentence strictly to idiomatic English. Keep both versions strictly matched; never sneak elevated claims into the English version that are absent from the Chinese, and keep both languages natural on their own.

Plan where information belongs before writing: the abstract states only the innovation, proposed method or benchmark, and final headline result without crowding granular experiment numbers into the abstract or introduction. Body text does not need to repeat every cell of every table; write the key experimental conclusions and the handful of core numbers supporting them, placing the rest in tables and appendices—or delete experiments that do not even belong in an appendix. Never place internal version tags (`v2`, `Stage-2b++`, `iter_xxxxxx`), local script names, or disk paths in paper text, captions, tables, or appendices.

When explaining a core method or mechanism, do not stay on abstract symbols throughout; trace one concrete input example from start to finish and write down what key tensors, physical quantities, or representations actually turn into at each step. Whenever you hit a word uncommon in ordinary language, ask repeatedly whether the concept needs to exist at all instead of inventing it and patching it with parentheses; delete it upfront and explain the idea in common words.

After finishing a draft or modifying `.tex` files, check full-paper numeric consistency, symbols and equations, vertical-rule-free tables, cross-references, `.bib` authenticity, and build logs against [latex_detail_rules.md](references/latex_detail_rules.md). Before inserting every `\cite{}`, verify the real authors, year, and current formal publication status of the `.bib` entry; never fabricate citation keys from memory, never keep an already published paper marked as a preprint, and never label a pure preprint as accepted at a top venue.

After major chapter drafts, logical restructures, or full final revisions, alongside compiling the clean academic PDF, export a bilingual side-by-side review PDF (preserving core figures and section- or paragraph-level Chinese guidance) to the Desktop (`~/Desktop`) or `work/exports/` so I can flip through it directly.

### Handling Reviewer Comments

Identify the real concern behind each reviewer comment instead of copying the reviewer's local patch mechanically. Check how it relates to positioning, evidence, and length constraints, then choose `accept`, `partial accept`, `clarify`, or `reject`.

In the rebuttal, state the judgment, concrete action taken, and manuscript location directly. Skip excessive thanks, apologies, or promises beyond the paper's scope.

If multiple comments probe the same issue, pick the single validation most likely to move judgment and run it reliably; explicitly decline or defer remaining low-gain, out-of-scope, or infeasible items. Never design multiple low-powered experiments just to look cooperative.

State only changes already verified by the manuscript, results, or other artifacts. During planning, use planned or conditional wording; never draft past-tense replies claiming "we added experiments", "results show", or "we revised Section X".

When a task asks only for a revision plan, do not attach a completed rebuttal. If the user also wants a rebuttal template, mark it explicitly as "use after completing the corresponding work" with conditional sentences or placeholders.

## Output Rules

- By default, output ready-to-use prose first without long self-explanations.
- Add brief notes only when rejecting or partially accepting requests, when evidence is missing, when multiple substantive interpretations exist, or when a suggestion alters research meaning.
- For polishing tasks with no substantive logic problems, return only the revised text without manufacturing change logs.
- If a better substantive logic exists without authorization, list it separately after the text as "Substantive suggestion not applied directly".
- Show reasoning step-by-step only when the user explicitly asks for explanation, verification, or line-by-line comparison.
- Never write planned experiments, analyses, or edits as already completed facts.
- In planning tasks, do not produce completed-tense rebuttals by default; never promote `Planned` to `Executed` or `Verified`.

## Pre-Delivery Checklist (14 Items)

Check and fix every item:

1. Does every new addition serve the main thread and fit its section function?
2. Is length proportional to the argumentative value of that information?
3. Did flattering the user or reviewer cause scope drift?
4. Are there auto-added defensive caveats, disclaimers, or limitations?
5. Are there metaphors, useless quotes, grandiosity, stacked modifiers, or forced summaries?
6. Can the target reader understand on one pass who did what, found what, and why it matters?
7. Was academic quality mistaken for long sentences, abstract nouns, passive voice, or obscure words?
8. Can core terms be recognized by peers and connected to existing literature?
9. Are causality, modality, scope, quantifiers, comparisons, and claim strength unchanged?
10. Did explanations written for AI, ad-hoc notes, or unverified guesses leak into body text?
11. Were mature expressions changed unnecessarily?
12. If evidence is missing, was the gap stated plainly outside the body rather than fabricated or softened across the paragraph?
13. Was anything labeled "partial accept" while actually incorporating the reviewer's entire scope?
14. Were planned edits, placeholders, or conditional changes misstated as already done?
