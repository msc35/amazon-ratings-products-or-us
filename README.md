# Are products getting worse, or are we harder to please?

I analysed the star ratings of all **571 million Amazon reviews** in the [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) dataset, and had a small AI model on my laptop read 16,000 unhappy ones.

**Short answer:** we give fewer stars than in 2015, mostly to *things* and much less to *stories* such as books and films. Complaints about delivery and bad or stale products grew fastest. The data points to products and delivery as part of the story, but it cannot prove whether products got worse or people got stricter.

| | |
|---|---|
| ![Fewer stars](figures/1_fewer_stars.png) | ![Things and stories](figures/2_things_vs_stories.png) |
| ![Which one are you](figures/3_which_one_are_you.png) | ![Four stars fading](figures/4_four_stars_fading.png) |
| ![Pandemic](figures/5_pandemic.png) | ![Reasons](figures/6_reasons.png) |

![Products or us](figures/7_products_or_us.png)

## Where to look
- **[notebooks/00_all_findings.ipynb](notebooks/00_all_findings.ipynb)**: every finding in one place, including what did not work
- `notebooks/01` to `05`: the full analyses behind it
- `local_llm/`: how 16,000 reviews were labelled with a local model (Qwen 3.5 4B in Ollama, no paid API). Run the scripts in number order inside that folder, with empty `data/` and `results/` folders
- `charts.py` and `tables/`: redraw the cards with `python3 charts.py en figures`

## Read this before quoting a number
- A lower rating is not proof of lower quality. Sellers, prices, delivery and who bothers to write a review changed too.
- Only written reviews are in the data. Star-only ratings, possible since 2019, are missing.
- "Same person, same product" is a statistical comparison. Nobody in the grocery data rated the same item twice.
- The AI labels agreed with reference labels on 72 of 100 fresh reviews (95% range 63-80). Those reference labels were written by another AI model (Claude), not by a person.

No review text or review-level data is published here. The notebooks stream the raw data from Hugging Face; 03 to 05 need about 16 GB of memory. They were run with saved intermediate results, which are not included.

The analysis was done with Claude as a coding assistant.
