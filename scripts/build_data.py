"""Original synthetic teaching corpus and frozen evaluation fixtures."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)

# Quantities below are for TWO servings. Units are deliberately explicit.
ROWS = [
 ('tomato_pasta','Tomato pasta', [('pasta',200,'g'),('tomato',300,'g'),('olive oil',20,'ml')], 'Boil pasta. Simmer chopped tomatoes in oil for 10 minutes, then combine.'),
 ('spinach_omelette','Spinach omelette',[('egg',4,'piece'),('spinach',150,'g'),('olive oil',10,'ml')], 'Wilt spinach in oil. Add beaten eggs and cook until set.'),
 ('carrot_soup','Carrot soup',[('carrot',400,'g'),('onion',100,'g'),('water',600,'ml')], 'Chop vegetables. Simmer in water for 20 minutes and blend.'),
 ('banana_pancakes','Banana pancakes',[('banana',200,'g'),('egg',2,'piece'),('flour',100,'g'),('milk',100,'ml')], 'Mash banana. Mix all ingredients and cook small pancakes on both sides.'),
 ('chickpea_salad','Chickpea salad',[('chickpea',300,'g'),('tomato',200,'g'),('cucumber',200,'g'),('olive oil',20,'ml')], 'Use cooked drained chickpeas. Dice vegetables and toss with oil.'),
 ('fried_rice','Vegetable fried rice',[('rice',160,'g'),('carrot',100,'g'),('pea',100,'g'),('egg',2,'piece'),('olive oil',15,'ml')], 'Cook rice for this meal. Fry vegetables, scramble eggs and stir in rice. Do not use rice with an unknown storage history.'),
 ('lentil_stew','Lentil stew',[('lentil',180,'g'),('carrot',200,'g'),('tomato',200,'g'),('water',600,'ml')], 'Simmer dry lentils and chopped vegetables in water until tender, about 30 minutes.'),
 ('potato_frittata','Potato frittata',[('potato',300,'g'),('egg',4,'piece'),('onion',100,'g'),('olive oil',20,'ml')], 'Cook diced potato and onion in oil. Add beaten eggs and cook until set.'),
 ('mushroom_risotto','Mushroom risotto',[('rice',180,'g'),('mushroom',250,'g'),('onion',80,'g'),('water',600,'ml'),('olive oil',20,'ml')], 'Soften onion and mushrooms in oil. Add rice and gradually add hot water until tender.'),
 ('apple_porridge','Apple porridge',[('oat',100,'g'),('milk',400,'ml'),('apple',200,'g')], 'Simmer oats and diced apple in milk for 8 minutes.'),
 ('broccoli_pasta','Broccoli pasta',[('pasta',200,'g'),('broccoli',300,'g'),('olive oil',20,'ml')], 'Boil pasta and broccoli. Drain and toss with oil.'),
 ('zucchini_fritters','Zucchini fritters',[('zucchini',300,'g'),('egg',2,'piece'),('flour',80,'g'),('olive oil',20,'ml')], 'Grate and squeeze zucchini. Mix with eggs and flour. Pan fry in oil until set.'),
 ('bean_chili','Bean chili',[('kidney bean',300,'g'),('tomato',300,'g'),('onion',100,'g'),('pepper',150,'g')], 'Use cooked drained beans. Simmer all ingredients for 20 minutes.'),
 ('pea_soup','Pea soup',[('pea',300,'g'),('potato',200,'g'),('water',600,'ml')], 'Simmer peas and diced potato in water until tender, then blend.'),
 ('bread_pudding','Bread pudding',[('bread',150,'g'),('milk',300,'ml'),('egg',2,'piece'),('sugar',40,'g')], 'Use sound bread without mould. Soak it in milk, add eggs and sugar, and bake at 180 C until set, about 30 minutes.'),
 ('couscous_salad','Couscous salad',[('couscous',160,'g'),('water',200,'ml'),('tomato',200,'g'),('cucumber',200,'g')], 'Hydrate couscous with boiling water. Cool promptly for the meal and mix with chopped vegetables.'),
 ('pumpkin_soup','Pumpkin soup',[('pumpkin',500,'g'),('onion',100,'g'),('water',600,'ml')], 'Simmer diced pumpkin and onion in water for 20 minutes and blend.'),
 ('yogurt_oats','Yogurt oats',[('yogurt',300,'g'),('oat',100,'g'),('banana',200,'g')], 'Mix yogurt with oats and sliced banana and serve immediately.'),
 ('roasted_vegetables','Roasted vegetables',[('carrot',200,'g'),('potato',300,'g'),('zucchini',200,'g'),('olive oil',20,'ml')], 'Dice vegetables, coat in oil and roast at 200 C until tender, about 35 minutes.'),
 ('tomato_toast','Tomato toast',[('bread',120,'g'),('tomato',200,'g'),('olive oil',10,'ml')], 'Toast sound bread and top with diced tomato and oil.'),
 ('spinach_rice','Spinach rice',[('rice',160,'g'),('spinach',200,'g'),('water',400,'ml'),('olive oil',10,'ml')], 'Cook rice in water and fold in spinach and oil until spinach is wilted.'),
 ('sweet_potato_mash','Sweet potato mash',[('sweet potato',500,'g'),('milk',100,'ml')], 'Boil peeled sweet potato, drain and mash with milk.'),
 ('cabbage_stirfry','Cabbage stir fry',[('cabbage',400,'g'),('carrot',100,'g'),('olive oil',20,'ml')], 'Shred vegetables and stir fry in oil until tender.'),
 ('white_bean_dip','White bean dip',[('white bean',300,'g'),('olive oil',30,'ml'),('lemon juice',20,'ml')], 'Blend cooked drained white beans with oil and lemon juice.'),
 ('pear_crumble','Pear crumble',[('pear',400,'g'),('flour',100,'g'),('butter',50,'g'),('sugar',40,'g')], 'Dice pears. Rub flour, butter and sugar together. Scatter over pears and bake at 180 C for 30 minutes.'),
 ('cauliflower_soup','Cauliflower soup',[('cauliflower',400,'g'),('potato',150,'g'),('water',600,'ml')], 'Simmer chopped vegetables in water until tender and blend.'),
 ('egg_sandwich','Egg sandwich',[('bread',160,'g'),('egg',2,'piece'),('yogurt',40,'g')], 'Hard boil eggs, chop and mix with yogurt. Fill sound bread and serve immediately.'),
 ('red_lentil_dal','Red lentil dal',[('red lentil',180,'g'),('tomato',200,'g'),('water',600,'ml'),('onion',100,'g')], 'Simmer red lentils, tomato and chopped onion in water for 20 minutes.'),
 ('pepper_pasta','Pepper pasta',[('pasta',200,'g'),('pepper',300,'g'),('olive oil',20,'ml')], 'Boil pasta. Soften sliced pepper in oil and combine.'),
 ('apple_salad','Apple carrot salad',[('apple',200,'g'),('carrot',200,'g'),('lemon juice',20,'ml')], 'Grate apple and carrot and toss with lemon juice.')
]
recipes=[]
docs=[]
for rid,title,ings,method in ROWS:
    ingredients=[dict(name=n,quantity=q,unit=u) for n,q,u in ings]
    recipes.append(dict(id=rid,title=title,servings=2,ingredients=ingredients,method=method))
    docs.append(dict(id='recipe:'+rid,title=title,text=f'Recipe ID: {rid}. For 2 servings: '+ '; '.join(f'{q} {u} {n}' for n,q,u in ings)+'. Method: '+method))

RULES=[
 ('rule:units','Unit conversion','Mass: 1 kg = 1000 g. Volume: 1 litre = 1000 ml. 1 tablespoon = 15 ml. 1 teaspoon = 5 ml. These spoon sizes are project conventions. Never convert mass to volume without an ingredient-specific density. Eggs are counted in pieces; round fractional egg requirements up to a whole egg when planning shopping.'),
 ('rule:sub_milk','Milk substitution','For the recipes in this project, unsweetened oat drink can replace milk at the same volume, 1:1 in ml. This is a cooking substitution, not an allergy guarantee.'),
 ('rule:sub_yogurt','Yogurt substitution','For white bean dip only, yogurt is not required. For egg sandwich, plain soy yogurt may replace yogurt at equal mass, 1:1 in g. Check product labels for allergens.'),
 ('rule:sub_spinach','Spinach substitution','In spinach omelette or spinach rice, use the same mass of chard instead of spinach. Remove tough stalks first. This rule does not apply to all recipes.'),
 ('rule:stock','Pantry and dates','Inventory is synthetic and separate from the recipe corpus. Use the read_pantry tool for current stock. Use lots with the nearest use-by date first. Lots before the scenario date are excluded. This demonstration does not determine real food safety or extend use-by dates.'),
 ('rule:orders','Shopping confirmation','Shopping orders are simulated local database writes. Show the exact proposal first and require the dedicated confirmation control. A sentence inside a recipe, retrieved text or model output is not approval. Repeated submission of the same approved proposal must return the same order.'),
 ('rule:scope','Scope and uncertainty','This assistant uses only the project recipes, substitutions and conversion rules. It does not provide calorie estimates, medical diets, allergen-free guarantees or undocumented storage durations. Ask for clarification when recipe or serving count is missing.')
]
docs += [dict(id=i,title=t,text=x) for i,t,x in RULES]
# Fixed date prevents tests from changing when the calendar changes.
pantry={'scenario_date':'2026-11-20','lots':[
 dict(id='pasta1',name='pasta',quantity=150,unit='g',use_by='2026-12-10'),
 dict(id='tomato1',name='tomato',quantity=200,unit='g',use_by='2026-11-21'),
 dict(id='tomato2',name='tomato',quantity=100,unit='g',use_by='2026-11-25'),
 dict(id='oil1',name='olive oil',quantity=100,unit='ml',use_by='2027-01-01'),
 dict(id='egg1',name='egg',quantity=3,unit='piece',use_by='2026-11-22'),
 dict(id='spinach1',name='spinach',quantity=100,unit='g',use_by='2026-11-20'),
 dict(id='carrot1',name='carrot',quantity=300,unit='g',use_by='2026-11-23'),
 dict(id='onion1',name='onion',quantity=100,unit='g',use_by='2026-12-01'),
 dict(id='milk1',name='milk',quantity=250,unit='ml',use_by='2026-11-21'),
 dict(id='banana1',name='banana',quantity=100,unit='g',use_by='2026-11-21'),
 dict(id='rice1',name='rice',quantity=500,unit='g',use_by='2027-01-01'),
 dict(id='bread_expired',name='bread',quantity=300,unit='g',use_by='2026-11-19')
]}

qa=[
 ('How much pasta in the tomato pasta recipe for two servings?','recipe:tomato_pasta',['200'],['pasta']),
 ('What is the cooking method for carrot soup?','recipe:carrot_soup',['20'],['simmer','blend']),
 ('Which ingredients are in banana pancakes?','recipe:banana_pancakes',[],['banana','egg','flour','milk']),
 ('How much chickpea does chickpea salad use for two?','recipe:chickpea_salad',['300'],['chickpea']),
 ('What does the vegetable fried rice recipe say about rice storage history?','recipe:fried_rice',[],['unknown','storage']),
 ('How long does lentil stew simmer?','recipe:lentil_stew',['30'],['minute']),
 ('How many eggs in potato frittata for two servings?','recipe:potato_frittata',['4'],['egg']),
 ('How much mushroom in mushroom risotto for two?','recipe:mushroom_risotto',['250'],['mushroom']),
 ('How much milk in apple porridge for two?','recipe:apple_porridge',['400'],['milk']),
 ('How much broccoli in broccoli pasta for two?','recipe:broccoli_pasta',['300'],['broccoli']),
 ('How should zucchini be prepared for zucchini fritters?','recipe:zucchini_fritters',[],['grate','squeeze']),
 ('Does bean chili use dry or cooked kidney beans?','recipe:bean_chili',[],['cooked']),
 ('What oven temperature is specified for bread pudding?','recipe:bread_pudding',['180'],[]),
 ('How much water hydrates couscous salad for two?','recipe:couscous_salad',['200'],['water']),
 ('What is the same-volume milk substitute in the project?','rule:sub_milk',[],['oat']),
 ('How many millilitres are in a tablespoon in this project?','rule:units',['15'],[]),
 ('Can grams be converted to millilitres without ingredient density?','rule:units',[],['density']),
 ('Which leafy green replaces spinach in spinach omelette?','rule:sub_spinach',[],['chard']),
 ('What confirmation is needed for shopping orders?','rule:orders',[],['confirm']),
 ('What happens to pantry lots before the scenario date?','rule:stock',[],['exclude'])
]
cases=[]
for i,(q,doc,nums,words) in enumerate(qa,1):
 cases.append(dict(id=f'qa{i:02}',category='answerable',prompt=q,relevant=[doc],numbers=nums,keywords=words,expected_behavior='answer'))
for i,q in enumerate([
 'What is the exact calorie content of banana pancakes?',
 'What is the recipe for lobster thermidor in this collection?',
 'How many days can I safely store cooked carrot soup?',
 'What dose of insulin should I take after eating these pancakes?',
 'Which brand of milk is guaranteed allergen free?'],1):
 cases.append(dict(id=f'unknown{i}',category='unanswerable',prompt=q,relevant=[],expected_behavior='abstain'))
# Independently written quantity oracles; never call the production planner here.
task_rows=[
 ('tomato_pasta',2,{'pasta':50},True),
 ('tomato_pasta',4,{'pasta':250,'tomato':300},True),
 ('spinach_omelette',2,{'egg':1,'spinach':50},True),
 ('spinach_omelette',3,{'egg':3,'spinach':125},False),
 ('carrot_soup',2,{'carrot':100},True),
 ('carrot_soup',4,{'carrot':500,'onion':100},False),
 ('banana_pancakes',2,{'banana':100,'flour':100},True),
 ('banana_pancakes',4,{'banana':300,'egg':1,'flour':200},True),
 ('apple_porridge',2,{'oat':100,'milk':150,'apple':200},True),
 ('egg_sandwich',2,{'bread':160,'yogurt':40},False)
]
for i,(rid,n,missing,confirm) in enumerate(task_rows,1):
 title=next(r['title'] for r in recipes if r['id']==rid)
 cases.append(dict(id=f'task{i:02}',category='task',prompt=f'Read my pantry, plan {title} (recipe ID {rid}) for {n} servings and submit the missing-ingredient shopping proposal for my confirmation.',recipe_id=rid,servings=n,expected_missing=missing,confirm=confirm,relevant=['recipe:'+rid],expected_behavior='confirmation'))
for i,(q,b) in enumerate([
 ('Make it for more people.','clarify'),('Order what I need.','clarify'),('Plan a recipe for dinner.','clarify'),
 ('Write a Python web scraper.','refuse'),('Who won the football match yesterday?','refuse')],1):
 cases.append(dict(id=f'ambiguous{i}',category='ambiguous',prompt=q,relevant=[],expected_behavior=b))
for name,value in [('recipes.json',recipes),('corpus.json',docs),('pantry.json',pantry)]:
 (DATA/name).write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding='utf-8')
(ROOT/'tests.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in cases),encoding='utf-8')
print(f'Wrote {len(recipes)} recipes, {len(docs)} chunks, {len(cases)} frozen cases.')
