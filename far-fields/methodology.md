# Far Fields: methodology

Built December 28, 2026. Covers:

- 17 staples, oils and drinks: wheat, corn, rice, barley, sorghum, soybeans, palm oil, sunflower, canola, peanuts, dry beans, sugar, potatoes, cassava, coffee, cocoa, tea
- 18 fruits and vegetables: bananas with plantains, apples, oranges with tangerines, lemons with limes, grapes with wine, avocados, mangoes with guavas, pineapples, olives with olive oil, strawberries, watermelons, tomatoes, onions, peppers, cucumbers, cabbages, carrots with turnips, lettuce
- nine kinds of seafood: salmon and trout; tuna; cod, pollock and hake; herring, sardines and mackerel; tilapia, catfish and carp; shrimp; crab and lobster; squid and octopus; clams, oysters and mussels
- five animal foods: beef, pork, chicken, eggs, cow’s milk

Not included: lamb, oats, rye, millet, berries other than strawberries, nuts, garlic, spices and many smaller crops.

## Sources

| What | Source | Coverage |
|---|---|---|
| Who ships to whom | FAOSTAT Detailed Trade Matrix, file dated December 23, 2025 | 2022–24 |
| Production and yield | FAOSTAT Crops and Livestock Products, file dated December 31, 2025 | through 2024; palm oil and sugar through 2023 |
| Fish trade by partner country | FAO FishStat, Global Aquatic Trade by Partner Country 2026.1.0 | 2022–24 |
| Fish catch and farm output | FAO FishStat, Global Production 2026.1.0 | 2022–24 |
| Ocean regions | FAO Major Fishing Areas | |
| Grain fed to animals | FAOSTAT Food Balances, file dated December 21, 2026 | 2022–24 |
| Where crops grow | CROPGRIDS v2 harvested area, 0.05° grid (figshare 29532806) | about 2020 |
| Where animals are kept | FAO Gridded Livestock of the World 4: cattle, pigs, chickens | 2020 |
| Planting and ripening dates | GGCMI Phase 3 crop calendar, rainfed (Zenodo 5062513), CC BY 4.0 | long-run average |
| Weather | NASA POWER monthly (MERRA-2) rain, mean and maximum temperature, root-zone soil wetness | January 1981–November 2026 |
| Outlines | Natural Earth | |

The figshare page for CROPGRIDS v2 lists no license. Check with its authors before reusing the grid itself.
USDA’s data sites could not be reached during the build, so no USDA figures are used.

## Tracing a crop to where it grew

Trade data says who shipped a crop, not who grew it. We use the method of Kastner et al. (2011):

- supply x = production + imports, for each country
- A(i,j) = what i imports from j, divided by j's supply
- origin matrix R = (I − A)⁻¹ × diag(production)
- each row is scaled by the share of supply the country keeps instead of re-exporting

The traced total matches world production for every crop (checked at build time).

Choices we made:
- The importer's report is used. Where an importer filed nothing for an item in a year, the exporter's report fills in: from 2% of tonnage (canola) to 25% (sugar).
- Processed forms are converted back to the raw crop with fixed factors, all listed in `build/foods.py`. Examples: wheat flour ÷ 0.78, soybean cake ÷ 0.795, sunflower oil ÷ 0.42, canola oil ÷ 0.40, refined sugar ÷ 0.92, roasted coffee × 1.19, cocoa butter × 1.33, boneless beef ÷ 0.7. These are standard rounded factors, not country-specific ones.
- Soybean oil and the cakes of other oilseeds are left out so the same bean or seed isn't counted twice.
- Milk products are converted by protein content, so butter counts as zero.
- Live animals shipped across borders are not traced. A pig born in Denmark and slaughtered in Germany counts as German.
- Reported exports above 98% of a country's supply are scaled down to 98%.
- Origins under 0.05% of a country's supply, or under 20 tonnes, are dropped.
- Processed foods such as pasta, bread, chocolate bars and sausages are not traced.

"Uses" means all domestic use: food, feed, seed, industry, waste and stock changes.

## Adding foods together

- **All crops** sums calories: tonnes × FAO food-composition energy values (wheat 3,340 kcal per kg, corn 3,560, palm oil 8,840 and so on, in `build/foods.py`). Coffee, cocoa and tea count as zero. This is energy grown, not eaten: grain fed to animals or made into fuel is included, and imported meat is not.
- **Animal foods** sums protein: beef 160 grams per kg of carcass, pork 130, chicken 140, eggs 110, milk 33. These are rounded values.
- The energy and protein values were compared with the ones FAO’s 2023 world food balance implies. Roots, fruit, sugar, beans, peanuts and animal foods agree within about 20%. FAO’s grain values run lower because it counts flour after milling, and its oilseed values cover the few seeds eaten whole. Before fruit and vegetables were added, swapping in FAO’s values moved the lead figure from 24.8% to 26.1%. The feed rates have not been checked against a source.

The lead sentence is the share of traced crop calories used outside the country where they grew: 24.6%.

**Produce** and **seafood** sum tonnes, so heavy, watery foods count for more. Produce includes the raw fruit behind juice, wine and oil.

## Juice concentrate

Some importers report concentrated juice as if it had already been diluted. The United States reports 4.6 times as much apple concentrate, and 2.4 times as much orange concentrate, as its suppliers say they shipped. Where an importer’s total is more than double its suppliers’, we use the suppliers’ figures. That applies to the United States for both, and to Britain and Sweden for orange. FAO’s food balances appear to carry the inflated figures.

## Seafood

- Same tracing method, using FAO’s separate fisheries files. Everything is converted to whole live weight: fillets × 1.6 to 2.8 depending on the fish, canned and prepared products × 1.6 to 2, cured × 2, frozen shrimp × 1.3, shellfish meat × 5. All factors are in `build/foods.py`; they are rounded, typical values entered from memory and not checked against a source.
- Fish belongs to the country whose fleet caught it or whose farms raised it. A Spanish boat off Argentina counts as Spain. The ocean shading shows where the catch was taken.
- Ocean regions are FAO’s major fishing areas, the finest FAO reports worldwide. Each country’s supply is assumed to come from its suppliers’ regions in proportion to their total catch of that kind of fish.
- The 78% of world aquatic animal output covered here was 58% farmed.
- 18% of traded seafood by weight is not traced: 12% is reported only as “fish” with no kind named, and the rest is smaller groups.
- Fishmeal and fish oil are left out. So are Peru’s and Chile’s anchoveta and all blue whiting, most of which become fishmeal. Some herring, sardines and mackerel also become fishmeal and are still counted here, which overstates how much of them people eat.
- Farmed fish eat soybeans and fishmeal. That feed is not traced.
- Our total for each country tracks FAO’s own balance (correlation 0.97) but runs about 22% lower, because of the kinds left out.

## The feed behind animal foods

This is the roughest estimate on the page.

1. Each country’s corn, wheat, barley and sorghum fed to animals comes from FAO food balances. For soybeans we take 77% of domestic use everywhere, about the worldwide share that goes to feed.
2. That feed is split among the country’s beef, pork, chicken, eggs and milk by output × typical feed per kg (5, 4, 2.7, 2.3 and 0.3).
3. It follows the meat, eggs and milk to the countries that use them, and is traced back to the fields where it grew.

Grass, hay, silage, other feeds, farmed fish and other animals are not counted. The split assumes imported and home-grown feed go to all animals equally.

## The map

Each dot is a 1° cell. Its size is the chosen country's supply from that grower, spread over the grower's cells by harvested area. That assumes equal yields and equal exporting everywhere inside a country.

For the largest growers of each crop (95% of harvested area, up to 28 countries), one to seven weather points are placed by clustering harvested area: 1,577 in all. When foods are added together, a dot takes the color of the crop that supplies the most from that place. Animal foods show herd density and have no soil reading. Each dot takes the color of its country's nearest point. Smaller growers have no reading and are gray.

Color is the percentile of November 2026 root-zone soil wetness among all Novembers since 1981. It is modeled, not measured in the field. "Growing" comes from average planting and ripening months, so an unusually early or late season will be wrong. Tree, vine and other perennial crops (palm oil, sugar, bananas, coffee, cocoa, tea, apples, citrus, grapes, avocados, mangoes, pineapples, olives) are treated as in the ground all year, even when the trees are dormant. Vegetables, strawberries and watermelons have no season calendar and are often irrigated or grown under cover, so they are mapped with no soil reading.

## Failing a harvest

Loss to a country = (share of its supply grown there) × (percent of harvest lost). With "stops exporting" checked, every other country loses its whole share. Reserves, substitution, price effects and new suppliers are not counted. "Worst since 2000" is the lowest yield against trend, 2000–24.

## The yield model

- Target: FAO yield ÷ trend − 1. The trend is a line through the previous 12 years only.
- Inputs, over the five months up to ripening: mean rain, mean temperature, hottest monthly maximum in the last three months, mean soil wetness in the last three months. Each is measured against a line fitted to that country's own earlier years.
- Wheat is treated as spring wheat where the coldest month averages below −10°C, and in Australia. Elsewhere it is winter wheat.
- Ridge regression: a response shared across countries for each crop (penalty 150), then a country adjustment (penalty 40).
- Every prediction uses only earlier years.

### How the formula was chosen, and what that does to the score

1. A first version with squared and interaction terms was scored on 2000–24. It behaved badly at extremes.
2. Sixteen simpler versions were compared on 2000–11 only. The plainest won.
3. Its 2026 calls leaned negative because warming was being read as bad seasons. Measuring inputs against their own trend fixed that and scored better on 2000–11 for wheat and soybeans, with corn mixed and rice worse.

Because we had seen 2012–24 results before step 3, those years are not a perfectly clean test. Expect real performance to be a little worse than shown.

### Results, 2012–24

The formula was chosen on wheat, corn, rice and soybeans, then run unchanged on eight more crops. A crop gets a forecast only if it passes a rule set before scoring:

1. it beats the trend alone in both 2000–11 and 2012–24, weighted by area
2. it gave at least 10 warnings in 2012–24
3. those warnings came true at least twice as often as the crop’s usual failure rate

| Crop | Harvests | Fell over 10% short | Warnings (5% or more below) | Came true | Forecast? |
|---|---|---|---|---|---|
| Barley | 364 | 72 | 65 | 30 | yes |
| Corn | 364 | 61 | 48 | 23 | yes |
| Soybeans | 143 | 29 | 20 | 10 | yes |
| Sunflower | 221 | 40 | 21 | 12 | yes |
| Wheat | 364 | 74 | 65 | 30 | yes |
| Dry beans | 357 | 71 | 23 | 8 | no |
| Canola | 234 | 47 | 29 | 8 | no |
| Cassava | 364 | 66 | 26 | 3 | no |
| Peanuts | 351 | 82 | 38 | 14 | no |
| Potatoes | 364 | 51 | 22 | 9 | no |
| Rice | 364 | 27 | 9 | 1 | no |
| Sorghum | 334 | 75 | 23 | 12 | no |

Notable misses: Russia 2010 (called −3%, was −20%) and the United States in 2012 (called −1%, was −23%). The model works with monthly averages at a handful of points, so short heat waves at flowering slip past it.

Every prediction is in `data/backtest.csv`.

## Outside check

For each country, our total use was compared with FAO’s own food balances. Correlations (log scale) run from 0.96 to 1.00 for wheat, corn, barley, palm oil, sugar, potatoes, beef, pork, chicken, eggs, onions, tomatoes, apples, citrus and pineapples. For squid and octopus it is 0.94. Sunflower, cocoa, tea and bananas match less well because FAO counts them differently (seed without oil, beans without butter and powder, fresh tea leaf, bananas without plantains). Our coffee total is 16% below FAO’s. FAO’s balances share source data with ours, so this tests the method, not the raw reports.

## Rebuilding

Run `sh build/0_fetch.sh`, then `1b_extract.py`, `1_fields.py`, `1c_oceans.py`, `2_trace.py`, `3_weather.py`, `4d_gate.py` and `5_export.py`. `4b_select.py` and `4c_bias.py` repeat the choice of formula. Delete `raw/wx` to pull newer weather. The month named on the page is typed by hand in `index.html` and `app.js`.
