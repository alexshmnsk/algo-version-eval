# Design decisions

## Question
Is v2 better than v1? Under what conditions?
## Unit of observation and clusters
Unit of observation is a check point. Clusters are represented by missions that include check points.
## Sample size
Each mission will include an unequal number of check points. Numerically, we should have 150 missions, each of which will include 5-30 check points. On average, each mission contains 17.5 check points, totaling to ~ 2600 points. Since we have two algorithms, the total number of rows will make ~ 5200. Note: unequal number is more realistic as in real-life scenarios, a larger terrain requires more check points.
## Conditions (variables and levels)
Terrain (forest, meadow, steppe); Altitude (300-1000 m), typical for fixed-wing drones; Lighting (bright, medium, dim). These conditions will vary across missions. Within each mission drone altitude will be fixed. Lighting refers to natural lighting and given that drone flight lasts 15-20 minutes it won't vary within missions.
## How conditions affect error
All effects are multiplicative on positional error (additive on the log scale); see the data-generating process for details.
- Altitude: error is proportional to flight altitude (elasticity = 1).
- Terrain (relative to steppe): meadow ×1.07, forest ×1.25.
- Lighting (relative to bright): medium ×1.10, dim ×1.17.
## True effect of v2 (overall and where it differs)
The v2 algorithm was adjusted specifically to provide smaller positional error for forest terrain. If terrain is not forest we expect a 5% increase (v2/v1 = 1.05). In forest, the effect should equal to 25% reduction, making the net effect 1.05*0.75 ~ 0.79, a 21% decrease.
## Source of within-mission correlation
Check points within a mission share flight-level conditions such as wind, turbulence, camera calibration and GNSS quality (mission random effect u_m). This makes positional errors of the same mission correlated. However, u_m (and the point random effect e_p) affect both versions equally and cancel out in the paired difference v2 − v1. Within-mission correlation of the paired differences comes from w_m: the advantage of v2 varies slightly across missions. With σ_w = 0.05 and σ_ε = 0.10, the intraclass correlation of the differences is about 0.11; with ~17 points per mission, default standard errors would understate uncertainty by a factor of about 1.7, so we cluster standard errors by mission. 
## Decision rule
The minimum improvement of new algorithm is a 10% reduction in positional error when terrain is forest. v2 should be employed only if lower bound of the 95% confidence interval for this reduction is at least 10%. We choose this threshold because smaller gains do not justify the cost of validating and implementation of the new algorithm (v2). Similar to case with cancer testing, the price of a mistake is very high, if we implement v2, which in fact gives false positive, the end users receive product that appears to have lower positional error while in fact it does not, causing a higher number of casualties. By contrast, a false negative implies that we are going to miss a real improvement and stick to a less efficient v1 version - a less harmful decision.
## Data-generating process
Positional errors (dependent variable) are generated as follows:
```
log(err) = β0 + β_alt·log(altitude_m/300)
         + β_forest·forest + β_meadow·meadow
         + β_medium·medium + β_dim·dim
         + u_m + e_p
         + (τ + τ_forest·forest + w_m)·v2
         + ε
```
where 
- β0 - is a constant, log of positional error v1 in basic conditions (steppe, bright, 300 m) for 'average mission and point'; has the value of log(0.13);
- β_alt - effect of log altitude (elasticity = 1); altitude varies across missions;
- β_forest - effect of forest terrain relative to steppe; terrain varies across missions; has the value of log(1.25);
- β_meadow - effect of meadow terrain relative to steppe; terrain varies across missions; has the value of log(1.07);
- β_medium - effect of medium lighting relative to bright; lighting varies across missions; has the value of log(1.10);
- β_dim - effect of dim lighting relative to bright; lighting varies across missions; has the value of log(1.17);
- u_m - unobserved factors (e.g., wind speed), varies at mission level, not available to the analysis; normal distribution with 0 mean and standard deviation σ_u = 0.25, i.e. u_m ~ N(0, σ_u²); 
- e_p - point unobserved factors (e.g., micro-location: near trees, on a slope), varies at point level, not available to the analysis; normal distribution with 0 mean and standard deviation σ_e = 0.30, i.e. e_p ~ N(0, σ_e²);
- τ - effect of v2 outside forest, log(1.05);
- τ_forest - additional v2 effect in forest, log(0.75);
- w_m - mission-specific deviation of the v2 effect (mean = 0), varies at mission level, not available to the analysis; normal distribution with 0 mean and standard deviation σ_w = 0.05, i.e. w_m ~ N(0, σ_w²);
- v2 - dummy variable for 2nd version of algorithm, value 1 means that v2 is active and 0 otherwise;
- ε - version random noise, varies at version-point level; normal distribution with 0 mean and standard deviation σ_ε = 0.10, i.e. ε ~ N(0, σ_ε²);
