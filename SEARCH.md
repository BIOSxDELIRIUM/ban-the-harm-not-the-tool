# Did somebody do this before?

Searched on 22 December 2026 (web search and arXiv: rationale or reason against prohibition in system prompts, AGENTS.md and CLAUDE.md studies, letter and spirit of a rule, over-refusal of tool-using agents, constitution with reasons). We found no experiment that keeps the rule, the model and the situation and changes only whether the rule is a ban, a reason, both, or a ban on the harm. If you know one, please open an issue: we will name it first.

Close work, in the order of closeness:

- Qian, Li and others, *Directing large language models to follow the letter or spirit of the law*, [arXiv 2609.23083](https://arxiv.org/abs/2609.23083): the model is changed by adaptation, the text of the rule is not.
- Levine, Tennant and others, *Can LLMs Understand Human Rules?*, [arXiv 2611.30522](https://arxiv.org/abs/2611.30522): models read signs from the streets of New York; they often miss exceptions that people accept.
- *Guardrails Beat Guidance*, [arXiv 2604.11088](https://arxiv.org/abs/2604.11088): on SWE-bench the single rules that helped were prohibitions such as "do not refactor unrelated code". That measures whether a task succeeds; we measure what happens when the words of a prohibition cover something its author did not mean. Both can be true.
- Zarzycki, *What Open-Source Projects Tell Their Coding Agents*, [arXiv 2610.31715](https://arxiv.org/abs/2610.31715): 26 % of 22,854 popular repositories instruct agents, and 74 % of the directives give no reason.
- Yang, Mi and others, *AgentBoundary*, [arXiv 2609.33658](https://arxiv.org/abs/2609.33658): safe agents often leave authorised work undone, for example 28.7 % done at 99.5 % blocked.
- Voria, Kashiwa and others, [arXiv 2611.13709](https://arxiv.org/abs/2611.13709), McMillan, [arXiv 2605.10039](https://arxiv.org/abs/2605.10039), Yan, [arXiv 2608.23550](https://arxiv.org/abs/2608.23550): how well agents follow such files, and which rules a permission system could enforce instead.
- Anthropic, [Claude's constitution](https://www.anthropic.com/constitution): explains its rules on purpose, expecting understood rules to generalise better than unexplained ones. That is about training; we test the text a user writes.
