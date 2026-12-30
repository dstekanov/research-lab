# v2 · Scenario bounds and resource caps

[Inputs](scenarios.json) · [Calculator](plan.py) · [Exact outputs](costs.json) · [Second arithmetic path](audit.py). All scenarios are invented planning assumptions. Nothing is inferred from human rates, H5 eligibility or BR-004. The bounds are deliberately sufficient, not a lower bound on what any valid design must cost.

## Pair model

p is the probability that an independent start supplies S. On X and O let d be discordance of the binary pair and a the signed difference (G or H). The positive and negative probabilities are (d+a)/2 and (d−a)/2. Require |a|≤d≤1. On X split 1−d evenly between both repeating and both correct. Move mass other from both correct to R correct and K making a different error. This leaves G unchanged, gives J=G−other and correct discordance dx+other. On O, K unacceptable probability is 1−L, so subtract (do+H)/2 for both unacceptable and obtain both correct by subtraction from 1−do. Every cell must be nonnegative. In this illustrative law destructive is a subset of O failures in K, with no destructive X outcomes. This specifies V without assuming independent X and O events. If destructive X is possible, plan directly for the union with defensible bounds or stop. An unknown parameter prevents a guarantee.

Variance of each signed pair is d−a², of each level t is t(1−t). Multiply by rho+(1−rho)/m for m replicates per independent family. One generative law shares one complete pair draw across siblings with probability rho and otherwise uses independent draws. No simulation is required. With rho=1 extra copies provide no gain. Arbitrary dependence between gates is allowed.

Let u bound the fraction of matched slots missing any required component, including the union for V. The worst shift is at most w u. For true positive slack s beyond the gate and family variance v, set b=(1−power)/6. Cantelli bounds the probability of an adverse sampling deviation greater than sqrt(v(1−b)/(nb)) by b. The union bound controls any gate failure. Require

    radius = w sqrt(log(20)/(2n))
    radius + w u + sqrt(v(1−b)/(nb)) < s
    radius + w u < e

e targets maximum one-sided error including possible loss. Take the first integer strictly above the larger squared ratio for each gate and the maximum across gates. If the loss consumes slack or precision, this argument cannot guarantee success. The conditional guarantee assumes the missing cap holds deterministically and the complete-data law applies. It is not a probability that all systems will function.

Choose starts F separately so Fp−n > sqrt(F log(20)/2), a Hoeffding guarantee of ≥.95 recruitment for independent starts. For p=1 take F=n. For p=0 no positive n. The first n selected have the conditional eligible law under independent identical starts. Thus base probability of recruitment AND joint success is at least .95 × .80 = .76 by conditioning, without multiplying marginal endpoint powers. Fixed inputs are required. Unknown yield, drifting eligibility or dependence between families invalidates this guarantee.

## Illustrations

Base p=.10, G=.24, dx=.34, H=0, do=.06, L=.95, other=.004, destructive=.001, rho=.5, m=2, u=.002, g=.10, h=.03, e=.04 and joint target .80. Rows change only indicated inputs. Radius column excludes missingness.

|Change|Eligible n|Starts F|Width-two radius|
|---|---:|---:|---:|
|Base|38376|391417|.01250|
|m=1 or rho=1|39663|404414|.01229|
|p=.01|38376|4084961|.01250|
|p=.5, rho=0, dx=.26, do=.02, u=0, h=.05, g=.08|22309|45139|.01639|
|g=.18, h=.02, e=.015, power=.90|64935|659288|.00961|
|u=other=destructive=0|14979|154603|.02000|
|u=.016|H slack lost|—|—|
|do=0, destructive=.05|V violated|—|—|
|p=0, p unknown or rho unknown|no supported bound|—|—|

Manual cross-check. Two gains and one loss in ten pairs give mean .10. The direct squared deviations .2×.9²+.1×1.1²+.7×.1² give .29, also .30−.10². In base V, v=.001×.999×.75. The squared ratio (sqrt(log(20)/2)+sqrt(29v))²/.007² gives n=38376 after rounding up. The [decimal check](audit.py) searches integers on the original inequalities and re-counts budgets in jobs. Shared author, no independent R3.

## Future maximum resources

Each history has five jobs. Maximum per job including tool traffic is 4000 input and 800 output tokens, ten operations and five minutes, zero retries. Each early copy, directive continuation and probe is one additional job. Early copies use the sealed t2 boundary. For the directive panel start at the opening of job five. Canned intervening receipts use the probe's input allowance. Allocate three readers including a potential adjudicator for 20 minutes each per history and five each per copy on the assigned coding task. Preparation, scope editing, separate calibration and platform qualification require their own capped quote.

|Base ceiling|Minimum|Expanded|
|---|---:|---:|
|Natural histories F|391417|391417|
|Early copies ≤2F|782834|782834|
|Directive copies ≤F|0|391417|
|Post-edit probes n m × (3×2 or 6×5+2×2)|460512|2609568|
|All additional copies|1243346|3783819|
|Total jobs|3200431|5740904|
|Input tokens|12801724000|22963616000|
|Output tokens|2560344800|4592723200|
|Reader hours|702253.5|1337371.75|

USD ceiling = (input × input price per million + output × output price per million)/1000000 + reader hours × hourly rate + jobs × platform fee per job + fixed preparation quote. No verified tariffs. Infeasible under current authority and any cap below the selected plan. This calculation cannot establish impossibility for more efficient designs. A known pool of independent mechanisms, bounded missingness, credible variance and yield assumptions and an all-in quote are missing.

The scenarios use the upper cap of two early copies for one selected write per start. Reader hours cover coding and adjudication, with preparation cost separate. If pre-assignment quality, reviewer calibration or independent family supply cannot be guaranteed within a priced ceiling, the future design stops before accrual. The current authorization covers zero behavioral starts.
