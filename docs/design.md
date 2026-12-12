# Design decisions

## Question
Is v2 better than v1? Under what conditions?
## Unit of observation and clusters
Unit of observation is a check point. Clusters are represented by missions that include check points.
## Sample size
Each mission will include an unequal number of check points. Numerically, we should have 150 missions, each of which will include 5-30 check points. Note: unequal number is more realistic as in real-life scenarios, a larger terrain requires more check points.
## Conditions (variables and levels)
Terrain (forest, meadow, steppe); Altitude (300-1000 m), typical for fixed-wing drones; Lighting (bright, medium, dim). These conditions will vary across missions. Within each mission drone altitude will be fixed. Lighting refers to natural lighting and given that drone flight lasts 15-20 minutes it won't vary within missions.
## How conditions affect error
The higher the altitude the larger the positional error is. Poor lighting prevents accurate image capturing. Terrain complexity makes positional error large: forest > meadow > steppe. 
## True effect of v2 (overall and where it differs)
The basic effect can be negative since model includes other terrains for which positional error can be lower, so we expect +5%. The v2 algorithm was adjusted specifically to provide smaller positional error for forest terrain. If terrain is not forest we expect 5% (v2/v1 = 1.05). In forest, the effect should equal to 25% reduction, making the net effect 1.05*0.75 ~ 0.79, a 21% decrease.
## Source of within-mission correlation
Within mission correlation originates due to unobserved factors such as wind, turbulence, camera calibration, GNSS positional error. 
## Decision rule
The minimum improvement of new algorithm is a 10% reduction in positional error when terrain is forest. v2 should be employed only if lower bound of the 95% confidence interval for this reduction is at least 10%. We choose this threshold because smaller gains do not justify the cost of validating and implementation of the new algorithm (v2). Similar to case with cancer testing, the price of a mistake is very high, if we implement v2, which in fact gives false positive, the end users receive product that appears to have lower positional error while in fact it does not, causing a higher number of casualties. By contrast, a false negative implies that we are going to miss a real improvement and stick to a less efficient v1 version - a less harmful decision.  