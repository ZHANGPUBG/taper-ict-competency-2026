# README（仓库主页说明，建仓后替换 GitHub 自动生成的版本）

# Perceived Subject Marginalization and ICT Core Competencies: Serial Mediation Data & Code

Data and analysis code for the manuscript submitted to *The Asia-Pacific Education Researcher*: a serial mediation study of how perceived subject marginalization and teacher teaching investment relate to information technology core competencies among Chinese junior high school students.

## Data

`data/questionnaire_data_anonymized.xlsx` — 1,290 valid responses from Grade 7–8 students at three middle schools in Chongqing, China (1378 collected, 88 removed by two screening criteria: identical answers across all 48 items; completion time < 60 s, 18 responses met both).

**Anonymization**: student identifiers, IP addresses, submission timestamps, and source metadata were removed before sharing. Schools are coded A/B/C only.

**Columns**: 3 demographics (gender; grade; whether the student has participated in programming/robotics/innovation competitions) + 48 five-point Likert items (1 = strongly disagree … 5 = strongly agree) + school code + completion time in seconds.

## Measures

| Construct | Items (No.) | Source |
|---|---|---|
| Perceived subject marginalization (MAR) | 1–8 (6 retained after purification: items 1–5, 7) | Self-compiled, informed by Gaudreault et al. (2017) |
| Teacher teaching investment (TEACH) | 9–12 | Self-compiled |
| Subject value (VAL) | 13–18 | Wigfield & Eccles (2000) |
| Learning motivation (MOT) | 19–22 | Adapted from the Intrinsic Motivation Inventory (Ryan, 1982) |
| Learning engagement (ENG) | 23–28 | UWES-S (Schaufeli et al., 2002); Fredricks et al. (2004) |
| ICT core competencies | 29–48 (IC 29–32; CT 33–40; DL 41–44; IR 45–48) | China's 2022 IST Curriculum Standards (MoE, 2022a) |

Full Chinese item wording: `questionnaire/questionnaire_items.md`.

## Code

Python 3 (pandas, semopy). Run in numeric order:

1. `01_data_clean_and_reliability.py` — screening & Cronbach's α
2. `02_desc_and_corr.py` — descriptives & correlations
3. `03_cfa_step1.py` — first-order CFA (48 items, 9 factors)
4. `04_cfa_step2.py` — CFA after item purification (46 items)
5. `05_cfa_step3_second_order.py` — second-order CFA for competencies
6. `06_sem_step1.py` — structural model (H1–H6)
7. `07_sem_step2_bootstrap.py` — serial mediation, Bootstrap 5,000
8. `08_harman.py` / `09_single_factor_cfa.py` — common method bias
9. `10_robustness.py` — robustness with control variables

## Citation

If you use these data or code, please cite the corresponding article (to be updated upon publication).

## Contact

Corresponding author: Jing Zhang (Zhang Jing), Chongqing Normal University / Chongqing Institute of Artificial Intelligence. 642693337@qq.com
