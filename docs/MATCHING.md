# Career match score

The recommendation logic is implemented in `data_processing/matching_engine.py`.

For each occupation, the matcher considers the occupation's skill rows. In quick-profile mode it scores only skills the person rated (`assessed_only=true`). A rating from 1 through 5 is linearly converted to the O*NET level scale from 0 through 7:

```text
onet_level = (rating - 1) × (7 / 4)
```

For every included skill with positive importance and a positive required level, the skill coverage is `min(person_level, required_level) / required_level`. The base score is the importance-weighted average of those coverage values, multiplied by 100 and rounded to two decimal places. Skills where the person is below the requirement appear as gaps. Gap priority is `(required_level - person_level) × importance`; gaps are sorted from highest priority to lowest.

When semantic matching is disabled (the default), the matcher adds a small RIASEC interest bonus for overlaps between the person's interest codes and an occupation's top three codes. The bonus uses the configured per-match value and cap. The final score is `min(100, base_score + riasec_bonus)`, rounded to two decimals.

When optional SBERT semantic reranking is enabled, the top skill-scoring candidate roles are compared with a short text profile built from skill ratings, RIASEC interests, assessment preferences, and selected education/experience/goals. The semantic similarity is the cosine similarity of normalized Sentence-BERT embeddings, clipped to 0–1 and displayed as 0–100. The hybrid formula is `min(100, 0.80 × base_score + 0.20 × semantic_score + riasec_bonus)`. These 80/20 blend weights are this project's design choice; they are not claimed as Sankalp's exact formula. Only the bounded candidate pool is semantically reranked; scores outside the pool retain the fallback score. If the optional package or model cannot load, matching falls back to the deterministic skill/RIASEC formula.

For authenticated assessment requests, an epsilon-greedy policy can choose among the skill/RIASEC baseline, semantic hybrid (only when SBERT is configured), and an interest-weighted variant. Each user's helpful/not-for-me response updates that user's reward counts in `career_tool_records`; it does not change the O*NET source data. The policy is a small feedback-driven bandit adaptation inspired by Sankalp's feedback-fusion idea, not a reproduction of its reported reinforcement-learning model. Guests continue to use the deterministic baseline.

The score is a profile similarity measure based on the local O*NET data. It is not a probability of being hired, job performance, or career success. Ratings are self-reported, and the result depends on which skills were assessed.

The API result includes `base_score`, nullable `semantic_score`, `score_method`, `ranking_strategy`, `riasec_bonus`, `skills_assessed`, `skills_total`, `strong_skills`, and `skill_gaps`; the frontend displays these returned values without recalculating the formula. Configure the optional feature with `INSTALL_SEMANTIC_MATCHER=true` and `CAREER_SEMANTIC_ENABLED=true`; the Docker image then contains Sentence Transformers, and the model downloads on the first matching request into the persistent Hugging Face cache volume. Until enabled, the policy excludes the SBERT arm.

## Sankalp-related components in this project

- **Sentence-BERT:** optional semantic reranker described above; disabled by default and dependent on downloading the model.
- **VADER:** English Latin-script tone signal for mentor and interview feedback. It can produce a supportive coaching note, but never changes an interview score or career match. Other scripts return `not_analyzed`.
- **Knowledge graph:** an in-memory graph inferred from local O*NET occupation-skill and RIASEC overlaps. It surfaces nearby roles and shared signals; it is not Sankalp's external knowledge graph.
- **Feedback fusion:** per-account epsilon-greedy policy uses role-feedback counts to select a ranking strategy. It is a transparent adaptation, not the paper's full RL algorithm or validation study.
- **Voice:** mentor speech input and output use browser Web Speech APIs with English, Hindi, and Kannada language choices when the browser supports them. This is not Google Cloud Speech or a Vosk offline engine; text input remains available.
- **Job trends:** this project retains configurable Jooble/Adzuna and public fallback sources. No Naukri API integration or credentials are present, so no Naukri connection is claimed.
- **Multi-agent:** the project has separate recommendation, sentiment, graph, matching, and job-search services, but does not implement independent autonomous agents communicating as Sankalp describes.
- **Research results:** Sankalp's reported accuracy/satisfaction figures belong to its own dataset and experiments. They are not project results and are not reproduced here.
