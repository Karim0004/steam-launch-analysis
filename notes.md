# Notes

## Plan, 29 Nov 2026

Stakeholder: a small studio with one or two games behind it, deciding what to make next and how to release it on Steam.

Question: which of the choices the studio makes before launch (price, genre, early access, platforms, languages, achievements, the store page) go with a game being well reviewed, and how well can they predict it?

Target: a game is well reviewed when at least 80% of its reviews are positive and it has 50 or more of them, which is where Steam starts calling a game "Very Positive". Games with fewer reviews get no label.

Data: the Steam Games Dataset by Fronkon Games (MIT licence), games.csv downloaded from Hugging Face on 29 Nov 2026. The file was updated on 28 Nov 2026, but its newest releases are from early March 2026, so the review counts are from about then.

What the data can't say: it only has games that were still on the store when it was collected, and reviews stand in for sales. The store pages are as they were then and not at launch, and nothing in it shows that a choice causes a better reception.

## Initial exploration, 29 Nov 2026

125,855 games and 40 columns once the header is fixed.

1. The header has "DiscountDLC count" as one name, so each row has one field more than the header and pandas shifts the columns by one. `build_parquet()` splits the name into Discount and DLC count. The Hugging Face page says 152,809 games, but the CSV has 125,855, and no AppID appears twice.
2. Releases grow almost every year, from 1,523 in 2014 to 24,973 in 2025. February 2026 is the last full month (1,706 games), with 42 in March, so the data was collected in early March 2026. Three games have dates later in 2026, which must be planned release dates.
3. Most games have very few reviews. 42,899 (34%) have none, the median is 6, and 30,624 (24%) have 50 or more. Those 30,624 are the games with a label.
4. 55.1% of the labelled games are well reviewed, so the two classes are close to even. The median positive share is 82.0% and the lowest is 7.1%.
5. The share of games that reach 50 reviews falls with each release year, from 89.8% of 2014 games to 16.0% in 2024 and 6.1% in 2025. The well-reviewed rate goes the other way, from 38.8% in 2014 to 67.3% in 2024. Part of that is time, since an old game has had years to collect reviews, and a 2025 game that already has 50 is probably selling well. So a time split will have a higher well-reviewed rate in test than in train, and 2025 and 2026 games shouldn't be in it.
6. 21.2% of games are free, the median price is 2.39 and 90% cost 9.99 or less. A few cost 999 (business software and a VR experience), so price needs a cap or bands.
7. 11,572 games have Early Access in their genres. Of the labelled ones, 44.0% are well reviewed against 56.0% of the rest. That's the first difference to test in step 4.
8. Every game runs on Windows, 17.3% on Mac and 12.8% on Linux. Indie is on 82,884 games, so on its own it says little, and Casual, Action and Adventure come after it.
9. Tags are missing for 44.6% of the games under 50 reviews and for one game with 50 or more. That fits players adding tags after launch, and it's a reason to keep them out of the models.
10. Several columns only exist after launch or are empty: the estimated owners in bands (24,579 at "0 - 0"), peak players, playtime, recommendations and Metacritic (4,258 games have a score). Movies is empty in every row and Score rank has 40 values.
11. 8,139 names contain "playtest" and none of them has a review. 8,282 games have neither genres nor a description, and almost no reviews (the most is 139). The 50-review rule drops both groups anyway.
12. The developers with the most games are EroticGamesClub (232) and the interactive fiction label Choice of Games (180), with Hosted Games (119) further down. A developer's earlier releases are planned as a feature, so these large catalogues need a look in the cleaning step.
