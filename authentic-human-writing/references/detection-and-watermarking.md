# Detection and watermarking: what is known (to December 2026)

**How this was compiled.** Sources were found by web search and read as search excerpts and abstracts, not as full papers (direct access was blocked during research). Open the source before quoting a figure in published work. Items marked **[inference]** are reasoning, not findings. Items marked **[vendor]** are company claims.

**What to use it for.** Understanding why generic prose reads as generic, and answering questions honestly. It is not a recipe for passing a detector.

## Contents
1. Detection signals · 2. Zero-shot detectors · 3. Trained and commercial detectors · 4. French · 5. False positives · 6. Watermarks · 7. What editing changes · 8. Implications · Sources

## 1. Detection signals

| Signal | What it measures | Limits |
|---|---|---|
| Perplexity | How predictable each token is to a reference model. Sampling favours likely continuations, so output tends to score low. | Simple, formal or formulaic human text is predictable too. |
| Burstiness | Variation across the text. Defined inconsistently: variation in sentence length in some papers, in sentence perplexity in others. | Weak alone; not consistently important across domains and generators [1]. |
| Grammar and style | Instruction-tuned models lean to noun-heavy, dense prose; participial clauses run at 2 to 5 times the human rate [2]. | Varies by model and genre. |
| Vocabulary | Excess words in 2023–24 PubMed abstracts: *delves* (28×), *underscores* (13.8×), *showcasing* (10.7×) [3]. | Dates quickly: *delve* has already faded. |
| Discourse | Even paragraphs, claim-explain-recap units, balanced hedging, low specificity. | Mostly reported by human readers; hard to count. |

Two findings correct common advice:

- **The passive is not an English AI tell.** GPT-4o used agentless passives at about *half* the human rate [2]. Cut a passive because it hides something, not to look human.
- **Experienced readers do well.** A majority vote of five frequent LLM users misjudged 1 article in 300. They used vocabulary, but also formality, originality and clarity [4]. Swapping words doesn't address the last three.

Contrastive negation ("not X but Y") is reported as overused by some models, including 2.5 to 9.2 times a human reference in Mandarin [5]. One benchmark did not count it as a gap [6]. No French measurement was found.

## 2. Zero-shot detectors

- **GLTR** (2019) colours tokens by their rank in a model's predictions, as an aid to a human reader.
- **DetectGPT** (2023) perturbs a passage and checks whether the original sits at a local peak of model probability. **Fast-DetectGPT** [7] replaces costly perturbation with conditional probability curvature.
- **Binoculars** [8] divides a text's perplexity by a cross-perplexity between two related models, which corrects for prompts that make odd text likely. It reports over 90% of ChatGPT samples caught at a 0.01% false-positive rate.

Results move a lot with the reference model and domain, so headline rates aren't guarantees. These methods rely on a model that knows the language well: with a mostly English model, "surprise" in French partly measures the model's weakness **[inference]**.

## 3. Trained and commercial detectors

Trained detectors fine-tune an encoder (RoBERTa, DeBERTa, XLM-R; CamemBERT family for French) on human and machine text. They do well on data like their training set and lose accuracy on new domains, models and attacks.

- **RAID** [9]: 6 million+ texts, 11 models, 8 domains, 11 attacks. Open detectors showed dangerously high false-positive rates at default thresholds; changing the sampling strategy or adding a repetition penalty hurt accuracy.
- **Weber-Wulff et al.** [10]: 14 tools, none reliable, with a bias towards "human". Turnitin ranked first and Compilatio second (about 74–80% depending on scoring).
- **Pangram**: did best in several recent comparisons reported by Wikipedia; weaker on models newer than its training data and on "humanized" text.

Commercial tools don't publish their features. GPTZero has publicly described perplexity and burstiness; others say only "trained classifier". Treat detailed claims about their internals as guesses. Sentence-level highlights rest on far less text than a document score and deserve less trust **[inference]**.

## 4. French

- **Tokenization.** In seven 2026 tokenizers, French needed about 31% to 58% more tokens than English for the same content [11] (single-author preprint, translated corpora). Per-token averages and thresholds set on English therefore don't carry over cleanly **[inference]**.
- **An English accent.** Guo et al. [12] compared human and LLM text in French and Chinese and found unnatural output reflecting English-centric patterns in vocabulary and grammar. A second study found elevated "translationese" in non-English generations [13]. This is the best evidence for giving French its own rules.
- **French detectors.** Antoun et al. [14] trained on English data translated into French: strong in-domain, weaker out of domain. A related public model card gives F1 0.97 on its test set and 0.45 on an adversarial set. A multilingual study reports F1 95% for French against 98% for English [15].
- **Human readers.** For French and English texts, Alavoine et al. [16] concluded that generated texts share features but aren't clearly identifiable.
- **Benchmarks.** MULTITuDE's 11 languages don't include French; its authors found English a poor training language for generalizing to others [17].

| Tool | French support | Evidence for French |
|---|---|---|
| Compilatio | Yes (French company) | 94–99% reliability, under 1% false positives **[vendor]**; the independent test above was in English |
| Lucide | Yes, French-focused | Publisher's own study only **[vendor]** |
| Copyleaks | Yes | 99.88% on human and 96.18% on AI text **[vendor]** |
| Pangram | Yes | 0.0052% false positives **[vendor]** |
| GPTZero | Multilingual model | No French figure found |
| Turnitin | Reports conflict; a December 2026 extension to French is mentioned | Check Turnitin's own page |
| Originality.ai, Sapling, Winston AI, ZeroGPT | Not established here | None found |

No independent French benchmark of the commercial tools turned up. That absence is itself worth telling a user who faces an accusation.

## 5. False positives

- Seven detectors flagged 61% of 91 TOEFL essays by non-native writers on average [18]. A 2026 re-test with a current detector found a smaller but real gap [19], so the size of the bias depends on tool and corpus.
- Also exposed: formal academic, legal and technical prose, templates, short texts, heavily edited texts. All are regular by design.
- A score is not evidence of authorship. Drafts, notes and version history are better evidence.

## 6. Watermarks

A watermark is put in at generation by whoever runs the model. It is a statistical pattern in word choice; you can't see it, and only a detector with the right key can test for it. Style tells and watermarks are unrelated: a text can have either, both or neither.

| Family | Mechanism | Notes |
|---|---|---|
| Green list (Kirchenbauer et al. [20]) | Previous token(s) seed a split of the vocabulary; "green" tokens get a boost (soft) or are the only ones allowed (hard). Detection is a z-test on the green count. | Distorts probabilities. Can be detected in short passages when unedited. |
| Gumbel / exponential (Aaronson) | A keyed pseudorandom draw replaces ordinary sampling. | Distribution preserved on average over keys. |
| Edit-distance (Kuditipudi et al. [21]) | Text is aligned to a long key sequence with edit distance. | Distortion-free; the SemStamp paper found it weak under paraphrase. |
| Cryptographic (Christ et al. [22]) | Undetectable without the key, in theory. | Costly and fragile in practice. |
| Tournament (SynthID-Text [23]) | Candidate tokens compete through layers of keyed scoring functions. Has distortionary and non-distortionary modes. | In production in Gemini. Weak when few continuations are plausible. |
| Semantic (SemStamp [24]) | Marks regions of sentence-embedding space instead of tokens. | More paraphrase-robust in its authors' tests; slower generation. |

Low entropy limits every token scheme: with one likely next word there is nothing to choose, so quotations, code and set phrases carry little signal.

**Deployment.** Google documents SynthID-Text in Gemini. OpenAI built a text watermark but called it easy to circumvent. Wikipedia reports an August 2026 Anthropic announcement about watermarking Claude's output; not confirmed here with Anthropic.

**English and French.** Mechanisms are language-neutral, but signal grows with the number of scored tokens. French has more tokens per idea, yet word endings are often forced and add little **[inference]**. Watermarks lose consistency across translation: in He et al. [25], detection fell sharply when text was generated in one language and translated to another.

## 7. What editing changes

- Token schemes score short windows of consecutive tokens. A window survives if its tokens do.
- **Synonym swaps** disturb only nearby windows, leave most of the pattern, and usually make the prose worse.
- **Recomposing** (new order, new sentences, merged or dropped ideas) leaves fewer original windows, so the evidence is diluted. That is a by-product of real rewriting.
- **Dilution isn't erasure.** After strong *human* paraphrase, a green-list watermark was still detectable after about 800 tokens on average at a 1e-5 false-positive rate [26].
- **An AI rewrite is itself generated text.** It may carry the rewriting model's own watermark and style.
- Automated paraphrase lowers detection for many tools, but quality and meaning drift with it.

## 8. Implications for this skill

1. Optimize for the reader. Specific content, a real position and uneven structure are what experienced readers notice.
2. Don't chase perplexity or burstiness. Odd words raise the first, random lengths the second; both make worse prose.
3. Treat French as its own system.
4. Word lists age. Update the catalogs, and trust the structural entries longest.
5. Never promise a score. If asked, "this may read better and may or may not change what a detector says" is the honest answer.

## Sources

1. Stylometric comparisons, arXiv [2507.10475](https://arxiv.org/abs/2507.10475); see also [2603.17522](https://arxiv.org/abs/2603.17522).
2. Reinhart et al., "Do LLMs write like humans? Variation in grammatical and rhetorical styles", PNAS 2025. [doi:10.1073/pnas.2422455122](https://www.pnas.org/doi/10.1073/pnas.2422455122)
3. Kobak et al., "Delving into LLM-assisted writing in biomedical publications through excess vocabulary", Science Advances 2025. [doi:10.1126/sciadv.adt3813](https://www.science.org/doi/10.1126/sciadv.adt3813)
4. Russell, Karpinska, Iyyer, "People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text", ACL 2025. [arXiv:2501.15654](https://arxiv.org/abs/2501.15654)
5. "Not X, but When: Diagnosing a Mandarin LLM Writing Tic through Contextual Appropriateness", 2026 preprint. [arXiv:2610.22249](https://arxiv.org/abs/2610.22249)
6. "SlopBench: How Well Can We Rank Language Models by Slop?", 2026 preprint. [arXiv:2609.33905](https://arxiv.org/abs/2609.33905)
7. Bao et al., Fast-DetectGPT. [arXiv:2310.05130](https://arxiv.org/abs/2310.05130)
8. Hans et al., "Spotting LLMs With Binoculars", 2024. [arXiv:2401.12070](https://arxiv.org/abs/2401.12070)
9. Dugan et al., "RAID", ACL 2024. [arXiv:2405.07940](https://arxiv.org/abs/2405.07940)
10. Weber-Wulff et al., "Testing of detection tools for AI-generated text", Int. J. for Educational Integrity 19:26, 2023. [doi:10.1007/s40979-023-00146-z](https://link.springer.com/article/10.1007/s40979-023-00146-z)
11. Serval, "The Invisible Language Tax", 2026 preprint. [arXiv:2609.39001](https://arxiv.org/abs/2609.39001). Background: Petrov et al., NeurIPS 2023, [arXiv:2305.15425](https://arxiv.org/abs/2305.15425)
12. Guo et al., "Do Large Language Models Have an English Accent?", ACL 2025. [arXiv:2410.15956](https://arxiv.org/abs/2410.15956)
13. "An Investigation of Translationese in the Generations of Multilingual Large Language Models", 2026 preprint. [arXiv:2608.17399](https://arxiv.org/abs/2608.17399)
14. Antoun, Mouilleron, Sagot, Seddah, "Towards a Robust Detection of Language Model-Generated Text", TALN 2023. [arXiv:2306.05871](https://arxiv.org/abs/2306.05871)
15. "Classification of Human- and AI-Generated Texts for English, French, German, and Spanish". [arXiv:2312.04882](https://arxiv.org/abs/2312.04882)
16. Alavoine et al., "Sur les limites de l'identification par l'humain de textes générés automatiquement", TALN 2024. [ACL Anthology](https://aclanthology.org/2024.jeptalnrecital-trad.11/)
17. "MULTITuDE", EMNLP 2023. [ACL Anthology](https://aclanthology.org/2023.emnlp-main.616/)
18. Liang et al., "GPT detectors are biased against non-native English writers", Patterns 2023. [arXiv:2304.02819](https://arxiv.org/abs/2304.02819)
19. "Different Time, Different Language: Revisiting the Bias Against Non-Native Speakers in GPT Detectors", 2026 preprint. [arXiv:2602.05769](https://arxiv.org/abs/2602.05769)
20. Kirchenbauer et al., "A Watermark for Large Language Models", ICML 2023. [arXiv:2301.10226](https://arxiv.org/abs/2301.10226)
21. Kuditipudi et al., "Robust Distortion-free Watermarks for Language Models", TMLR 2024.
22. Christ, Gunn, Zamir, "Undetectable Watermarks for Language Models", COLT 2024.
23. "Scalable watermarking for identifying large language model outputs", Nature 2024. [doi:10.1038/s41586-024-08025-4](https://www.nature.com/articles/s41586-024-08025-4)
24. "SemStamp: A Semantic Watermark with Paraphrastic Robustness for Text Generation", NAACL 2024. [arXiv:2310.03991](https://arxiv.org/abs/2310.03991)
25. He et al., "Can Watermarks Survive Translation?", ACL 2024. [arXiv:2402.14007](https://arxiv.org/abs/2402.14007)
26. Kirchenbauer et al., "On the Reliability of Watermarks for Large Language Models", ICLR 2024. [arXiv:2306.04634](https://arxiv.org/abs/2306.04634)

Vendor and tool claims: [Compilatio support](https://support.compilatio.net/hc/en-us/articles/17408769118993-How-reliable-is-the-Compilatio-AI-detector), [Lucide](https://lucide.ai/en/), [Wikipedia: AI content detection](https://en.wikipedia.org/wiki/Artificial_intelligence_content_detection), [Wikipedia: Pangram](https://en.wikipedia.org/wiki/Pangram_(AI_detector)), [Wikipedia: AI watermarking](https://en.wikipedia.org/wiki/AI_watermarking). Figures for Copyleaks and Pangram in French come from third-party articles repeating the companies' numbers.

The GLTR, DetectGPT and GPTZero descriptions and the mechanism summaries in section 7 are general background knowledge, not tied to a source above.
