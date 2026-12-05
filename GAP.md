# Gap

## Demonstrated
Mei, Xie, Yuan and Jackson (PNAS 2024; arXiv 2312.00798v2, Fig. 2, p. 7) score each chatbot action by how likely it is under the human action distribution. One draw from the chatbot and one from the human pool are compared on a 10-bin, equal-width histogram of the human actions; the chatbot "wins" when its bin holds more human mass. Over 8 game roles, ChatGPT-4 wins 45.2% and loses 31.3% on average, against 39.5% and 39.5% for the human benchmark. Human data: 88,595 MobLab Classroom players (mostly students, 2015 to 2023). Chatbot data: 30 sessions per role per model. Assumptions: the 10-bin histogram is a fair stand-in for the human likelihood, and draws that fail inside the loop count as losses (code in `plot.ipynb`, cell 20).

## Reproducible here
The test is a short numpy function in the MIT-licensed repository (commit 69ec557), and the human CSVs and chatbot answers are released. Everything runs on a laptop CPU with no model calls. Fig. 2 can be recomputed from the released inputs for any game whose loader is in the notebook.

## Weakness
- Bin width is fixed at 10 bins (10 dollars on a 0 to 100 scale), and the paper does not report what happens with other widths (not seen in the 12 pages read in full). ChatGPT-4 gives exactly 50 in 30 of 30 Dictator and 30 of 30 Ultimatum proposer sessions, so its score depends on how much human mass shares the [50, 60) bin with 50. Narrower bins could raise or lower its win rate.
- In the notebook, a draw that raises an exception is skipped but still sits in the denominator, so it counts as a loss. ChatGPT-3 Ultimatum responder has 8 missing answers out of 30 (stored as None), so about 27% of its draws would be scored as losses by this path.
- The ChatGPT-3 Public Goods call in cell 26 passes the ChatGPT-3 answers as both the reference and the candidate (noted in reading, not yet run).

## Prior work
The paper's footnote 3 describes a Bayesian alternative that uses the chatbot's own distribution. I did not search later work (quick depth). The closest work met in the reading is the paper itself and its SI robustness sections; neither, in the pages read, varies the bin count.

## Outcomes
- Useful: the ChatGPT-4 win-minus-loss sign on a held-out role changes between 10 bins and 1-dollar bins, which shows the headline verdict depends on a choice the paper does not report.
- Tie: the sign and the size (within the equivalence margin in PROTOCOL.md) hold across bin counts, which supports the 10-bin choice.
- Failure: the baseline replay misses the reported Fig. 2 Dictator numbers by more than the stated tolerance, in which case the extension is not run on this pipeline.
