CONCERN

## Rulings and evidence

**Audit concern sustained.** As Codex referee, I used local Python to check the aggregate arithmetic in `results.json` and `audit.json` against the frozen plan. The interaction mean (0.71476616) and SEM (0.07158693) each pass. Their unrounded ratio gives t(38) = 9.984590. The gap from 9.9 is 0.084590, exceeding 0.05. Agreement of the rounded p value cannot override this criterion.

The strongest support comes from the independent SLSQP refit. Both implementations retained 17,089 updates from 39 participants. Absolute differences in mean and SEM were below 10⁻⁹ and the t difference was 1.07 × 10⁻⁷. All pass the separate verification limits.

**Assessment sustained within scope.** Its READY describes a completed review with directional agreement and partial numerical agreement. The absence of an independent refit applies to its packet, as confirmed by the private assessment input manifest. The audit supplies independent verification for the primary contrast alone. Neither reviewer confused computational agreement with replication in new participants.

## Unresolved issues

**Cause unresolved.** Truncation matches all six misses, including the context mean and SEM and the uncertainty, hit, changepoint and interaction t statistics. It also converts the error t of 14.3658 to 14.3, contradicting 14.4. Both implementations share angle conventions and preprocessing assumptions. Without original MATLAB estimates, a shared implementation difference remains the strongest threat to numerical fidelity.

## Surviving claim

In the original sample, surprise increased the signed error slope for changepoints and decreased it for oddballs. Nominal 95% intervals were [0.284, 0.485] and [−0.431, −0.229], respectively. The interaction interval was [0.570, 0.860]. Fixed hazard preserved the contrast (t = 9.99019). Full-session centering and label-based exclusions limit this result to retrospective measurement. It establishes neither prospective accuracy nor an agent memory policy.
