"""One table for every food: map layer, calendar, FAO item codes with factors to a common unit, energy, group.
trade/prod: {FAO item code: multiplier to the food's unit}. kcal: per kg of that unit. cal None = grows all year."""
F={
'wheat':dict(label='wheat',grp='Grains',tif=['wheat'],cal='wheat',trade={15:1,16:1/.78},prod={15:1},kcal=3340),
'maize':dict(label='corn',grp='Grains',tif=['maize'],cal='mai',trade={56:1},prod={56:1},kcal=3560),
'rice':dict(label='rice',grp='Grains',tif=['rice'],cal='ri1',trade={30:1},prod={27:.667},kcal=3600),
'barley':dict(label='barley',grp='Grains',tif=['barley'],cal='bar',trade={44:1,49:1/.79},prod={44:1},kcal=3320),
'sorghum':dict(label='sorghum',grp='Grains',tif=['sorghum'],cal='sor',trade={83:1},prod={83:1},kcal=3430),
'soybean':dict(label='soybeans',grp='Oils and beans',tif=['soybean'],cal='soy',trade={236:1,238:1/.795},prod={236:1},kcal=3350),
'palm':dict(label='palm oil',grp='Oils and beans',tif=['oilpalm'],cal=None,trade={257:1},prod={257:1},kcal=8840),
'sunflower':dict(label='sunflower',grp='Oils and beans',tif=['sunflower'],cal='sun',trade={267:1,268:1/.42},prod={267:1},kcal=3080),
'canola':dict(label='canola',grp='Oils and beans',tif=['rapeseed'],cal='rap',trade={270:1,271:1/.40},prod={270:1},kcal=4940),
'peanut':dict(label='peanuts',grp='Oils and beans',tif=['groundnut'],cal='nut',trade={242:1,243:1/.7,244:1/.30},prod={242:1},kcal=4140),
'bean':dict(label='dry beans',grp='Oils and beans',tif=['bean'],cal='bea',trade={176:1},prod={176:1},kcal=3410),
'sugar':dict(label='sugar',grp='Sugar and roots',tif=['sugarcane','sugarbeet'],cal=None,trade={162:1,164:1/.92},prod={162:1},kcal=3730),
'potato':dict(label='potatoes',grp='Sugar and roots',tif=['potato'],cal='pot',trade={116:1,118:1/.5,117:1/.2},prod={116:1},kcal=670),
'cassava':dict(label='cassava',grp='Sugar and roots',tif=['cassava'],cal='cas',trade={125:1,128:2.5,126:3.3,129:4.5},prod={125:1},kcal=1090),
'banana':dict(label='bananas',grp='Fruit',tif=['banana','plantain'],cal=None,trade={486:1,489:1},prod={486:1,489:1},kcal=650),
'coffee':dict(label='coffee',grp='Coffee, cocoa and tea',tif=['coffee'],cal=None,trade={656:1,657:1.19,659:2.6},prod={656:1},kcal=0),
'cocoa':dict(label='cocoa',grp='Coffee, cocoa and tea',tif=['cocoa'],cal=None,trade={661:1,662:1.25,664:1.33,665:1.18},prod={661:1},kcal=0),
'tea':dict(label='tea',grp='Coffee, cocoa and tea',tif=['tea'],cal=None,trade={667:1},prod={667:.22},kcal=0),
# fruit and vegetables. Trees and vines stay in the ground all year (cal None). Vegetables, strawberries and watermelons have no season calendar (cal 'no'), so they are mapped without a soil reading.
'apple':dict(label='apples',grp='Fruit',tif=['apple'],cal=None,trade={515:1,518:1.4,519:7.5},prod={515:1},kcal=480),
'orange':dict(label='oranges and tangerines',grp='Fruit',tif=['orange','tangetc'],cal=None,trade={490:1,495:1,491:1.8,492:10},prod={490:1,495:1},kcal=340),
'lemon':dict(label='lemons and limes',grp='Fruit',tif=['lemonlime'],cal=None,trade={497:1,498:2.2},prod={497:1},kcal=150),
'grape':dict(label='grapes and wine',grp='Fruit',tif=['grape'],cal=None,trade={560:1,561:4.3,562:1.3,563:1.3,564:1.4},prod={560:1},kcal=530),
'avocado':dict(label='avocados',grp='Fruit',tif=['avocado'],cal=None,trade={572:1},prod={572:1},kcal=1190),
'mango':dict(label='mangoes and guavas',grp='Fruit',tif=['mango'],cal=None,trade={571:1,584:1.6},prod={571:1},kcal=450),
'pineapple':dict(label='pineapples',grp='Fruit',tif=['pineapple'],cal=None,trade={574:1,575:1.8,576:1.7,580:9},prod={574:1},kcal=260),
'olive':dict(label='olives and olive oil',grp='Fruit',tif=['olive'],cal=None,trade={260:1,262:1,261:5},prod={260:1},kcal=1750),
'strawberry':dict(label='strawberries',grp='Fruit',tif=['strawberry'],cal='no',trade={544:1},prod={544:1},kcal=280),
'watermelon':dict(label='watermelons',grp='Fruit',tif=['watermelon'],cal='no',trade={567:1},prod={567:1},kcal=170),
'tomato':dict(label='tomatoes',grp='Vegetables',tif=['tomato'],cal='no',trade={388:1,391:5.5,392:1.1,390:1.1},prod={388:1},kcal=170),
'onion':dict(label='onions',grp='Vegetables',tif=['onion'],cal='no',trade={403:1},prod={403:1},kcal=310),
'pepper':dict(label='peppers',grp='Vegetables',tif=['chilleetc'],cal='no',trade={401:1},prod={401:1},kcal=250),
'cucumber':dict(label='cucumbers',grp='Vegetables',tif=['cucumberetc'],cal='no',trade={397:1},prod={397:1},kcal=130),
'cabbage':dict(label='cabbages',grp='Vegetables',tif=['cabbage'],cal='no',trade={358:1},prod={358:1},kcal=190),
'carrot':dict(label='carrots and turnips',grp='Vegetables',tif=['carrot'],cal='no',trade={426:1},prod={426:1},kcal=380),
'lettuce':dict(label='lettuce',grp='Vegetables',tif=['lettuce'],cal='no',trade={372:1},prod={372:1},kcal=120),
}
# animals: prot = grams of protein per kg; feed = kg of traded feed (grain + oilseed) per kg, used only to split a country's feed among its animals
A={
'beef':dict(label='beef',grp='Animal foods',glw='CTL',trade={867:1,870:1/.7},prod={867:1},prot=160,feed=5.0),
'pork':dict(label='pork',grp='Animal foods',glw='PGS',trade={1035:1,1038:1/.75,1039:1/.75},prod={1035:1},prot=130,feed=4.0),
'chicken':dict(label='chicken',grp='Animal foods',glw='CHK',trade={1058:1},prod={1058:1},prot=140,feed=2.7),
'eggs':dict(label='eggs',grp='Animal foods',glw='CHK',trade={1062:1},prod={1062:1},prot=110,feed=2.3),
'milk':dict(label='milk',grp='Animal foods',glw='CTL',trade={882:1,897:7.9,898:10.9,900:3.6,901:7.6},prod={882:1},prot=33,feed=.3),
}
# fish and seafood: isscaap = FAO species-group numbers in the trade codes; grpn = the same groups by name in the production file.
# fil/pre = live weight per kg of fillets or meat / of canned and prepared product. Whole fresh or frozen fish count 1.1, cured 2.
# Anchoveta and blue whiting are left out: nearly all of Peru's anchoveta and most blue whiting become fishmeal, not food.
X={
'salmon':dict(label='salmon and trout',isscaap=[23],grpn=['Salmons, trouts, smelts'],fil=1.6,pre=1.6),
'tuna':dict(label='tuna',isscaap=[36],grpn=['Tunas, bonitos, billfishes'],fil=2.0,pre=1.9),
'whitefish':dict(label='cod, pollock and hake',isscaap=[32],grpn=['Cods, hakes, haddocks'],fil=2.7,pre=2.0),
'oily':dict(label='herring, sardines and mackerel',isscaap=[35,37],grpn=['Herrings, sardines, anchovies','Miscellaneous pelagic fishes'],fil=2.0,pre=1.6),
'freshwater':dict(label='tilapia, catfish and carp',isscaap=[11,12,13],grpn=['Carps, barbels and other cyprinids','Tilapias and other cichlids','Miscellaneous freshwater fishes'],fil=2.8,pre=2.0),
'shrimp':dict(label='shrimp',isscaap=[45],grpn=['Shrimps, prawns'],fil=1.5,pre=1.9),
'crab':dict(label='crab and lobster',isscaap=[42,43,44],grpn=['Crabs, sea-spiders','Lobsters, spiny-rock lobsters','King crabs, squat-lobsters'],fil=3.0,pre=3.5),
'squid':dict(label='squid and octopus',isscaap=[57],grpn=['Squids, cuttlefishes, octopuses'],fil=1.4,pre=1.6),
'shellfish':dict(label='clams, oysters and mussels',isscaap=[53,54,55,56],grpn=['Oysters','Mussels','Scallops, pectens','Clams, cockles, arkshells'],fil=5.0,pre=5.0),
}
for _k in X: X[_k]['grp']='Fish and seafood'
