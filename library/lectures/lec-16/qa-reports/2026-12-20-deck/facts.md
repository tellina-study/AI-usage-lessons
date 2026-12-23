# Fact check: Lec 16 deck draft

**Verdict: REVISE before Gate B.** The listed figures mostly match `plan-final-90min.md`, but several visible claims omit denominators or qualify the statistic too weakly. This review only compares to the approved plan/chapter; it is not an external source audit.

## Checks

- **Slides s06–s08 (1005; 421 + 584; outcome counts; 377/1005 and 377/733):** consistent with plan. s08 says “partial” in English; use the corpus label or translate consistently (“частичные результаты”). Add denominator/definition directly to the visual, not only notes.
- **s09 (uncertainty B values 61.4%, 71.8%, 44.1%, 18.8%):** values match the plan/chapter. The current slide has no numerators or denominators despite the plan’s explicit instruction to show `n`; add fractions and state verified, binary outcomes only.
- **s12 (AEGIS “Более 93% целей отвечали…”):** materially incomplete. Approved wording says >93% of selected targets matched a predefined profile, contrasted with ~24% blind baseline; no same-material geologist comparison. Add “выбранных” and “заранее заданному профилю”; do not imply scientific discoveries or quality of discoveries.
- **s13 (CNET):** $300 income and $10,300 account balance are correct per plan. Clarify that the article incorrectly called the balance “income”; avoid suggesting that this one error establishes the overall program outcome (the draft title already gives this boundary).
- **s14 (human gate 167/180 = 92.8%; 31/134 = 23.1%):** arithmetic and numbers match plan. Add verified subset, exclude partial/undetermined and inapplicable/unclear gate statuses, and label as association, not causal effect. “Есть рубеж” must mean a gate before action.
- **s16:** figures match the approved plan. Say “снимков, отнесённых алгоритмом к норме”; the 290 were found in this group by subsequent expert re-reading. The slide’s compressed phrasing should not imply all 575,549 were normal or that every miss was clinically consequential.
- **s19 (feedback delay):** figures match plan. Add `B`, verified, numerator/denominator and binary-outcome definition. “Поздний результат заметно меняет агрегированную долю успеха” is acceptable only if not read as causal; use “в этой подборке”.
- **s20 (blast radius):** figures match plan. Add fractions `155/187`, `64/140`, `29/112`, `5/22`, verified and binary outcome scope. Wording says “связан” and note says non-causal, appropriate.
- **s23 Cruise:** dates match plan. Distinguish the 2023 incident from 2024 program closure; the incident is an illustrative mechanism, not sole explanation of closure. Current slide does this.
- **s24 year slices:** `2018 10/16`, `2023 36/79`, `2026 47/74` match plan. Add verified and label 2026 incomplete; do not draw a trend line. Deck currently marks 2026* but doesn’t explain asterisk.
- **s26:** Tata uptake 60→85% and IMO scores 28/42→35/42 match plan. METR phrase “пересмотрил уверенность” is too vague: plan specifies 16 experienced developers, 246 tasks, expected -24% time, observed +19% time, and the 2026 methods note leaves the estimate uncertain. Include a compact figure or say explicitly that the magnitude is uncertain after methodological reassessment.
- **s27:** FlyWire and IMO 2025 are post-cut additions; ExoMiner is a candidate for clarification. Correctly says they do not enter the old denominator.

## Structural metadata risks

- Every slide is currently assigned `duration_min: 3`, totaling 90 minutes mechanically. That does not match the approved minute-by-minute plan (some parts 2, 5, 7, 10 minutes), so the deck schedule must be mapped to plan sections before presentation review.
- Slide sources/citations are absent from frontmatter. Add reliable source URLs/citation identifiers to factual case and statistic slides, consistent with the course deck contract.
- Several titles state interpretations while the visible slide has only a brief label or a statistic; preserve the evidence and denominator on-screen so claims can be checked in the room.

## Recheck after denominator/timing edits

**Updated verdict: REVISE.** Most targeted denominator and timing fixes are present, and all 30 `duration_min` values sum to the declared 90 minutes. But the newer source files introduce substantive mismatches:

- **s19 is mislabeled and carries the wrong content.** Its title is about proxy bias in healthcare, but the visible table is the blast-radius data (155/187, 64/140, 29/112, 5/22), duplicated from s20. The approved plan assigns the proxy-bias case to minutes 48–58 and radius to 58–65. Replace s19 with the healthcare proxy case; keep radius in s20.
- **s09 title drift:** metadata title says “Неопределённость не образует…” while deck.yaml assertion and original slide index say “Сложность задачи…”. Data are explicitly the uncertainty axis. Align all titles and plan references to uncertainty.
- **s07’s visible table needs recheck:** search excerpt confirms 377/1005 = 37.5%, but inspect that it also shows 377/733 = 51.4% and defines the binary-outcome denominator. If missing, restore it.
- **s12 improved:** denominator wording now says selected targets and target profile. Keep the explicit boundary that this is not a count of scientific discoveries and not a same-material geologist comparison.
- **s14, s18, s20, s24:** now include fractions and better scope notes. Maintain `verified`, B definition and excluded outcomes on the visible chart (s14 should additionally say gate before action and that group difference is not causal).
- **Timing:** sum is exactly 90, fixing the prior equal-three-minute issue. However, the current s19/s20 ordering contradicts the approved plan. The section totals should be mapped to plan slots (cross-check all 30 rows, not just the sum).
- **s25/26:** now better distinguish measures and give METR details. Ensure the actual 2025 observed “19% more time” remains visible in s26 as currently indexed; s25 overview can stay compact.

No numerical arithmetic errors found in the cited category fractions on s09, s14, s18, s20 or s24. The clear blocker is the healthcare proxy slide replacement/ordering, with the s09 title inconsistency and checks above also required before Gate B.

## Final targeted recheck

**s19 medical proxy fix: numerically consistent with the approved plan.** 4.8 vs 3.8 chronic conditions implies +26.3% relative difference (1.0/3.8). The observed 17.7% selection share and hypothetical 46.5% counterfactual calculation are labeled separately in notes; the slide says 46.5% is a calculation. The title and proxy framing are aligned with the case. Keep “при одинаковом балле риска” and distinguish observed from hypothetical as now done.

**s09 fix: aligned.** Metadata and visible title both name uncertainty, matching the categories shown and the speaker notes. The fractions and percentages agree (81/132=61.4%, 135/188=71.8%, 45/102=44.1%, 3/16=18.75% rounded to 18.8%).

**s07 check: passes.** Both 377/1005=37.5% and 377/733=51.4% are visible; 272 remaining cases are described as partial/uncertain rather than changes in system performance.

Targeted prior blockers are resolved. No further fact correction is required on these three slides. Full-deck Gate B status still depends on the independent methodology, rendered readability and deck acceptance reviews; this report is a textual fact check, not visual acceptance.
