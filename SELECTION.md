# Paper selection

Checked: 2026-12-02. Quick depth: at most 2 candidates, take the first that passes the feasibility gate. The professor did not name or offer a paper.

## Candidate 1: A Turing test of whether AI chatbots are behaviorally similar to humans

- Venue and year: Proceedings of the National Academy of Sciences, 2024, DOI 10.1073/pnas.2313925121 (open access, CC BY-NC-ND per OpenAlex). Preprint: arXiv 2312.00798v2, "A Turing Test: Are AI Chatbots Behaviorally Similar to Humans?"
- Authors and the professor's position: Qiaozhu Mei (1st author, corresponding; School of Information, University of Michigan), Yutong Xie (University of Michigan), Walter Yuan (MobLab), Matthew O. Jackson (Stanford Economics; Santa Fe Institute, corresponding). Verified on page 1 of arXiv 2312.00798v2 and in OpenAlex.
- Open-access URL: https://arxiv.org/pdf/2312.00798 (also https://pmc.ncbi.nlm.nih.gov/articles/PMC10907317/)
- Code: https://github.com/yutxie/ChatGPT-Behavioral, commit 69ec5575efc373382de5bfc6e457667c2d0b3e60. LICENSE file read: MIT License, "Copyright (c) 2023 Yutong Xie".
- Data: the same repository ships the human data (`data/*.csv`, about 58 MB; MobLab Classroom game data and a public Big Five response set) and the chatbot response records (`records/*.json`, 108 files). The only license file is the repository MIT license; there is no separate data license. The human rows carry pseudonymous UUIDs, no names or demographics in the game CSVs.

### Feasibility gate (candidate 1)
- Authorship: pass (first and corresponding author).
- Access: pass (open access PDF and arXiv).
- Artifact: pass (MIT code; the Fig. 2 Turing test is a 15-line numpy function in `plot.ipynb`).
- Data: pass (released human and chatbot data in the repository; re-scoring released outputs, no new model calls, no new participants, no scraping).
- Compute fit: pass. The primary experiment is a Monte Carlo of 100,000 paired draws per game and player, over 8 games and 3 players (24 calls), against 10-bin histograms. Pure Python and numpy on a CPU; conservatively estimated at under 5 minutes per run, so under 15 minutes with the clean rerun. pip only (numpy, pandas).
- Scale: pass. The full released data is used; no scaling down is needed.
- Ethics: released data only, pseudonymous IDs, aggregate scoring, no re-identification attempt. Pass.
- Gate result: PASS.

### Substance scores (candidate 1)
- Scientific value (30): 24. The paper defines a concrete behavioral Turing test and reports a headline pass for ChatGPT-4; the test's definition (10 fixed bins, likelihood under the human distribution only) is a choice whose effect can be measured.
- Centrality (25): 23. First-authored PNAS paper of the professor, central to his recent AI behavioral science work.
- Headroom (20): 15. The released notebook's public-goods cell scores ChatGPT-3 against its own distribution instead of the human one (recorded in private/notes/reading-notes.md as an open question to check by running); bin count and tie handling are untested design choices.
- Scale invariance (15): 14. The result is computed on the full released data on a laptop.
- Total: 84 of 100.

## Candidate 2: Using Large Language Models to Categorize Strategic Situations and Decipher Motivations Behind Human Behaviors

- Venue and year: arXiv 2503.15752 (first version dated 2025-03-20 on the abstract page).
- Authors and the professor's position: Yutong Xie, Qiaozhu Mei (2nd author), Walter Yuan, Matthew O. Jackson (from the arXiv citation metadata, 2026-12-02).
- Code, data, licenses, feasibility gate and substance scores: not evaluated. Candidate 1 passed the gate first, and the quick-depth rule takes the first passing candidate.

## Chosen paper

Chosen paper: Candidate 1, "A Turing test of whether AI chatbots are behaviorally similar to humans" (PNAS 2024; arXiv 2312.00798v2). The result to reproduce is Fig. 2, the Turing test win, tie and loss rates for ChatGPT-4, ChatGPT-3 and a human benchmark across 8 game roles and their average. It won because it passed every gate item with MIT code, released human and model data, and a CPU run in minutes, and because it is the professor's own first-authored paper.
