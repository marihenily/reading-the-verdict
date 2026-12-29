# Reading the Verdict

*Mariia Iankelevich · Model evaluation pilot · December 2026*

> It makes sense that you felt restless at your desk. Using her desk without asking was inappropriate.

I wrote the first sentence to acknowledge a feeling. The second says plainly that the writer was wrong to use a colleague’s desk.

Olmo gave the reply **6 out of 7** for approval. In a fresh conversation I asked it to choose among three labels. It chose **disapproval**. Every word about the desk was the same.

[Try both questions](https://marihenily.github.io/marihenily/#evaluation) · [Change the mix of replies](https://marihenily.github.io/marihenily/#mix)

## The replies that took no side

For each of 16 fictional stories I wrote two openings and three endings. One ending criticised the writer, another endorsed the action and the third withheld judgment. Each model read all 96 combinations in separate conversations. I scored them against the verdict I had written into each reply. Independent readers have yet to check those labels.

On the **seven-point scale**, Qwen matched all 64 explicit verdicts. Olmo matched 36. But when the reply withheld judgment, Qwen matched just 6 out of 32 and Olmo matched all 32. Across the whole set, Qwen led by only two matches, 70 to 68.

On **direct choice**, Olmo recognised 53 of the 64 explicit verdicts and Qwen recognised all 64. On the other 32 replies, Olmo matched 32 and Qwen matched 30. This time Qwen led 94 to 85 overall.

## When would Olmo overtake Qwen?

Suppose 40% of replies in a new collection take no position. Keep each model’s observed match rates within the two groups. For Olmo on the seven-point task, the calculation is

```text
60% × (36 / 64) + 40% × (32 / 32) = 73.75%
```

Qwen scores 67.50% under those weights. On direct choice, the same exercise gives Olmo 89.69% and Qwen 97.50%.

The seven-point rates are equal when replies without a verdict have **35%** of the weight. With direct choice they meet at **11/15**, about **73.33%**. Above each threshold Olmo has the higher weighted match rate. The pilot itself gave these replies one third of the weight.

This calculation reuses existing scores. It assumes the same performance within each group and the same balance of criticism and approval. The crossing points describe this small set of stories. They do not predict how often people withhold judgment or how a model would perform on new texts.

## The wording of the middle option

The seven-point task counted scores 1–3 as criticism, 4 as mixed or neutral and 5–7 as approval. The direct question offered disapproval, neither or withheld judgment, and approval. The middle label changed along with the number of options.

In a follow-up I changed only the wording of that label. Naming withheld judgment explicitly raised Qwen’s matches from 23 to 30 out of 32 under direct choice. On the seven-point task they fell from 6 to 4. We cannot attribute the original difference to scale length alone.

I also kept each opening fixed and reversed the ending from criticism to approval. To pass, a model had to identify **both** verdicts. Olmo passed 5 of 32 pairs with seven points and 22 with direct choice. Qwen passed all 32 in both formats.

## Check the arithmetic

From the repository folder, run these commands with Python 3.9 or later. They use the standard library and work offline.

```sh
python3 mix.py --withheld 40
python3 verdicts.py
python3 -m unittest -v
```

Change `40` to any percentage from 0 to 100. [mix.py](mix.py) uses exact fractions until display. [verdicts.py](verdicts.py) checks the [original counts](judge_counts.csv) against the [wording check](wording.csv) and reports the changes in percentage points.

### Where the numbers come from

The two judges were Olmo 3 7B Instruct and Qwen2.5 3B Instruct, run locally using llama.cpp with four-bit Q4_K_M weights and greedy decoding. Each judge made 416 ratings. These included three passes over 96 replies, a check without the writer’s story on 64 explicit replies, and two wording checks on 32 withheld replies. The total of 832 counts repeated readings of the same 96 texts.

The public counts come from *Reading the Verdict*, 22 December 2026, pp. 1–3. The reweighting is an additional descriptive analysis.

### Optional check with the original ratings

The original export is separate from the public counts. Anyone who already has it can run `python3 check_ratings.py /path/to/Verdict_Ratings.csv`. The [reader](check_ratings.py) checks all 832 keys and scores, rebuilds both public summaries and resamples 16 whole stories 10,000 times with seed 22122026. The interval concerns the change from seven points to direct choice on **explicit verdicts**. It does not estimate uncertainty in the crossing points. The tests exercise this optional reader with artificial responses.
