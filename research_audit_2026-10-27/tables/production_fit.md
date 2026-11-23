# Production fit

Independent reconstruction. No 2016 duration coefficient enters the fit. H=12 demand normalized to 0.50; historical supply group weights 2014. Prediction is a change in log modeled awards; measured outcome is a field-level change in asinh completions. CI membership is a descriptive check.

| Regime        | Calibration   | Target   | Logit scale   | Intercept   | Fitted   | 2016 held out   | Difference   | In CI   |
|:--------------|:--------------|:---------|:--------------|:------------|:---------|:----------------|:-------------|:--------|
| low_friction  | MA            | 0.1913   | 494.6728      | 270.0365    | 0.1913   | 0.0672          | 0.0080       | True    |
| low_friction  | Total degrees | 0.1667   | 592.7954      | 270.0762    | 0.1667   | 0.0633          | 0.0041       | True    |
| baseline      | MA            | 0.1913   | 368.4878      | 203.3140    | 0.1913   | 0.0666          | 0.0074       | True    |
| baseline      | Total degrees | 0.1667   | 442.6631      | 203.3596    | 0.1667   | 0.0628          | 0.0036       | True    |
| high_friction | MA            | 0.1913   | 132.3792      | 75.4957     | 0.1913   | 0.0650          | 0.0058       | True    |
| high_friction | Total degrees | 0.1667   | 160.1382      | 75.5337     | 0.1667   | 0.0616          | 0.0024       | True    |
