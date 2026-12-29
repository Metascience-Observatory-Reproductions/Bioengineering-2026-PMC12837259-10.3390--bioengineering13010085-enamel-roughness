# Reproducing data in "Integrated Characterization by EDS and Roughness as a Diagnostic Tool for Dental Enamel Degradation: An In Vitro Study" with a random number generator

**Summary**

- 595 of the 600 per-tooth surface roughness values (Ra, µm) in supplementary Tables S4 (sapphire brackets) and S5 (metallic brackets) equal the output of NumPy's legacy generator with seed 42: six consecutive calls `np.random.uniform(low, high, 100)`, one per bracket group and stage, each value rounded to 3 decimals and printed with 2.
- The tables' "difference between the experimental value and the calculated value" column equals the 3-decimal generated Ra minus the table's own predicted value in all 595 rows. The table therefore holds the 3-decimal numbers, and the 2-decimal Ra column shows them rounded.
- The paper presents the values as roughness measurements of 100 teeth per group at three stages. They are the data behind Figure 10 and the regression in Section 3.4 (R² = 0.995 and 0.9823, which the tables reproduce). The data availability statement points to the Supplementary Materials for the raw data. We found no statement that the values were simulated.
- Row 5 of every group and stage equals the Ra of the representative tooth given in the Figure 8 and Figure 9 captions (1.40, 3.55, 2.11, 1.35, 2.49, 1.73 µm). In five of the six blocks that value differs from the generated draw. In the sixth (sapphire stage 3), the draw itself rounds to the caption's 2.11.
- Every group fills a flat band whose edges are the uniform bounds (for example sapphire stage 2: minimum 3.50, maximum 3.75).

**Paper.** Licsăndroiu C. B., Țuculină M. J., Mărășescu P. C., Mărășescu F. I., Miriţoiu C. M., Olaru Gheorghe R. I., Dimitriu B., Bezna M. C., Licsăndroiu E. V., Stan M., Bacanu C.-M., Dascălu I. T. "Integrated Characterization by EDS and Roughness as a Diagnostic Tool for Dental Enamel Degradation: An In Vitro Study." *Bioengineering* 2026; 13(1): 85.
[doi:10.3390/bioengineering13010085](https://doi.org/10.3390/bioengineering13010085) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12837259).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The supplementary file is linked from the article page ([doi:10.3390/bioengineering13010085](https://doi.org/10.3390/bioengineering13010085), "Supplementary Materials", https://www.mdpi.com/article/10.3390/bioengineering13010085/s1). On Europe PMC it is the archive `bioengineering-13-00085-s001.zip`, which holds `bioengineering-4024428-supplementary.pdf`. In that PDF, Table S4 (sapphire brackets) runs over pages 2–9 and Table S5 (metallic brackets) over pages 9–16. Each table has 300 rows with five columns: `Ratio Ca/P`, `Ra [μm]`, `Phase Ψ` (rows 1–100 are Ψ = 1, rows 101–200 Ψ = 2, rows 201–300 Ψ = 3), the predicted value ("The value predicted by the polynomial function") and the difference ("The difference between the experimental value and the calculated value"); these two column headers are quoted from the supplementary PDF. `roughness_tables_S4_S5.csv` in this repository is a transcription of both tables, every row and column, in the printed order.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Bioengineering-2026-PMC12837259-10.3390--bioengineering13010085-enamel-roughness.git
   cd Bioengineering-2026-PMC12837259-10.3390--bioengineering13010085-enamel-roughness
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   NumPy legacy RandomState, np.random.seed(42); 6 x np.random.uniform(low, high, 100)
     Table S4 sapphire stage 1: draws 0-99, uniform(1.3, 1.6); Ra 99 of 99 claimed rows reproduced
     Table S5 metallic stage 1: draws 100-199, uniform(1.3, 1.6); Ra 99 of 99 claimed rows reproduced
     Table S4 sapphire stage 2: draws 200-299, uniform(3.5, 3.75); Ra 99 of 99 claimed rows reproduced
     Table S5 metallic stage 2: draws 300-399, uniform(2.45, 2.6); Ra 99 of 99 claimed rows reproduced
     Table S4 sapphire stage 3: draws 400-499, uniform(2.07, 2.2); Ra 100 of 100 claimed rows reproduced
     Table S5 metallic stage 3: draws 500-599, uniform(1.7, 1.9); Ra 99 of 99 claimed rows reproduced
   Not claimed (row 5, value differs from the draw): S4 stage 1 row 5: published 1.40, generated 1.347; S5 stage 1 row 5: published 1.35, generated 1.572; S4 stage 2 row 5: published 3.55, generated 3.652; S5 stage 2 row 5: published 2.49, generated 2.559; S5 stage 3 row 5: published 1.73, generated 1.837
   'difference' column = 3-decimal Ra - predicted: 595 of 595 claimed rows within the printed precision
   Claimed Ra cells that match only via the 3-decimal step (rounding the draw straight to 2 decimals gives another last digit): 15
   Largest |published - generated| over claimed Ra cells: 0.0055
   595 of 595 claimed Ra values reproduced (Tables S4 and S5, 600 rows).
   ```
   Success is the last line `595 of 595 ...` and exit status 0. The script writes `compare.csv`, with the published value, the exact generated value and their difference for every row's Ra and difference cells.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   ra = np.round(np.random.uniform(1.30, 1.60, 100), 3)   # Table S4, sapphire, stage 1
   print(ra[:6])
   ```
   prints `[1.412 1.585 1.52  1.48  1.347 1.347]`. Table S4 (PDF page 2) begins with Ra values 1.41, 1.59, 1.52, 1.48, 1.40, 1.35: rows 1–4 and 6 are these numbers printed with 2 decimals. Row 5 is printed as 1.40, the value in the Figure 8a caption, and not as 1.35.

## Table

Tables S4 and S5 are described in the article's Supplementary Materials list as "The polynomial function data obtained by regression analysis for teeth with sapphire brackets" and "... for teeth with metallic brackets". Each lists 100 teeth at three stages: before bonding (Ψ = 1), after bracket removal (Ψ = 2) and after remineralization (Ψ = 3).

What the paper says the Ra values are:
- Methods (2.14): "The enamel surface texture assessment was carried out using the parameters Ra (arithmetical mean roughness) and Rz (mean peak-to-valley height) in accordance with standard SR EN ISO 21920-2:2022". Section 2.12 says the roughness parameters were calculated from SEM micrographs with "the 3D Roughness Reconstruction module of Phenom ProSuite software (version 2.0)".
- Results (3.2): "All values of the Ra parameter for all studied teeth, on which sapphire and metal brackets were applied, are shown in Figure 10." Figure 10 caption: "Ra (arithmetical mean roughness, µm) values for all studied teeth on which sapphire and metallic brackets were applied."
- Results (3.4): "The errors between the values predicted by the polynomial function and the experimental values are very close to 0 (see Tables S4 and S5 in the Supplementary Materials)."
- Statistical analysis (2.15): "All datasets were compiled in Microsoft Excel and analyzed in GraphPad Prism"; the regression used "MathCad software".
- Data Availability Statement: "The minimum necessary raw data and derived statistical tables supporting the reported findings are available within the Supplementary Materials."

We searched the article for `simulat`, `random`, `synthetic`, `seed`, `hypothetic`, `illustrat` and `example`. "Random" refers to allocating teeth to groups, choosing EDS grid points and the random effect of the mixed model. "Simulate" refers to the mixed tooth types and the 10-day remineralization protocol. "Illustrative" refers to the representative EDS spectra and images. No sentence says that roughness values were simulated or generated.

## Finding

The 595 reproduced Ra values come from this program:

```python
import numpy as np

# NumPy's legacy global generator, seed 42; one block of 100 draws per bracket group and stage
np.random.seed(42)

# Table S4 (sapphire brackets), Phase 1 (initial), rows 1-100: draws 0-99
sapphire_stage1 = np.random.uniform(1.30, 1.60, 100)
# Table S5 (metallic brackets), Phase 1 (initial), rows 1-100: draws 100-199
metallic_stage1 = np.random.uniform(1.30, 1.60, 100)
# Table S4 (sapphire), Phase 2 (after bracket removal), rows 101-200: draws 200-299
sapphire_stage2 = np.random.uniform(3.50, 3.75, 100)
# Table S5 (metallic), Phase 2 (after bracket removal), rows 101-200: draws 300-399
metallic_stage2 = np.random.uniform(2.45, 2.60, 100)
# Table S4 (sapphire), Phase 3 (after remineralization), rows 201-300: draws 400-499
sapphire_stage3 = np.random.uniform(2.07, 2.20, 100)
# Table S5 (metallic), Phase 3 (after remineralization), rows 201-300: draws 500-599
metallic_stage3 = np.random.uniform(1.70, 1.90, 100)

# Ra column of each table, kept with 3 decimals (the tables print it with 2)
ra_table_s4 = np.round(np.concatenate([sapphire_stage1, sapphire_stage2, sapphire_stage3]), 3)
ra_table_s5 = np.round(np.concatenate([metallic_stage1, metallic_stage2, metallic_stage3]), 3)
np.savetxt("ra_generated.csv", np.column_stack([ra_table_s4, ra_table_s5]), fmt="%.3f",
           delimiter=",", header="Table_S4_Ra,Table_S5_Ra", comments="")
```

- **Distributions.** Uniform in every block. Before bonding, both groups use 1.30–1.60 µm. After bracket removal, sapphire uses 3.50–3.75 and metallic 2.45–2.60. After remineralization, sapphire uses 2.07–2.20 and metallic 1.70–1.90.
- **Stream positions.** The six blocks use draws 0–599 of one stream with no gaps. They alternate between the groups stage by stage (sapphire 1, metallic 1, sapphire 2, and so on), not table by table.
- **Rounding.** The values are rounded to 3 decimals, and the tables show these 3-decimal numbers with 2 decimals, rounding half up (as a 2-decimal number format displays a stored 3-decimal value). The difference column carries the third decimal (observation 3). In 15 rows this double rounding gives a different last digit from rounding the draw straight to 2 decimals, for example draw 1.35455 → 1.355 → printed 1.36. This is why the largest |published − generated| is 0.0055.
- **Derived column.** "The difference between the experimental value and the calculated value" equals the *3-decimal* Ra minus "The value predicted by the polynomial function", in all 595 rows (`replay.py`). The predicted value is Equation (3) of the paper applied to the Ca/P ratio (observation 4).
- **Row 5** of each block is not the draw in five of six blocks. See "Not explained" and observation 2.
- The paper does not say that the values were simulated or generated.

To run and check it, see "How to reproduce".

## Published vs generated values

Rows 1, 2, 5, 99 and 100 of each group and stage (row numbers within the stage; "Draw" is the 0-based stream position). ✗ marks the five row-5 cells that do not reproduce. Every row is in `compare.csv`. The table was built by `make_readme_table.py`.

<table>
<tr><th rowspan="2">Table</th><th rowspan="2">Bracket</th><th rowspan="2">Phase Ψ</th><th rowspan="2">Row</th><th rowspan="2">Draw</th><th colspan="3">Ra [μm]</th><th colspan="2">The difference between the experimental value and the calculated value</th></tr>
<tr><th>published</th><th>generated, 3 dp</th><th>generated, as printed</th><th>published</th><th>generated</th></tr>
<tr><td>S4</td><td>sapphire</td><td>1</td><td>1</td><td>0</td><td>1.41</td><td>1.412</td><td>1.41</td><td>0.00478</td><td>0.004780</td></tr>
<tr><td>S4</td><td>sapphire</td><td>1</td><td>2</td><td>1</td><td>1.59</td><td>1.585</td><td>1.59</td><td>-0.01872</td><td>-0.018719</td></tr>
<tr><td>S4</td><td>sapphire</td><td>1</td><td>5</td><td>4</td><td>1.40</td><td>1.347</td><td>1.35 ✗</td><td>0.003912</td><td>-0.049088</td></tr>
<tr><td>S4</td><td>sapphire</td><td>1</td><td>99</td><td>98</td><td>1.31</td><td>1.308</td><td>1.31</td><td>-0.08264</td><td>-0.082635</td></tr>
<tr><td>S4</td><td>sapphire</td><td>1</td><td>100</td><td>99</td><td>1.33</td><td>1.332</td><td>1.33</td><td>-0.10264</td><td>-0.102644</td></tr>
<tr><td>S5</td><td>metallic</td><td>1</td><td>1</td><td>100</td><td>1.31</td><td>1.309</td><td>1.31</td><td>-0.12145</td><td>-0.121454</td></tr>
<tr><td>S5</td><td>metallic</td><td>1</td><td>2</td><td>101</td><td>1.49</td><td>1.491</td><td>1.49</td><td>0.048912</td><td>0.048912</td></tr>
<tr><td>S5</td><td>metallic</td><td>1</td><td>5</td><td>104</td><td>1.35</td><td>1.572</td><td>1.57 ✗</td><td>-0.09922</td><td>0.122782</td></tr>
<tr><td>S5</td><td>metallic</td><td>1</td><td>99</td><td>198</td><td>1.57</td><td>1.566</td><td>1.57</td><td>0.121422</td><td>0.121422</td></tr>
<tr><td>S5</td><td>metallic</td><td>1</td><td>100</td><td>199</td><td>1.53</td><td>1.534</td><td>1.53</td><td>0.099433</td><td>0.099433</td></tr>
<tr><td>S4</td><td>sapphire</td><td>2</td><td>1</td><td>200</td><td>3.66</td><td>3.661</td><td>3.66</td><td>0.041956</td><td>0.041956</td></tr>
<tr><td>S4</td><td>sapphire</td><td>2</td><td>2</td><td>201</td><td>3.52</td><td>3.521</td><td>3.52</td><td>-0.09132</td><td>-0.091322</td></tr>
<tr><td>S4</td><td>sapphire</td><td>2</td><td>5</td><td>204</td><td>3.55</td><td>3.652</td><td>3.65 ✗</td><td>-0.05248</td><td>0.049523</td></tr>
<tr><td>S4</td><td>sapphire</td><td>2</td><td>99</td><td>298</td><td>3.66</td><td>3.656</td><td>3.66</td><td>0.0529</td><td>0.052900</td></tr>
<tr><td>S4</td><td>sapphire</td><td>2</td><td>100</td><td>299</td><td>3.52</td><td>3.521</td><td>3.52</td><td>-0.11579</td><td>-0.115786</td></tr>
<tr><td>S5</td><td>metallic</td><td>2</td><td>1</td><td>300</td><td>2.46</td><td>2.458</td><td>2.46</td><td>-0.08609</td><td>-0.086087</td></tr>
<tr><td>S5</td><td>metallic</td><td>2</td><td>2</td><td>301</td><td>2.53</td><td>2.530</td><td>2.53</td><td>-0.01048</td><td>-0.010485</td></tr>
<tr><td>S5</td><td>metallic</td><td>2</td><td>5</td><td>304</td><td>2.49</td><td>2.559</td><td>2.56 ✗</td><td>-0.03982</td><td>0.029183</td></tr>
<tr><td>S5</td><td>metallic</td><td>2</td><td>99</td><td>398</td><td>2.56</td><td>2.563</td><td>2.56</td><td>0.062068</td><td>0.062068</td></tr>
<tr><td>S5</td><td>metallic</td><td>2</td><td>100</td><td>399</td><td>2.56</td><td>2.563</td><td>2.56</td><td>0.06224</td><td>0.062240</td></tr>
<tr><td>S4</td><td>sapphire</td><td>3</td><td>1</td><td>400</td><td>2.08</td><td>2.083</td><td>2.08</td><td>-0.04965</td><td>-0.049645</td></tr>
<tr><td>S4</td><td>sapphire</td><td>3</td><td>2</td><td>401</td><td>2.19</td><td>2.187</td><td>2.19</td><td>0.058783</td><td>0.058783</td></tr>
<tr><td>S4</td><td>sapphire</td><td>3</td><td>5</td><td>404</td><td>2.11</td><td>2.112</td><td>2.11</td><td>-0.03072</td><td>-0.030720</td></tr>
<tr><td>S4</td><td>sapphire</td><td>3</td><td>99</td><td>498</td><td>2.20</td><td>2.197</td><td>2.20</td><td>0.064581</td><td>0.064581</td></tr>
<tr><td>S4</td><td>sapphire</td><td>3</td><td>100</td><td>499</td><td>2.20</td><td>2.198</td><td>2.20</td><td>0.0665</td><td>0.066500</td></tr>
<tr><td>S5</td><td>metallic</td><td>3</td><td>1</td><td>500</td><td>1.84</td><td>1.840</td><td>1.84</td><td>0.029789</td><td>0.029789</td></tr>
<tr><td>S5</td><td>metallic</td><td>3</td><td>2</td><td>501</td><td>1.81</td><td>1.807</td><td>1.81</td><td>0.001933</td><td>0.001933</td></tr>
<tr><td>S5</td><td>metallic</td><td>3</td><td>5</td><td>504</td><td>1.73</td><td>1.837</td><td>1.84 ✗</td><td>-0.07315</td><td>0.033848</td></tr>
<tr><td>S5</td><td>metallic</td><td>3</td><td>99</td><td>598</td><td>1.74</td><td>1.738</td><td>1.74</td><td>-0.06724</td><td>-0.067236</td></tr>
<tr><td>S5</td><td>metallic</td><td>3</td><td>100</td><td>599</td><td>1.71</td><td>1.708</td><td>1.71</td><td>-0.09913</td><td>-0.099131</td></tr>
</table>

In the ✗ rows, the generated difference is computed from the draw. The published difference instead equals the printed 2-decimal Ra minus the predicted value (observation 2).

## Figure 10 compared with Tables S4 and S5

Figure 10 is a raster line chart of Ra against tooth number (1–100), with one line per group and stage. `make_overlays.py` reads each line's height at every tooth position. It identifies the line by its legend colour and calibrates the axes from the figure's own gridlines (0.00 and 4.00) and tick labels (1 and 100). Each reading is compared with the table value (`figure_comparison.csv`).

| Series (Figure 10 legend) | table values | vertices read | within ±0.03 µm | median \|diff\| (µm) |
|---|---|---|---|---|
| Ra initial—sapphire (S4, Ψ = 1) | 100 | 87 | 87 | 0.0088 |
| Ra after debracketing—sapphire (S4, Ψ = 2) | 100 | 99 | 97 | 0.0074 |
| Ra after remineralization—sapphire (S4, Ψ = 3) | 100 | 99 | 99 | 0.0063 |
| Ra initial—metallic (S5, Ψ = 1) | 100 | 99 | 99 | 0.0072 |
| Ra after debracketing—metallic (S5, Ψ = 2) | 100 | 99 | 99 | 0.0051 |
| Ra after remineralization—metallic (S5, Ψ = 3) | 100 | 99 | 99 | 0.0063 |

- All six lines plot the table's values in table order: 580 of the 582 vertices that could be read are within ±0.03 µm (about 3 pixels) of the table value.
- At row 5 the figure follows the published values, not the draws. For example, the sapphire debracketing line reads 3.540 at tooth 5 (table 3.55, draw 3.652), and the metallic remineralization line reads 1.735 (table 1.73, draw 1.837).
- The two readings outside the tolerance are sapphire debracketing teeth 4 and 62, which are sharp local peaks. The figure reads 3.698 and 3.716 there; the table has 3.73 and 3.75.
- Not read: tooth 100 of every line (the reading at the right end of the lines found no line colour), and 12 vertices of the sapphire initial line that are hidden under the metallic initial line.

## Figure overlays

Top: the figure as published. Bottom: the same figure with every table value drawn at its tooth position. Red rings are values `replay.py` reproduces; blue rings are the five row-5 values it does not.

![Fig. 10: published, and with the Table S4/S5 values drawn on top](overlays/figure_10_overlay.png)

Fig. 10 of Licsăndroiu et al. 2026 (CC BY 4.0), with the Table S4/S5 values drawn on top.

## Supporting observations (`python checks.py`)

1. **Flat bands.** In every group and stage the minimum and maximum are the uniform bounds: 1.30/1.60, 3.50/3.75, 2.07/2.20 (sapphire); 1.30/1.60, 2.45/2.60, 1.70/1.90 (metallic). For example, 19 sapphire stage-3 values lie within 0.01 µm of 2.07 and 21 within 0.01 µm of 2.20.
2. **Row 5 = caption values.** Row 5 of each stage is 1.40, 3.55, 2.11 (sapphire) and 1.35, 2.49, 1.73 (metallic). These equal "The mean Ra value measured within the analyzed zone" in the Figure 8 and 9 captions. For row 5, predicted + difference is the 2-decimal value itself (1.400000, 3.549997, 2.112000, 1.349998, 2.489997, 1.730002), not a 3-decimal draw. The exception is sapphire stage 3, where the draw 2.112 rounds to the caption's 2.11.
3. **3-decimal storage.** In 547 of 600 rows, predicted + difference differs from the printed 2-decimal Ra by more than the printed precision. In all 547 it equals a 3-decimal number within that precision.
4. **Predicted column.** It equals Equation (3) with the published coefficients, applied to a Ca/P ratio that rounds to the printed one. Against the printed Ca/P, the largest difference is 0.0028 (sapphire) and 0.0029 (metallic). The Ca/P implied by each predicted value is within 0.005 of the printed Ca/P in 600 of 600 rows.
5. **R².** Recomputed from the tables: 0.9954 (sapphire) and 0.9823 (metallic), as reported in the paper.
6. **Ca/P means.** The per-stage Ca/P mean ± SD in Section 3.4 match the tables: for example sapphire 1.989 ± 0.155, 1.912 ± 0.102, 1.806 ± 0.105. Metallic stage 2 gives 1.962 against the printed 1.963.
7. **Normality and Welch ANOVA.** For stage 2 the paper says the data "did not meet the normality criterion (p < 0.01)" for both bracket types. A Kolmogorov–Smirnov test against a normal with the sample mean and SD gives p = 0.299 (sapphire) and 0.267 (metallic) for the table values; all six groups give p > 0.12. Welch ANOVA across the three stages gives F = 21,323.5 (sapphire) and 8,477.3 (metallic); the paper reports 4127.53 and 5874.22.
8. **Stage 3 values in the text.** Section 3.2 says that "Figure 10 illustrates the collective trend across all 200 samples" and that "the metallic group consistently maintains a smoother topography post-remineralization (1.73 μm) compared to the sapphire group (2.11 μm)". These numbers equal row 5 and the Figure 8c and 9c captions. The table means for stage 3 are 1.804 and 2.138.
9. **Figure 10** plots the table values (see the comparison above).

## Not explained

- **Row 5 (5 cells).** Sapphire stages 1 and 2, and metallic stages 1, 2 and 3: the published Ra (1.40, 3.55, 1.35, 2.49, 1.73) is not the draw at that stream position (1.347, 3.652, 1.572, 2.559, 1.837). These values equal the representative-tooth Ra in the Figure 8/9 captions, and the difference column for these rows is computed from the 2-decimal value. The tables do not say why these rows differ.
- **The Ca/P column** is not reproduced. We screened 12 columns of 100 values with `rngdetect screen` (version 0.6.1, 1,105 seeds of the NumPy, Python, R, MATLAB and Stata generators): the printed Ca/P of each block, and the unrounded Ca/P implied by the predicted values. The ordered, sorted and trend passes found no match (`screen/cap_S4_screen.json`, `screen/cap_S5_screen.json`). The slower order-free pass stopped at its 600-second limit with no match found before it stopped (`screen/cap_deep_screen.json`), so it is incomplete. See "Open checks".
- **Statistics.** The Welch F values and the normality results in Section 3.3 do not follow from the table values (observation 7). We have not identified which data, transformation or test settings would give them.

## Open checks

- An earlier version of this work (thesis, preprint or conference paper by the same authors) was not searched for; only the article and its supplement were examined.
- Whether the Ca/P values (and the per-tooth Ca and P concentrations summarised in Table 1, not published per tooth) come from another generator, seed or recipe.
- The "complete set of individual measurement points", which the Data Availability Statement says is available on request, could show whether the Ra values correspond to instrument output.

## Status

- Found with `rngdetect` version 0.6.1 (Europe PMC table screen, 2026-12-16).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.uniform(low, high, n)` in NumPy's legacy generator is `low + (high - low) * random_sample()`, one 53-bit double per value, so draw k of the stream is the k-th `random_sample()` after `np.random.seed(42)`. MATLAB's `rng(42); rand` gives the same doubles; the kit's `replay.m` uses this.
- The screen's replay kit fitted each block separately with a tolerance of half the printed step. That counted 503 values, in 13 sub-blocks starting at stream positions 20–599. The unified recipe here uses round bounds, one seed and 3-decimal storage. It reproduces 595 values, including rows the kit set aside.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.3 + 0.3 * np.random.random_sample(159)` | `rng(42)`, then `1.3 + 0.3 * rand(159, 1)` | 116–158 | 43 of 43 |
| F2B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.296 + 0.299 * np.random.random_sample(200)` | `rng(42)`, then `1.296 + 0.299 * rand(200, 1)` | 159–199 | 41 of 41 |
| F3B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `2.451 + 0.149 * np.random.random_sample(345)` | `rng(42)`, then `2.451 + 0.149 * rand(345, 1)` | 305–344 | 40 of 40 |
| F4B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `2.4499 + 0.1509 * np.random.random_sample(388)` | `rng(42)`, then `2.4499 + 0.1509 * rand(388, 1)` | 345–387 | 43 of 43 |
| F5B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.701 + 0.2 * np.random.random_sample(531)` | `rng(42)`, then `1.701 + 0.2 * rand(531, 1)` | 505–530 | 26 of 26 |
| F6B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.7 + 0.2 * np.random.random_sample(574)` | `rng(42)`, then `1.7 + 0.2 * rand(574, 1)` | 532–573 | 42 of 42 |
| F7B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.7 + 0.2 * np.random.random_sample(600)` | `rng(42)`, then `1.7 + 0.2 * rand(600, 1)` | 574–599 | 26 of 26 |
| F8B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.3 + 0.301 * np.random.random_sample(63)` | `rng(42)`, then `1.3 + 0.301 * rand(63, 1)` | 20–62 | 43 of 43 |
| F9B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `1.3004 + 0.3002 * np.random.random_sample(100)` | `rng(42)`, then `1.3004 + 0.3002 * rand(100, 1)` | 63–99 | 37 of 37 |
| F10B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `3.5 + 0.25 * np.random.random_sample(248)` | `rng(42)`, then `3.5 + 0.25 * rand(248, 1)` | 206–247 | 42 of 42 |
| F11B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `3.5 + 0.251 * np.random.random_sample(291)` | `rng(42)`, then `3.5 + 0.251 * rand(291, 1)` | 249–290 | 42 of 42 |
| F12B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `2.07 + 0.131 * np.random.random_sample(435)` | `rng(42)`, then `2.07 + 0.131 * rand(435, 1)` | 400–434 | 35 of 35 |
| F13B1 | bioengineering-13-00085-s001.zip: bioengineering-4024428-supplementary.pdf | `np.random.seed(42)`, then `2.07 + 0.13 * np.random.random_sample(478)` | `rng(42)`, then `2.07 + 0.13 * rand(478, 1)` | 435–477 | 43 of 43 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `roughness_tables_S4_S5.csv` | Tables S4 and S5 transcribed from the supplementary PDF: all 600 rows, the paper's column names |
| `replay.py` | regenerates Ra with NumPy and checks Ra and the difference column; writes `compare.csv` |
| `compare.csv` | per row: stream position, Ra and difference, each as published, generated and diff |
| `checks.py` | observations 1–9 (no generator needed) |
| `make_overlays.py` | reads Figure 10 from the article PDF (in `sources/`, not committed), writes the overlay, `figure_comparison.csv` and `figure10_read_values.csv` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv`, `figure10_read_values.csv` | Figure 10 reading: per series, and per tooth |
| `overlays/figure_10_overlay.png` | Figure 10 as published and with the table values drawn on it |
| `make_readme_table.py` | prints the "Published vs generated" table from `compare.csv` |
| `screen/` | the Ca/P columns screened (`cap*.csv`) and the `rngdetect screen` output for them (`*_screen.json`) |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The Article Processing Charges were funded by the University of Medicine and Pharmacy of Craiova, Romania."
