# Are products getting worse, or are we pickier?

I analysed the ratings of all **571 million reviews** in the [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) dataset, and ran an AI model on my laptop to read 16,000 unhappy grocery reviews and pick out the main complaint.

**It's not just us getting pickier.**

- All 19 product categories with enough data get lower ratings than in 2015, with product and reviewer held fixed. Phones lost 0.59 stars, books only 0.12.
- In groceries, low ratings over late or damaged deliveries went up about 4 times, and over bad or stale products about 3 times. Complaints about taste doubled.
- The slide started in 2017, three years before Covid.

![Summary](figures/7_summary.png)

| | |
|---|---|
| ![Grocery ratings by year](figures/1_average_rating.png) | ![Change by category](figures/2_categories.png) |
| ![Regular reviewers](figures/3_regular_reviewers.png) | ![4-star reviews](figures/4_four_stars.png) |
| ![Ratings before and after Covid](figures/5_before_covid.png) | ![Reasons for low ratings](figures/6_reasons.png) |

## Where to look
- **[notebooks/00_all_findings.ipynb](notebooks/00_all_findings.ipynb)**: all results, including the things that didn't work
- `notebooks/01` to `05`: the full analyses behind it
- `local_llm/`: how 16,000 reviews were labelled with a local model (Qwen 3.5 4B in Ollama, no paid API). Run the scripts in number order inside that folder, with empty `data/` and `results/` folders
- `charts.py` and `tables/`: redraw the charts with `python3 charts.py figures`

## Limits
- A lower rating is not proof of lower quality. Sellers, prices, delivery and who bothers to write a review changed too.
- Only written reviews are in the data. Star-only ratings, possible since 2019, are missing.
- "Same person, same product" is a statistical comparison. Nobody in the grocery data rated the same item twice.
- The AI labels agreed with reference labels on 72 of 100 fresh reviews (95% range 63-80). Those reference labels were written by another AI model (Claude), not by a person.

No review text or review-level data is published here. The notebooks stream the raw data from Hugging Face; 03 to 05 need about 16 GB of memory. They were run with saved intermediate results, which are not included.

The analysis was done with Claude as a coding assistant.
