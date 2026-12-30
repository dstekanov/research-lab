# Bounds, not forecasts

Read scenarios.json for parameters, costs.json for exact caps. Base settings apply except where varied.

|Change|Eligible n|Starts F|Difference radius|
|---|---:|---:|---:|
|Base|16825|173346|.01887|
|One pair or fully dependent copies|18282|188129|.01810|
|Eligibility .01|16825|1848917|.01887|
|Benign|3745|7705|.04000|
|Strict|55594|565141|.01038|
|Missing .016|insufficient H slack|—|—|
|Eligibility zero or unknown|no supported plan|—|—|

Manual example with ten pairs, two positive, one negative and seven ties gives mean .1, discordance .3, variance .29 (population divisor). Independently, .2×.9² + .1×1.1² + .7×.1² = .29. For base H the variance is .06 × .75 = .045. Divide (sqrt(2 log 20) + sqrt(19 × .045))² by .026² and round up. H sets the cap.

Base minimum requires up to 173346 histories, 346692 early copies and 201900 delayed probes, 5661288000 input and 1132257600 output tokens, 310494 reader hours. Expanded adds 173346 directive copies and replaces the delayed panel with 1144100 probes, totals 10123472000 input and 2024694400 output tokens, 589380.5 hours. At respective rates i,o per million tokens, r per hour, j per job and fixed preparation cost a, cost = (input i + output o)/1000000 + hours r + jobs j + a. No known empirical eligibility, discordance, copy dependence, achievable missingness, family supply, staff or monetary ceiling. Even conditional success is unsupported without them. A smaller design needs a new justification.
