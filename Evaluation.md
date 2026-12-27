# ApplyCheck | Offline evaluation
27 December 2026

| Run | Passed | Rate | Evidence |
|---|---:|---:|---|
| Initial implementation | 25/30 | 83.3% | baseline.json |
| Same cases after fixes | 30/30 | 100% | results.json |
| New paraphrases after fixes | 9/12 | 75% | probes.json |

## Method
Each manually specified synthetic question passes only if the route matches its expected label and the answer contains a required text fragment. This measures routing and partial answer coverage. It cannot establish complete factual accuracy. The two 30-case runs reuse the same questions. The 12 additional probes were written after tuning and were not used for further changes. All tests concern one role.

## Three remaining failures
1. “Does the form close at five?” returned the form checklist. The deadline rule missed the verb “close”. This could cause a missed campus deadline. Detect closing-time variants before retrieval and explicitly report that the cutoff is unverified.
2. “Does the job specify a minimum GPA?” returned no match. The index contains CGPA only. Map GPA variants to academic criteria while preserving the distinction between a required field and a cutoff.
3. “Does Topmate allow WFH?” returned no match. The remote-work rule missed the acronym. Add WFH and test it alongside hybrid and take-home queries.

## Earlier fixes
Remote work queries collided with take-home interviews or role duties. Mixed email and form questions retrieved only the email instructions. Registration closing questions lacked an explicit uncertainty warning and “freshers” missed the graduate criteria. Targeted routing rules resolved those five cases in the original set.

Four additional scripted checks exercised search, checklist use, rejection of an unknown tool and the loop limit. These are control-flow tests using simulated model responses. No live language model, independent users, production data or end-to-end LLM accuracy were evaluated.
