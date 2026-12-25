# When should an agent revise a belief?

The eventual decision is whether persistent memory should update a general rule, preserve a local exception or request more observations. Separate human behavioral evidence, computational baselines and model experiments.

## First independent thread

Reproduce the context-dependent behavioral response to surprise in Figure 2 of Nassar, Bruckner and Frank (2019), from the authors' behavioral data. Start by identifying the exact panel, estimand and original analysis code. No EEG. A successful reproduction is a check on the measurement pipeline. It cannot establish that AI reasons like humans.

- Article https://elifesciences.org/articles/46975
- Behavioral archive cannonBehavData_forDryad.zip at https://doi.org/10.5061/dryad.570pf8n
- Analysis https://github.com/learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019

Verify the circular coordinate convention, trial boundaries, exclusions, binning and participant-level uncertainty from primary sources. Distinguish a signed update slope from an average of ratios. In the oddball condition the target drifts. Exclude any future observations or latent labels from predictors. If the required archive or original scripts are inaccessible, record which item is missing. Do not substitute generated trials.

## Unscheduled ideas, conditional on evidence

- Compare a fixed-rate learner with an adaptive predictor on matched streams. Test whether contextual knowledge improves one-step prediction and where it fails. Include a simple statistical baseline.
- Test persistent memory in a separate task with rare exceptions, regime changes and reversals. Score false revisions and delay to adoption jointly. Keep samples for confirmation untouched. A new context may legitimately require a new rule.
- Check nearby work before novelty claims, including STALE https://arxiv.org/abs/2605.06527 and Scope Before You Persist https://arxiv.org/abs/2609.29144. These are search leads, not verified replications.
