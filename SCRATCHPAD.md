# Dissertation scratch pad

A shared, evolving notebook for every MindAttic manuscript (Dissertation.*). Anything that might be
useful to any of them goes here as it turns up: a verified finding, a source worth chasing, a
research tactic, a cross-link between papers, an open question. It is a working file, not a
manuscript: nothing here is cited from here. A finding moves into a paper only through that paper's
own research notes and ledger, at its verified level.

**Rules for entries.** Date every entry. Give the verification level for any source (Full text read /
Abstract or publisher page read / Record located / Unchecked lead). Mark cross-paper ideas as
*hypothesis* until a paper's research supports them. Never delete an entry; strike it through or add
a dated correction under it. Newest entries at the top of each section.

Papers: **SET** Synthetic Exchange Theory, **EAS** Elenchus at Scale, **NHA** Nested Hierarchy
Abstraction, **LFAM** Lease-Fenced Agent Mesh, **BOV** Brevity over Verbosity.

---

## 0. Synthetic Exchange Theory first

SET (consent, reciprocity and exit in exchange between people and synthetic intelligence) is the
paper this pad serves first (owner, 2026-12-11). Check every new entry for an SET angle.

- 2026-12-12. **Reciprocity, disclosure and consent design: four new sources (nightly pass).**
  - Nouwens, M., Liccardi, I., Veale, M., Karger, D., & Kagal, L. (2020). Dark patterns after the
    GDPR: Scraping consent pop-ups and demonstrating their influence. In *Proceedings of the 2020
    CHI Conference on Human Factors in Computing Systems*. Association for Computing Machinery.
    (Pages not yet seen; the DOI 10.1145/3313831.3376321 is from search results and has not been
    resolved, so do not cite it yet.) **Full text read in part**: the abstract and Study 1 verbatim,
    and Study 2 only through a summary. URLs read: https://arxiv.org/abs/2001.02479 and
    https://ar5iv.labs.arxiv.org/html/2001.02479. Verbatim results: 680 of the top 10,000 UK
    websites ran one of the five most popular consent platforms and could be scraped; "only 11.8%
    of sites met these basic requirements" (explicit consent, rejecting as easy as accepting, no
    pre-ticked boxes). The abstract reports a field experiment with 40 participants: "removing the
    opt-out button from the first page increases consent by 22--23 percentage points"; "more
    granular controls on the first page decreases consent by 8--20 percentage points"; and banner or
    barrier style "has no effect". Per-condition figures (22.0 and 23.1 pp; -8.8 to -20.0 pp) and
    the Study 2 limitations (young, university-educated sample; condition order not kept) come from
    the summary only and must be checked against Study 2 before use. Serves **SET** directly: the
    layout of the exit option alone moves consent rates by about a fifth. Whether that makes such
    consent unfree is for SET to argue (*hypothesis*). Also serves BOV, since the cost of a choice
    depends on where it sits as well as on how many words state it (*hypothesis*).
  - Bakos, Y., Marotta-Wurgler, F., & Trossen, D. R. (2014). Does anyone read the fine print?
    Consumer attention to standard-form contracts. *The Journal of Legal Studies, 43*(1), 1-35.
    (End page and DOI 10.1086/674424 are from RePEc and search results; neither has been confirmed
    or resolved.) **Abstract read**, at https://chicagounbound.uchicago.edu/jls/vol43/iss1/2; the
    repository holds no full text. The study tracked browsing by 48,154 monthly visitors to the
    websites of 90 online software companies: "only one or two of every 1,000 retail software
    shoppers access the license agreement," and most who do "read no more than a small portion".
    The authors conclude that the limit on becoming informed is reading and understanding the terms,
    not the cost of reaching them. Reading-time figures are not in the abstract; get them from the
    full text. This is field data that agrees with Obar & Oeldorf-Hirsch (2020, laboratory), and it
    serves **SET** (nominal consent) and BOV.
  - Ishowo-Oloko, F., Bonnefon, J.-F., Soroye, Z., Crandall, J., Rahwan, I., & Rahwan, T. (2019).
    Behavioural evidence for a transparency-efficiency tradeoff in human-machine cooperation.
    *Nature Machine Intelligence, 1*, 517-521. (Volume and pages are from a search summary; the DOI
    10.1038/s42256-019-0113-5 comes from the publisher's press release and has not been resolved.)
    **Secondary only**: the Max Planck Institute press release of 13 November 2019 was read
    (https://www.mpib-berlin.mpg.de/press-releases/human-machine-interactions); the paper was not.
    The study was an online repeated prisoner's dilemma with "almost 700" participants, some of whom
    were told the wrong identity for their partner. Bots that passed as humans won more cooperation,
    and once a bot's true identity was disclosed, "cooperation rates decreased." Before any use,
    the paper itself must supply the effect sizes, the per-condition N and the authors'
    tradeoff claim. This bears directly on **SET**: disclosing that a party is synthetic may cost the
    exchange efficiency, so a disclosure norm has a measurable price (*hypothesis*: whether
    that price justifies anything is a normative question SET must argue, and on this evidence
    disclosure is not free).
  - Karpus, J., Krüger, A., Tovar Verba, J., Bahrami, B., & Deroy, O. (2021). Algorithm
    exploitation: Humans are keen to exploit benevolent AI. *iScience, 24*(6), 102679.
    (Bibliographic details are from search results; the DOI 10.1016/j.isci.2021.102679 has not been
    resolved.) **Record located** only, from the DOAJ and PMC listings: the fetch of PMC8219775 was
    blocked by a CAPTCHA. Search summaries describe nine experiments using classic social dilemmas
    and a new Reciprocity game, in which people expected an AI partner to cooperate about as much
    as a human but returned less to it and exploited it more. **Unverified**; the next pass should
    read the full text through Europe PMC (PMC8219775) or the open PDF at pure.mpg.de. If it holds,
    it is the most direct evidence yet for **SET's reciprocity condition**: humans may under-reciprocate
    to synthetic parties, the reverse of the usual worry (*hypothesis*).
  - Taken together (*hypothesis*, for SET to argue): consent to synthetic systems is shaped by
    interface design (Nouwens) and goes largely unread (Bakos; Obar & Oeldorf-Hirsch);
    disclosing synthetic identity may lower cooperation (Ishowo-Oloko); and reciprocity toward
    synthetic parties may fail on the human side (Karpus). A fair-exchange theory would then need
    obligations running in both directions.

- 2026-12-11. **Disclosure when a machine alters text people rely on (BOV pass 5).**
  - Kryscinski, McCann, Xiong & Socher (2020), EMNLP. Full text read. Showing the source evidence
    beside a model's output made human checkers 21% faster and raised their agreement by 38%.
    Supports disclosing the original alongside machine-altered text (*hypothesis* as an SET
    disclosure norm).
  - Fabbri et al. (2021), SummEval, TACL. Full text read. Crowd and expert judgments of summary
    quality were uncorrelated: who audits machine output matters (SET accountability -
    *hypothesis*).
  - Guidroz et al. (2025), preprint. Full text read. Randomized, N = 4,563: LLM-simplified text
    raised comprehension accuracy from 44.3% to 48.2%, but some texts lost comprehension after
    simplification, and the system's authors state that edits may introduce inaccuracies.
  - Maynez et al. (2020), ACL. Full text read. In 500 news summaries, 73-79% of system summaries
    contained a hallucinated span. Machine alteration needs a verification step, not trust.
  - Combined with the BOV corpus's reader-controlled switch back to the original: reversibility
    plus disclosure of the source is one concrete design for fair machine alteration of text
    (*hypothesis*).
- 2026-12-11. **Consent leads checked (BOV pass 4); the evidence is now in hand.**
  - Obar & Oeldorf-Hirsch (2020), Information, Communication & Society. Abstract read. N = 543:
    74% skipped the privacy policy; mean reading times 73 s (privacy policy) and 51 s (terms of
    service) against estimated 29-32 and 15-17 minutes needed; 98% missed planted "gotcha" clauses
    (data shared with the NSA; first-born child as payment).
  - McDonald & Cranor (2008), I/S 4(3). Full text read (author pre-press). National cost of reading
    privacy policies about $781 billion a year. The paper gives 244 hours per person per year in
    Table 7 and 201 in its conclusion: cite the table and note the discrepancy.
  - Enama et al. (2012). Abstract read. Consent forms with 63% fewer words gave the same
    comprehension (N = 111; no significant difference on either measure). Shorter terms need not
    cost understanding.
  - Nishimura et al. (2013), BMC Medical Ethics. Full text read. Across 54 interventions, enhanced
    consent forms (simplified, often shorter) improved understanding, SMD 1.73 (95% CI 0.99-2.47).
  - Flory & Emanuel (2004), JAMA. Abstract read. Enhanced forms improved understanding in only 6 of
    15 trials; one-to-one discussion worked best.
    **Addition 2026-12-12 (abstract re-read through OpenAlex; still abstract level):** Flory, J., &
    Emanuel, E. J. (2004). Interventions to improve research participants' understanding in
    informed consent for research: A systematic review. *JAMA, 292*(13), 1593-1601. (OpenAlex gives
    the DOI 10.1001/jama.292.13.1593 and PMID 15467062; the DOI has not yet been resolved.) The
    review searched MEDLINE from 1966 to March 2004 and found 30 studies reporting 42 trials, mostly
    of multimedia or enhanced-form interventions, with mixed results and many trials of limited
    quality. More one-to-one time with a neutral educator appeared most effective. Satisfaction and
    willingness to enroll were not significantly reduced. The paper's own words: participants "may
    frequently not understand". The "6 of 15" figure was not visible in this pass; confirm it in
    the full text.
  - Masson & Waldron (1994). Abstract read. Plain-language redrafting of legal contracts helped,
    but absolute comprehension stayed very low because the concepts themselves were hard. Limit:
    brevity cannot fix conceptual difficulty.
  - Reber & Schwarz (1999). Abstract read. Easier-to-read statements are judged truer. Risk for SET:
    fluent terms can persuade as well as inform.
  - Reading of the evidence for SET (*hypothesis*, for SET to argue): when terms go unread, the
    consent they record is largely nominal; shorter forms can keep comprehension unchanged or raise
    it; dialogue outperforms documents; and readable text carries a persuasion risk that a fair
    exchange must guard against.

- 2026-12-11. **Consent needs comprehension, and verbosity defeats it.** SET's consent condition
  assumes a person can understand the terms they accept. Leads to verify (*unchecked*): McDonald &
  Cranor (2008), "The cost of reading privacy policies", I/S: A Journal of Law and Policy for the
  Information Society - reportedly estimates the time to read every privacy policy a person meets
  in hundreds of hours a year; Obar & Oeldorf-Hirsch (2020), "The biggest lie on the internet:
  Ignoring the privacy policies and terms of service policies of social networking services",
  Information, Communication & Society - reportedly most participants accepted terms in seconds and
  missed planted clauses; Flory & Emanuel (2004), JAMA, systematic review of interventions to
  improve research participants' understanding in informed consent - reportedly shorter or
  simplified forms had mixed effects and conversation helped more. Together these would let SET
  argue that verbose terms make consent nominal (*hypothesis* until verified), and BOV supplies the
  memory mechanism (Section 3).
- 2026-12-11. **Exit as a reader-controlled switch.** In the BOV corpus the reader can restore the
  original text at any moment, mid-conversation; every machine change is recorded and reversible.
  A concrete, working instance of SET's "real exit" applied to machine-altered content
  (*hypothesis*: whether reversibility of this kind satisfies SET's exit condition is for SET to
  argue).
- 2026-12-11. **A data point on synthetic labour.** In the BOV corpus run, 24 language-model agents,
  run one after another, rewrote 157,058 words (5,446 lines) in about 3.1 hours of agent time and
  2.89 million tokens, under human-written rules, with a human approving every outward step and
  reviewing exceptions. Possible SET use: a measured example of the human/synthetic division of
  labour, where the human sets terms and gates and the synthetic agent produces (*hypothesis*).
- 2026-12-11. **Quantity norm in human-machine exchange.** Grice's maxim of quantity (as
  informative as required, and no more; record located) is a candidate norm for what a synthetic
  party owes a human counterparty in disclosure: neither withholding nor burying. *Hypothesis.*

## 1. Standards and decisions (owner)

- 2026-12-11. Writing standard for every paper: pure academia; factual, not dry; the writer may be
  interested in the results where the evidence earns it; evidence for and against at equal weight;
  no conclusion the research does not back (otherwise a hypothesis); full APA 7 citations; sibling
  scale (literature chapter, formal model, test design, research notes, ledger). Filed as DT-T30;
  conformance tickets DEAS-T51, DNHA-T64, SET-T113 (LFAM and BOV not yet in the ticket database).
- 2026-12-11. Exports stay in each paper's repo (`exports/bundles`, published to `exports/`), never
  in `D:\Projects\MindAttic\ePub`, which is for prose.

## 2. Research tactics

- 2026-12-11. Many publisher sites (PsycNet, ScienceDirect, Springer, Wiley, PubMed pages) block or
  blank automated fetches. Abstracts are reliably reachable through Europe PMC, OpenAlex, Crossref
  and ERIC; psychclassics.yorku.ca carries full texts of some classics (e.g., Miller 1956). PDFs
  fetched by the web tool often cannot be read, so plan for abstract-level verification and list
  full texts to obtain by library.
- 2026-12-11. Check that a famous study says what its reputation says before citing it. Example:
  Mayer et al. (1996) "When less is more" compared a *visual* caption-and-illustration summary with
  full text, not a shortened prose text.

## 3. Findings that may serve more than one paper

- 2026-12-11. Narrative and screen reading (BOV pass 6). Lan et al. (2025, JEMR; 2026, Applied
  Psycholinguistics), full text read in part: players skipped about 64-69% of subtitle words in a
  narrative game and 73-87% of instruction subtitles in an action game, against about 30% in
  ordinary reading. Delgado et al. (2018) g = -0.21 and Clinton (2019) g = -.25, abstracts read:
  paper beats screen, more so under time pressure, but narrative-only texts showed no gap
  (g = -.04). Duggan & Payne (2009): skimmers keep important ideas, lose detail and inferences.
  BOV core; SET (terms read on screen under time pressure are the worst case for comprehension -
  *hypothesis*).
- 2026-12-11. What cutting may cost in narrative: Miall & Kuiken (1994), full text read -
  stylistically marked passages read longer and rated more affecting (r about .23-.33, four
  studies); Kensinger & Corkin (2003) - emotive words remembered more vividly; Zwaan (1994) - news
  mode gave poorer surface and better situation memory than literary mode; Szarkowska &
  Gerber-Morón (2018), full text read - viewers who understand the audio prefer full, unreduced
  subtitles. Kidd & Castano (2013) did not replicate (Panero et al., 2016, N = 792).

- 2026-12-11. Compression versus faithfulness (BOV pass 5, full texts read): Devaraj et al. (2021)
  - pushing for shorter output gave more readable text at the cost of completeness and more
  hallucination; SummEval - more compression, lower rated consistency (Kendall's tau -0.43);
  Zhang et al. (2024), TACL - instruction-tuned LLM summaries scored 0.97-0.99 on faithfulness and
  readers rated them equal to freelance writers'. Xu et al. (2016): overlap metrics reward copying,
  and no single metric captures both meaning and simplicity. ROUGE tracks faithfulness poorly
  (|rs| 0.16-0.20 vs 0.43 for entailment; Maynez et al., 2020).

- 2026-12-11. Jaeger (2010), Cognitive Psychology. Full text read in part (BOV pass 4). Speakers
  insert the optional "that" where information density is high (beta = 0.47): uniform information
  density. BOV (brevity stops paying where cuts create density peaks); NHA (information density per
  abstraction level - *hypothesis*).
- 2026-12-11. Piantadosi, Tily & Gibson (2011), PNAS. Full text read. Word length tracks
  information content in context, not frequency alone. Gibson et al. (2019), TiCS, abstract read:
  efficiency shapes language. BOV; SET (efficient codes between human and synthetic parties -
  *hypothesis*).
- 2026-12-11. Readability formulas (Flesch 1948; Klare 1974, 1976): records only; the claim that
  formulas poorly predict comprehension is NOT verified. Do not cite for content yet.
  Grice (1975) confirmed: pp. 41-58, in P. Cole & J. L. Morgan (Eds.), Syntax and semantics: Vol. 3.
  Speech acts, Academic Press.

- 2026-12-11. Reder & Anderson (1982), Memory & Cognition. Full text read (BOV pass 3). Added
  details hurt memory for main points even with main-point study time held equal (.750 vs .689);
  spacing helped independently. BOV core.
- 2026-12-11. Bransford & Johnson (1972). Full text read. A topic given *before* the passage roughly
  doubled recall (5.83 vs 2.82 idea units); given after, no effect. BOV limit; SET (terms must state
  what is being agreed to before the detail, not after - *hypothesis*); EAS (frame before asking -
  *hypothesis*).
- 2026-12-11. McNamara, Kintsch, Songer & Kintsch (1996). Abstract read. High-knowledge readers
  learned more deeply from *less* coherent text; low-knowledge readers from more coherent text.
  BOV counter-evidence; NHA/EAS (fit the abstraction level to the reader - *hypothesis*).
- 2026-12-11. Disfluency as a "desirable difficulty" in reading: Meyer et al. (2015) found no
  effect across 17 experiments (abstract read). Weak counter-evidence to brevity-as-fluency.

- 2026-12-11. Tislar & Steelman (2021). Full text read (BOV pass 2). With detail length and reading
  level controlled, added interesting detail had no main effect on recall or transfer (N = 110).
  Reports Rey (2012) d = 0.30 retention / 0.48 transfer and Sundararajan & Adesope (2020) g = -0.41
  (both secondary; verify in originals). BOV counter-evidence; EAS (whether extra framing in an exam
  prompt costs the examinee - *hypothesis*).
- 2026-12-11. Expertise reversal: Kalyuga, Ayres, Chandler & Sweller (2003); Oksa, Kalyuga &
  Chandler (2010) - explanatory notes in Shakespeare text helped novices, were redundant for experts
  and reversed the benefit. Abstracts read. BOV (one shortening does not suit every reader); SET
  (disclosure pitched to the least-informed party may burden the expert one - *hypothesis*); EAS
  (adaptive prompt length by examinee level - *hypothesis*).
- 2026-12-11. de Jong (2010), Instructional Science. Full text read. Cognitive load theory is close
  to unfalsifiable, its load measures weak, and effects from short system-paced lab lessons often
  vanish when learners set their own pace. Any paper leaning on cognitive load theory must cite
  this limit. Leppink et al. (2013), full text read: an instrument separating intrinsic, extraneous
  and germane load.
- 2026-12-11. Mayer & Johnson (2008). Abstract read. Short redundant on-screen labels *helped*
  retention (d = 0.47, 0.70): redundancy is not uniformly harmful; brevity of the redundant element
  matters.

- 2026-12-11. Kintsch, Welsch, Schmalhofer & Zimny (1990), JML. Full text read (BOV pass 1).
  Memory for exact wording appeared only on the immediate test; memory for the propositions said
  declined but persisted at 4 days; memory for the situation described stayed high regardless of
  delay. Footnote 2: which level survives depends on the task. BOV core; SET (what a person retains
  of terms they read - *hypothesis*).
- 2026-12-11. Reyna, Corbin, Weldon & Brainerd (2016), PMC. Full text read (BOV pass 1). Verbatim
  traces faded with delay while gist stayed stable, for narratives (48 students, 12-day retest).
  Settles the fuzzy-trace lead in Section 5 for narrative material.
- 2026-12-11. Rayner, Schotter, Masson, Potter & Treiman (2016), Psych. Sci. in the Public
  Interest. Abstract read. Reading faster or skimming costs comprehension (speed-accuracy
  trade-off). BOV (time must be saved by fewer words, not faster reading); SET (skimmed terms are
  not understood terms - *hypothesis*).
- 2026-12-11. Kintsch & Keenan (1973), Cog. Psych. Record located; formula seen only on lecture
  slides: reading time rises with the number of propositions, reportedly t = 6.4 + 0.94p seconds.
  Verify in the original before any use.
  **Update 2026-12-12 (still Record located):** Kintsch, W., & Keenan, J. (1973). Reading rate and
  retention as a function of the number of propositions in the base structure of sentences.
  *Cognitive Psychology, 5*(3), 257-274. (OpenAlex gives the DOI 10.1016/0010-0285(73)90036-4,
  not yet resolved.) The work is not open access, and neither OpenAlex nor Europe PMC carries an
  abstract. A web search found the study cited only in general terms, never with the formula. The
  formula therefore remains unverified: obtain the full text through a library, or drop the formula.
- 2026-12-11. Bransford, Barclay & Franks (1972): a 2025 replication reportedly did not reproduce
  the key effect (BOV pass 1 notes). Treat constructive-memory claims from it with care.

- 2026-12-11. Reder & Anderson (1980), JVLVB 19(2), 121-134, doi:10.1016/S0022-5371(80)90122-X.
  ~~Abstract read. Summaries of college textbook chapters beat the full chapters on main-point and
  inference questions, on learning related new material and on response time, at 20 min, 1 week
  and 6-12 months, even with the full text's main points underlined.~~
  **Correction 2026-12-11 (full text read, BOV pass 3):** summaries about one-fifth the length beat
  the full chapters in all 7 experiments; pooled over 63 subjects, 75.2% vs 65.3% accuracy, and the
  gap held at 1 week. At 6-12 months it was .595 vs .575, *not significant* and near the 50% floor.
  The long-delay claim from the abstract does not survive the full text. BOV core; possibly EAS (how
  much an examiner's prompt should say) - *hypothesis*.
- 2026-12-11. Cowan (2001), BBS 24(1), 87-114, doi:10.1017/S0140525X01003922. Abstract read.
  Short-term capacity about 4 chunks (3-5) when rehearsal and chunking are controlled. BOV; NHA
  (chunking as the cognitive analogue of abstraction levels - *hypothesis*); EAS (load on an
  examinee answering an oral question - *hypothesis*).
- 2026-12-11. Miller (1956), Psych. Review 63(2), 81-97, doi:10.1037/h0043158. Full text read.
  Span about seven items; recoding into chunks raises information held. NHA (recoding as
  hierarchy - *hypothesis*); BOV.
- 2026-12-11. Mayer & Fiorella (2014), coherence principle: 23 of 23 tests, median d = 0.86;
  Mayer (2009): 13 of 14 transfer tests, median d = 0.97. Publisher page read. Author-compiled,
  mostly one lab's multimedia lessons; covers extraneous material only. BOV; EAS (extraneous
  material in exam questions - *hypothesis*).
- 2026-12-11. Bransford & Johnson (1972), JVLVB 11(6), 717-726. Record located (abstract via
  snippet). Context given before a passage raised comprehension and recall; after, it did not.
  BOV (limit on cutting); EAS (framing a question before asking it - *hypothesis*).
- 2026-12-11. Grice (1975), maxim of quantity (both halves: as informative as required, and no
  more). Record located; norm, not evidence. BOV; SET (cooperative exchange between people and
  synthetic agents - *hypothesis*).
- 2026-12-11. Brysbaert (2019), JML 109, 104047, doi:10.1016/j.jml.2019.104047. Abstract read.
  Adult silent reading in English: 238 wpm non-fiction, 260 fiction (190 studies, 18,573
  participants). Any paper estimating reading time.
- 2026-12-11. Oppenheimer (2006), Appl. Cog. Psych. 20(2), 139-156, doi:10.1002/acp.1178.
  Abstract read. Needless complexity lowered judged author intelligence, via processing fluency.
  Any paper on how style affects perceived credibility (BOV; SET - *hypothesis*).

## 4. Corpus data available

- 2026-12-11. Provenance settled from the project's records: every shortened line was written by a
  language model under human-written rules, in three passes (39,650 lines; a 5,633-line repair
  pass; 5,446 lines). The repair pass followed one player's report of over-shortened, stilted
  dialogue: broken grammar, glued fragments, flattened voices, lost meaning. An anecdotal but real
  signal of where compression overshoots (BOV), and an example of a human counterparty's complaint
  correcting synthetic output after release (SET: redress as part of fair exchange - *hypothesis*).
- 2026-12-11. Measured dose-response (word counts exclude markup): the longer the original line,
  the deeper the cut - 1-5 words 34.5%, 6-10 36.0%, 11-20 49.0%, 21-40 64.5%, 41-80 72.1%, 81+
  75.9%. Cue lines 69.8%, answers 43.5%; voiced 69.0%, unvoiced 66.0%; base and four expansions
  65.2-66.6%. Overall 1,415,558 -> 476,575 words (66.3%). Script: BOV data/corpus_stats.py.

- 2026-12-11. A narrative-dialogue corpus (anonymised in BOV): 44,526 lines, 1,416,557 words
  shortened to 477,199 (66.3%) under written rules; per-line original and shortened text, speaker,
  line kind, conversation and preceding line. A matched original/shortened corpus suitable for
  reader experiments or for measuring meaning loss. Source: the Brevity project's export and cache.

## 5. Open questions and leads

- 2026-12-11. Does a rule-based shortening keep the idea units readers actually recall? Untested;
  BOV Chapter 7 designs the experiment. A blind line-comparison study would estimate the rate of
  meaning loss cheaply.
- 2026-12-12. **Lead to open next (SET):** the full text of Karpus et al. (2021) through Europe PMC
  (PMC8219775) or pure.mpg.de, and the Ishowo-Oloko et al. (2019) paper itself, since only its
  press release has been read (see Section 0, 2026-12-12). Also the Bakos et al. (2014) full text,
  for reading times.
- 2026-12-11. Unchecked leads: ~~Reder & Anderson, "Effects of spacing and embellishment on memory
  for the main points of a text" (elaboration question)~~; Sundararajan & Adesope (2020)
  seductive-details meta-analysis effect sizes; Rey (2012) seductive details d = 0.30 retention /
  0.48 transfer (secondary report only); ~~Tislar & Steelman (2021), reportedly no consistent
  seductive-detail harm (title only)~~.
  **Settled 2026-12-12:** the Reder & Anderson lead is the 1982 *Memory & Cognition* paper already
  read in full (Section 3, BOV pass 3), and Tislar & Steelman (2021) was read in full (Section 3,
  BOV pass 2).
  **Sundararajan & Adesope, update 2026-12-12 (Record located; secondary only):** Sundararajan,
  N., & Adesope, O. (2020). Keep it coherent: A meta-analysis of the seductive details effect.
  *Educational Psychology Review, 32*(3), 707-734. (The DOI 10.1007/s10648-020-09522-4 is from the
  WSU press coverage and has not been resolved.) Search summaries of the WSU press release and of
  Phys.org report 58 studies and more than 7,500 students. Learners who were given seductive
  details scored lower, and the effect was larger when the detail sat beside a relevant diagram,
  when it was static, and on paper rather than on screen. One secondary summary gives g = -0.33
  over 68 effects. That figure conflicts with the g = -0.41 reported through Tislar & Steelman, so
  **neither may be cited** until the results section has been read. No primary page was opened in
  this pass.
  **Rey (2012), update 2026-12-12 (still unchecked):** no abstract or publisher page was found, so
  the DOI is unknown. One secondary report (Instructional Science, 2023, doi page not opened)
  describes the effect as small to moderate across about 35 years of research, and says Rey found
  it stronger with limited study time than with unlimited time. Searching ScienceDirect
  (*Educational Research Review*) is the next step.
- 2026-12-11. Fuzzy-trace theory (Reyna & Brainerd, 1995): the claim that gist outlasts verbatim
  traces could not be verified from anything opened. Retry with Brainerd & Reyna (2002).
  **Update 2026-12-12 (Record located):** Brainerd, C. J., & Reyna, V. F. (2002). Fuzzy-trace
  theory and false memory. *Current Directions in Psychological Science*. (Volume, issue and pages
  are not confirmed; the journal listing at psychologicalscience.org was found but not opened.) The abstract snippet in the search results
  says only that the theory explains false memory through a few principles resting on one
  representational distinction, verbatim versus gist. It does not show that gist outlasts verbatim.
  For narratives, that claim already rests on Reyna et al. (2016, full text read, Section 3).
  Leave Brainerd & Reyna (2002) uncited until it has been opened.
