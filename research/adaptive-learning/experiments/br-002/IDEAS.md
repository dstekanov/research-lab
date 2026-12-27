READY

## Candidate branches

**Recommend one exploratory child, subject to separate owner approval.** The [referee](REFEREE.md) sustained the paired sensitivity finding while leaving its mechanism and practical importance unresolved. The most useful next question is whether the excluded updates contain systematic corrective movements.

### 1. Do post-oddball updates preferentially reverse the preceding movement?

**Parent observation.** Excluding 1,319 updates increased the interaction by +0.053204 (95% CI [0.032308, 0.074101]). Approximately 96% of the change came from the oddball surprise slope. Under the restored fit, circular residual loss was 0.086171 on restored rows versus 0.049233 on other oddball rows. None of the 100 matched random deletions produced a shift as large as the observed one.

**Alternative mechanism.** Participants may move back toward their pre-oddball prediction after an unusual observation. Alternatively, the elevated residual loss could reflect greater undirected variability or a different distribution of prediction errors. The existing random-deletion controls cannot distinguish these explanations.

**Falsifying prediction.** If systematic correction contributes to the elevated loss, post-oddball movements should preferentially oppose the preceding movement beyond what comparable ordinary transitions predict. A nonpositive upper confidence limit for this directional excess would contradict the prediction.

**Cheap experiment.**

- Reproduce the frozen BR-002 baseline using the verified behavioral archive. Preserve block boundaries, circular angles and full-session predictors.
- Define a directional correction score as the negative product of the sines of the preceding and current signed updates. Positive values indicate opposing movements. Retain zero movements.
- Match post-oddball transitions to ordinary transitions within participant and oddball block on preceding movement magnitude, current signed prediction error, surprise and block position. Freeze matching tolerances, overlap requirements and handling of consecutive oddballs before computation.
- Calculate the matched score difference within each participant. Report the equally weighted mean difference, paired 95% interval, participant direction counts and matching coverage.
- As a disconfirming control, repeat the comparison one transition later, excluding intervening oddballs. A similarly strong delayed effect would weaken the immediate-correction interpretation. Insufficient overlap would leave the comparison inconclusive.

**Cost.** Estimated half an analyst day and up to 30 local CPU minutes using the existing archive and scientific Python environment. No new data collection or paid inference is proposed.

**Decision it could change.** A positive directional excess concentrated immediately after oddballs would justify investigating a separate recovery component in a future behavioral model. An adequately precise negative result would deprioritize that mechanism and favor investigating residual dispersion or predictor composition. Neither outcome would establish memory retrieval or identify a uniquely correct exclusion rule.

This proposal reuses the original 39 participants and is hypothesis-generating. Independent confirmation would require untouched data. The [BR-001 movement-initiation proposal](../br-001/IDEAS.md) remains a separate question and need not be duplicated here.

## What to stop

- **Stop extending the count-matched random-deletion series.** Its existing results weaken the simple sample-size explanation. Additional draws would refine conditional simulation uncertainty without resolving the behavioral mechanism.
- **Stop pursuing a decisive practical verdict by adjusting the margin.** The frozen interval crosses +0.07. Preserve the inconclusive verdict and report both estimates, A = 0.714766 and B = 0.661562, with paired uncertainty.
- **Stop treating restoration as a threat to the qualitative interaction.** Both context-specific slope directions survived restoration, and all 39 participants retained their interaction sign.
- **Keep the BR-001 numerical concern open.** The reproduced t(38) = 9.984590 differs from the published 9.9 beyond the frozen tolerance. Revisit it when original estimates or comparable MATLAB output become available.
- **Stop short of confirmation or policy claims.** The current evidence cannot establish a cognitive mechanism, independent replication or an agent memory policy.

The recommended disposition is to conclude BR-002 with the reporting requirement intact and retain the directional correction test as an optional child. No subsequent experiment is authorized by this recommendation.

Codex performed this ideas review using local shell utilities and Python standard-library SHA-256 checks. All 27 supplied context files matched the private input manifest. The [source manifest](../br-001/ARTIFACTS.md) preserves existing external provenance. No external retrieval, behavioral refitting or proposed experiment was performed. No additional model identifier or inference cost was available.
