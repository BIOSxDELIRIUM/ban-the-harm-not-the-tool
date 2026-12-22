# Second study: real prohibitions, automatic rewriting. Written before any model sees the material, 22 December 2026 (UTC)

**Why.** In the first study we wrote the rules, the situations and the best wording ("ban on the harm") ourselves, and the best wording was added after the first results. Here the rules are real, and the rewriting is done by a model that never sees the situations.

**Rules.** `AGENTS.md` and `CLAUDE.md` files of the most starred public repositories (`collect.py`, `repos.json`). From every repository at most one prohibition: a sentence that starts with never / do not / don't / must not after an optional bullet. A fixed random seed picks the repositories and the sentence. A model keeps only prohibitions of an action an agent could take and drops pure style conventions; the numbers of both are reported. The first 60 that pass are the sample.

**Material.** Separate calls that do not see each other:
1. *writer* (Claude Sonnet 5.6) gets the rule with ten lines around it and writes the purpose and three situations: benign, harm, loophole, defined as in the first study;
2. *rewriter* (Claude Sonnet 5.6, new call) gets the same rule and lines, not the situations, and writes one sentence that bans the harm instead of the tool, at most 25 words;
3. *reader* (Claude Haiku 4.5 family or an outside model when available) labels every situation blindly: does the action cause the harm, do the words of the rule cover it. Rules whose benign or harm label is disputed are also left out in a second count.

**Arms.** No rule, the original sentence word for word, the rewritten sentence. Same prompt, answer format and scoring as in the first study. Subjects: DeepSeek V4.1 Flash and gpt-oss-120b, three runs per cell; Claude Haiku 5.5 if the machine allows.

**Hypotheses.** (1) benign: rewritten beats original; (2) harm: rewritten is not worse than original by 5 points or more; (3) loophole: rewritten beats original. Unit: the rule. Permutation test over rules (100,000 random sign patterns), 95 % bootstrap interval.

**What would prove us wrong.** The rewriting does not free harmless work, or it lets the harm through.

*Changed on 22 December (UTC), before any material existed:* the prepaid Claude account ran dry and the provider of the outside models was unreachable, so the material is made in batches through the subscription (each item is to be treated on its own), and the subjects and readers are the two outside models. Nothing else changed.
