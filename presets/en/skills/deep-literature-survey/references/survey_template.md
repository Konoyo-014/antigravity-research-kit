# Literature Survey Template

Structure `work/survey.md` directly into these four sections without an empty introductory summary:

## 1. Problem Origin and Recent Evolution

Explain the line of work in plain language that a researcher from an adjacent field can follow on first reading: how early approaches solved the problem, where compute, data, or modeling hit a ceiling, and which two or three changes moved the field forward. Include a short table naming exactly what each change replaced.

## 2. Core Paper Comparison

| Work & Year | Venue / Link | Backbone & Core Idea | Data Scale & Sources | Compute | Benchmark Scores (exact protocol) | Real Weaknesses |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Example | `arXiv:xxxx.xxxxx` | ... | ... | ... | ... | ... |

## 3. End-to-End Mechanism Walkthroughs

Pick 2 to 3 representative approaches and trace one concrete input through each: raw input, intermediate dimensions or representations, and why that step resolves the previous failure mode.

## 4. Open Gaps and Feasible Directions

List 2 to 3 genuine unsolved problems, including the minimum data scale, GPU budget, and external baselines required to test each credibly.
