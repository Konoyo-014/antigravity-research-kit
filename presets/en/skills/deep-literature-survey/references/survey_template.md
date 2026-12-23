# Literature Survey Document Structure

When writing survey results into `work/survey.md`, jump straight into these four parts with no empty opening summary:

## 1. Problem Origin and Three-Year Evolution Thread

Using plain language a peer from another field can read once and understand, explain the origin and development of this line of work: how people originally solved the problem, where compute, data, or modeling got stuck, and which two or three crucial changes pushed the field a big step forward. Include a concise evolution table showing exactly which link of the previous generation each key change replaced.

## 2. Key Metric Comparison of Representative Works

| Work & Year | Venue / Link | Backbone & Core Method | Data Scale & Sources | Compute Config | Public Benchmark Score (State Protocol) | Actual Weaknesses |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Example | `arXiv:xxxx.xxxxx` | ... | ... | ... | ... | ... |

## 3. Concrete Mechanism Walkthroughs (One Sample End-to-End)

Pick the 2 to 3 most representative ideas and walk one concrete input sample through each from start to finish: what the raw input looks like, what dimensions or representations emerge after key modules, and why that change gets around the earlier flaw.

## 4. Unsolved Gaps and Viable Directions

List 2 to 3 real hard problems existing literature has not solved yet, and state clearly what scale of data, how many GPUs, and which external baselines are required to verify them.
