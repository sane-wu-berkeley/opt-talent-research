# Production extrapolation

Independent reconstruction. Same supply response under both scores. Naive uses the local no-fee derivative times the expected Nash share of the two fees, disregarding liquidity and hold-up. Duration-equivalent initial fee is E[ΔS(29→36)] / expected nonrefunded share, in 2024 $k. Restoration threshold = 14660/38271.

| Regime        | Naive enrollment %   | Full enrollment %   | Duration-equivalent fee ($k)   | Nash value cost ($k)   | Top share   | Restores 2014 share   |
|:--------------|:---------------------|:--------------------|:-------------------------------|:-----------------------|:------------|:----------------------|
| low_friction  | -2.1357              | -10.1178            | 324.9446                       | 44.9651                | 0.3511      | False                 |
| baseline      | -2.8213              | -22.8702            | 244.1612                       | 44.6105                | 0.3593      | False                 |
| high_friction | -6.7868              | -37.2445            | 88.6255                        | 39.6591                | 0.3657      | False                 |
