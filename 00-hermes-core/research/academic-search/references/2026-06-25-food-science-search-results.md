# 2026-06-25 食品科学检索结果

本次搜索用于炸鸡配方优化（轮3），通过 OpenAlex 检索了 16 组关键词，共获得 300+ 篇论文元数据。

## 检索关键词与命中数

| # | 关键词 | 命中数 |
|---|-------|--------|
| 1 | fried chicken batter starch crispiness | 25 |
| 2 | baking powder batter fried chicken crispy coating | 25 |
| 3 | double frying technique oil absorption chicken batter | 25 |
| 4 | karaage Japanese fried chicken batter moisture | 2 |
| 5 | Korean fried chicken batter crispy coating | 25 |
| 6 | rice flour 糯米粉 batter fried chicken crispy | 0 |
| 7 | glutinous rice flour batter fried food crispy | 25 |
| 8 | starch blend corn potato rice flour batter frying texture | 25 |
| 9 | moisture retention fried chicken batter coating juicy | 25 |
| 10 | batter adhesion fried food coating peeling prevention | 25 |
| 11 | corn starch potato starch rice flour fried batter comparison | 25 |
| 12 | tempura batter rice flour flour ratio crispy | 25 |
| 13 | predusting batter adhesion fried chicken coating | 25 |
| 14 | resting batter fried food coating adhesion | 25 |
| 15 | phosphate moisture retention fried chicken | 25 |
| 16 | pineapple papaya marinade meat tenderizing fried chicken | 11 |

## 最相关论文（直接用于优化决策）

| 论文标题 | 年份 | 引用 | DOI |
|---------|------|------|-----|
| Influence of Physicochemical Properties of Rice Flour on Oil Uptake of Tempura Frying Batter | 2010 | 29 | 10.1271/bbb.100584 |
| Effects of leavening agents in batter system on quality of deep-fried chicken breast meat | 2019 | 3 | 10.26656/fr.2017.4(2).273 |
| Characterisation of deep-fried batter and breaded coatings | 2018 | 29 | 10.1016/j.foostr.2018.03.002 |
| How Batter Formulation Can Modify Fried Tempura-Battered Zucchini Chemical and Sensory Characteristics? | 2020 | 15 | 10.3390/foods9050626 |
| Food components affecting the oil absorption and crispness of fried batter | 1998 | 101 | 10.1002/(sici)1097-0010(199809)78:1<39::aid-jsfa82>3.0.co;2-g |
| Quality characteristics of battered and fried chicken: comparison of pressure frying and conventional frying | 2011 | 41 | 10.1007/s13197-011-0350-z |
| Effect of Par Frying on Composition and Texture of Breaded and Battered Catfish | 2018 | 14 | 10.3390/foods7040046 |
| Changes Over Time in Crispiness and Moisture Content of Tempura Prepared Using Barley Flour, Buckwheat Flour, and Job's Tears Flour | 2023 | 1 | 10.1678/rheology.51.65 |
| Deep‐frying impact on food and oil chemical composition: Strategies to reduce oil absorption | 2024 | 51 | 10.1002/fsh3.12056 |
| Marinades Based on Natural Ingredients as a Way to Improve the Quality and Shelf Life of Meat: A Review | 2023 | 59 | 10.3390/foods12193638 |
| An Insight into the Gelatinization Properties Influencing the Modified Starches Used in Food Industry: A review | 2022 | 228 | 10.1007/s11947-022-02761-z |
| Customizing Starch Properties: A Review of Starch Modifications and Their Applications | 2023 | 193 | 10.3390/polym15163491 |

## 优化决策依据

- 糯米粉集中到外层 → 依据 BBB 2010（米粉吸油研究）
- 泡打粉 5g→8g → 依据 Food Research 2019（膨松剂效果研究）
- 三段式油温 → 依据 Foods 2018（预炸研究） + J Food Sci Tech 2011（鸡肉最优温度）
