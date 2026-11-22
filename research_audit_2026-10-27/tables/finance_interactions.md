# Finance interactions

Independent reconstruction. Coefficient on 2008-eligible × one within-sector SD of baseline characteristic in the school-cell change. School and broad-field effects in changes. Controls have no eligibility through 2016. Capacity = asinh(endowment / expenses). Tuition dependence = tuition / total revenue.

| window   | dimension          | outcome   |   estimate |   se_two_way |   se_cip |   lower |   upper |   cells |   fields |   schools |
|:---------|:-------------------|:----------|-----------:|-------------:|---------:|--------:|--------:|--------:|---------:|----------:|
| post     | capacity           | anr       |     0.0079 |       0.0139 |   0.0117 | -0.0193 |  0.0351 |   22075 |      813 |      1321 |
| post     | capacity           | aother    |     0.0147 |       0.0129 |   0.0114 | -0.0106 |  0.0399 |   22075 |      813 |      1321 |
| post     | capacity           | gap       |    -0.0068 |       0.0135 |   0.0135 | -0.0334 |  0.0198 |   22075 |      813 |      1321 |
| post     | tuition_dependence | anr       |     0.0263 |       0.0185 |   0.0163 | -0.0099 |  0.0626 |   23132 |      821 |      1526 |
| post     | tuition_dependence | aother    |    -0.0052 |       0.0172 |   0.0150 | -0.0389 |  0.0286 |   23132 |      821 |      1526 |
| post     | tuition_dependence | gap       |     0.0315 |       0.0211 |   0.0192 | -0.0100 |  0.0730 |   23132 |      821 |      1526 |
| post     | pre_stem           | anr       |     0.0247 |       0.0157 |   0.0153 | -0.0062 |  0.0555 |   23135 |      821 |      1528 |
| post     | pre_stem           | aother    |     0.0177 |       0.0172 |   0.0147 | -0.0161 |  0.0516 |   23135 |      821 |      1528 |
| post     | pre_stem           | gap       |     0.0069 |       0.0169 |   0.0148 | -0.0262 |  0.0400 |   23135 |      821 |      1528 |
| placebo  | capacity           | anr       |     0.0005 |       0.0108 |   0.0100 | -0.0207 |  0.0217 |   23043 |      823 |      1355 |
| placebo  | capacity           | aother    |    -0.0086 |       0.0103 |   0.0101 | -0.0289 |  0.0117 |   23043 |      823 |      1355 |
| placebo  | capacity           | gap       |     0.0091 |       0.0144 |   0.0135 | -0.0192 |  0.0374 |   23043 |      823 |      1355 |
| placebo  | tuition_dependence | anr       |    -0.0023 |       0.0118 |   0.0095 | -0.0255 |  0.0208 |   24402 |      830 |      1614 |
| placebo  | tuition_dependence | aother    |     0.0162 |       0.0136 |   0.0133 | -0.0105 |  0.0429 |   24402 |      830 |      1614 |
| placebo  | tuition_dependence | gap       |    -0.0185 |       0.0162 |   0.0147 | -0.0503 |  0.0133 |   24402 |      830 |      1614 |
| placebo  | pre_stem           | anr       |     0.0335 |       0.0124 |   0.0118 |  0.0091 |  0.0578 |   24415 |      830 |      1616 |
| placebo  | pre_stem           | aother    |    -0.0137 |       0.0088 |   0.0094 | -0.0309 |  0.0035 |   24415 |      830 |      1616 |
| placebo  | pre_stem           | gap       |     0.0471 |       0.0141 |   0.0131 |  0.0194 |  0.0748 |   24415 |      830 |      1616 |
