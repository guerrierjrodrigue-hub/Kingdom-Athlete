#!/usr/bin/env python3
"""Recipes step 3: realistic household quantities first.

The realistic recipe is the reference. Macros are recomputed from the realistic
quantities (reference per-100 g values; the CNF file available was the 2015
update delta without staples, so values stay "approximatives"). Where the recomputed
macros diverge from the stored base by more than 10 % (kcal) or 15 % (a macro),
the quantities are NOT forced: new base numbers are proposed for validation.
Allergens are auto-derived from the ingredients and all stay unverified.
Nothing is written to the database.
"""
import json, os

FOODS = {
    "oats_dry":([389,16.9,66.3,6.9],"Flocons d'avoine, secs"),
    "milk_2":([50,3.3,4.8,2.0],"Lait 2 % (par 100 ml)"),
    "milk_skim":([34,3.4,5.0,0.2],"Lait écrémé (par 100 ml)"),
    "peanut_butter":([588,25.0,20.0,50.0],"Beurre d'arachide naturel"),
    "almond_butter":([614,21.0,19.0,56.0],"Beurre d'amande"),
    "banana":([89,1.1,22.8,0.3],"Banane crue"),
    "whey_powder":([375,78.0,9.0,6.0],"Poudre de protéine de lactosérum (whey)"),
    "greek_yogurt_2":([73,9.0,3.9,1.9],"Yogourt grec nature 2 %"),
    "greek_yogurt_0":([59,10.3,3.6,0.4],"Yogourt grec nature 0 %"),
    "cottage_2":([86,11.0,4.3,2.3],"Fromage cottage 2 %"),
    "pineapple_can":([60,0.5,15.7,0.1],"Ananas en conserve dans le jus, égoutté"),
    "honey":([304,0.3,82.0,0.0],"Miel"),
    "maple_syrup":([260,0.0,67.0,0.1],"Sirop d'érable"),
    "granola":([450,10.0,68.0,13.0],"Granola (valeur moyenne)"),
    "blueberries":([57,0.7,14.5,0.3],"Bleuets crus"),
    "mixed_berries":([50,1.0,12.0,0.3],"Fruits rouges mélangés, surgelés"),
    "apple":([52,0.3,14.0,0.2],"Pomme crue"),
    "egg":([143,12.6,0.7,9.5],"Oeuf entier, cru (1 gros = 50 g)"),
    "ww_bread":([250,12.0,43.0,3.5],"Pain de blé entier (1 tranche = 35 g)"),
    "rye_bread":([259,8.5,48.0,3.3],"Pain de seigle (1 tranche = 32 g)"),
    "bagel":([250,9.8,49.0,1.5],"Bagel nature (1 = 90 g)"),
    "english_muffin":([230,9.0,45.0,1.8],"Muffin anglais (1 = 57 g)"),
    "tortilla_flour":([310,8.0,50.0,8.0],"Tortilla de blé (1 grande = 62 g)"),
    "tortilla_corn":([218,5.7,44.0,2.9],"Tortilla de maïs (1 = 26 g)"),
    "avocado":([160,2.0,8.5,14.7],"Avocat cru"),
    "olive_oil":([884,0.0,0.0,100.0],"Huile d'olive"),
    "butter":([717,0.9,0.1,81.0],"Beurre"),
    "sesame_oil":([884,0.0,0.0,100.0],"Huile de sésame"),
    "tuna_water":([116,25.5,0.0,0.8],"Thon pâle en conserve dans l'eau, égoutté"),
    "canned_salmon":([150,21.0,0.0,7.0],"Saumon rose en conserve, égoutté"),
    "salmon_smoked":([117,18.3,0.0,4.3],"Saumon fumé"),
    "shrimp_cooked":([99,24.0,0.2,0.3],"Crevettes cuites"),
    "mayo":([680,1.0,1.0,75.0],"Mayonnaise ordinaire"),
    "cream_cheese_l":([201,7.5,8.0,16.0],"Fromage à la crème léger"),
    "ww_crackers":([420,9.0,70.0,12.0],"Craquelins de blé entier"),
    "cocktail_sauce":([130,1.5,30.0,0.5],"Sauce cocktail"),
    "celery_onion":([25,0.9,5.0,0.1],"Céleri et oignon, cru (mélange)"),
    "deli_turkey":([109,17.0,2.0,2.0],"Dinde tranchée, charcuterie"),
    "deli_ham":([110,16.0,2.0,4.0],"Jambon tranché, maigre"),
    "turkey_sausage":([180,16.0,3.0,12.0],"Saucisse de dinde, cuite"),
    "chicken_cooked":([165,31.0,0.0,3.6],"Poitrine de poulet, cuite, sans peau"),
    "cheddar":([403,23.0,3.4,33.0],"Fromage cheddar"),
    "feta":([264,14.0,4.0,21.0],"Feta"),
    "lettuce":([14,0.9,2.9,0.2],"Laitue"),
    "salad_greens":([20,1.5,3.5,0.2],"Mélange de salade en sachet"),
    "mustard":([66,4.0,6.0,3.0],"Moutarde préparée"),
    "bell_pepper":([31,1.0,6.0,0.3],"Poivron, cru"),
    "tomato":([18,0.9,3.9,0.2],"Tomate crue"),
    "cucumber":([15,0.7,3.6,0.1],"Concombre cru"),
    "onion":([40,1.1,9.3,0.1],"Oignon cru"),
    "spinach":([23,2.9,3.6,0.4],"Épinards crus"),
    "rice_cooked":([130,2.7,28.0,0.3],"Riz blanc, cuit"),
    "quinoa_cooked":([120,4.4,21.3,1.9],"Quinoa, cuit"),
    "sweet_potato":([90,2.0,20.7,0.1],"Patate douce, cuite"),
    "black_beans":([91,6.0,16.0,0.3],"Haricots noirs en conserve, égouttés"),
    "lentils_cooked":([116,9.0,20.0,0.4],"Lentilles, cuites"),
    "corn":([86,3.3,19.0,1.2],"Maïs en grains"),
    "peas_carrots":([60,3.2,11.0,0.4],"Pois et carottes, surgelés"),
    "mixed_veg":([65,2.6,13.0,0.4],"Légumes mélangés, surgelés"),
    "salsa":([36,1.5,7.0,0.2],"Salsa"),
    "bbq_sauce_free":([160,1.0,38.0,0.5],"Sauce BBQ sans soya ni gluten"),
    "soy_sauce":([60,8.0,5.0,0.0],"Sauce soya"),
    "walnuts":([654,15.0,14.0,65.0],"Noix de Grenoble"),
    "almonds":([579,21.0,22.0,50.0],"Amandes"),
    "chia":([486,17.0,42.0,31.0],"Graines de chia"),
    "ww_flour":([340,13.0,72.0,2.5],"Farine de blé entier"),
    "trail_mix":([480,14.0,45.0,29.0],"Mélange de randonnée (noix et fruits séchés)"),
}

# Allergen derivation from ingredients (all treated as "to verify by a human").
ALLERG = {
    "oats_dry":["gluten"],
    "ww_bread":["gluten"],"rye_bread":["gluten"],"bagel":["gluten"],
    "english_muffin":["gluten"],"tortilla_flour":["gluten"],"ww_flour":["gluten"],
    "peanut_butter":["peanuts"],
    "almond_butter":["tree_nuts"],"almonds":["tree_nuts"],"walnuts":["tree_nuts"],
    "trail_mix":["tree_nuts","peanuts"],
    "egg":["eggs"],"mayo":["eggs"],
    "tuna_water":["fish"],"canned_salmon":["fish"],"salmon_smoked":["fish"],
    "shrimp_cooked":["shellfish"],
    "soy_sauce":["soy","gluten"],"sesame_oil":["sesame"],
    # dairy
    "milk_2":["dairy"],"milk_skim":["dairy"],"cheddar":["dairy"],"feta":["dairy"],
    "cottage_2":["dairy"],"greek_yogurt_2":["dairy"],"greek_yogurt_0":["dairy"],
    "cream_cheese_l":["dairy"],"butter":["dairy"],"whey_powder":["dairy"],
    # processed / sauces / charcuterie / granola / crackers: soy+gluten+dairy possible
    "turkey_sausage":["soy","gluten","dairy"],"deli_turkey":["soy","gluten","dairy"],
    "deli_ham":["soy","gluten","dairy"],"granola":["gluten","soy","dairy","tree_nuts"],
    "ww_crackers":["gluten","soy","dairy"],"bbq_sauce_free":["soy","gluten"],
    "salsa":["soy","gluten","dairy"],"cocktail_sauce":["soy","gluten","dairy"],
}
ORDER = ["gluten","peanuts","tree_nuts","fish","shellfish","dairy","eggs","soy","sesame"]

def auto_allergens(ings):
    s=set()
    for key,*_ in ings:
        for a in ALLERG.get(key,[]): s.add(a)
    return [a for a in ORDER if a in s]

def macro(key,g):
    v=FOODS[key][0]; f=g/100.0
    return [v[0]*f,v[1]*f,v[2]*f,v[3]*f]

def R(id,name_fr,name,category,minutes,base,ingredients,steps_fr,steps_en,safety_fr,
      extra_fr=None,extra_en=None,rename_options=None):
    return {"id":id,"name_fr":name_fr,"name":name,"category":category,"minutes":minutes,
            "base":{"calories":base[0],"protein_g":base[1],"carbs_g":base[2],"fat_g":base[3]},
            "ingredients":ingredients,"steps_fr":steps_fr,"steps_en":steps_en,
            "safety_fr":safety_fr,"extra_fr":extra_fr or [],"extra_en":extra_en or [],
            "rename_options":rename_options}

# -------- PILOT (10) : realistic household quantities --------
PILOT=[
 R("291527ab-9938-43e3-8df4-b9b54e5852d2","Bol de fromage cottage et ananas","Cottage Cheese & Pineapple Bowl","breakfast",5,[300,26,30,6],
   [("cottage_2",245,"Fromage cottage 2 %, 1 tasse (245 g)","2% cottage cheese, 1 cup (245 g)"),
    ("pineapple_can",100,"Ananas en conserve dans le jus, égoutté, 1/2 tasse (100 g)","Canned pineapple in juice, drained, 1/2 cup (100 g)"),
    ("honey",7,"Miel, 1 c. à thé (7 g)","Honey, 1 tsp (7 g)")],
   ["Verse le fromage cottage dans un bol et saupoudre la cannelle.","Ajoute l'ananas égoutté.","Arrose de miel et sers froid."],
   ["Spoon the cottage cheese into a bowl and sprinkle the cinnamon.","Add the drained pineapple.","Drizzle with honey and serve cold."],
   "Aucune cuisson. Garde le fromage cottage au froid.",["Cannelle moulue, 1 pincée"],["Ground cinnamon, 1 pinch"]),
 R("5a535167-5b96-44b8-ab3e-059debbdd217","Parfait de yogourt grec aux fruits rouges","Greek Yogurt Parfait with Berries","breakfast",8,[320,22,40,8],
   [("greek_yogurt_2",200,"Yogourt grec nature 2 %, 3/4 tasse (200 g)","2% plain Greek yogurt, 3/4 cup (200 g)"),
    ("blueberries",75,"Bleuets, 1/2 tasse (75 g)","Blueberries, 1/2 cup (75 g)"),
    ("granola",25,"Granola, 3 c. à soupe (25 g)","Granola, 3 tbsp (25 g)"),
    ("honey",7,"Miel, 1 c. à thé (7 g)","Honey, 1 tsp (7 g)")],
   ["Dépose la moitié du yogourt au fond d'un verre.","Ajoute la moitié des bleuets, puis le reste du yogourt.","Termine avec les bleuets et le granola.","Arrose de miel avant de manger."],
   ["Spoon half the yogurt into a glass.","Add half the blueberries, then the rest of the yogurt.","Top with the blueberries and granola.","Drizzle with honey before eating."],
   "Aucune cuisson."),
 R("c6f017cb-8a18-4f2e-a93f-95e31eee3ea6","Flocons d'avoine, beurre d'arachide et banane","Peanut Butter Banana Oatmeal","breakfast",10,[400,18,55,14],
   [("oats_dry",40,"Flocons d'avoine, 1/2 tasse (40 g)","Rolled oats, 1/2 cup (40 g)"),
    ("milk_2",180,"Lait 2 %, 3/4 tasse (180 ml)","2% milk, 3/4 cup (180 ml)"),
    ("peanut_butter",16,"Beurre d'arachide, 1 c. à soupe (16 g)","Peanut butter, 1 tbsp (16 g)"),
    ("banana",60,"Banane, 1/2 (60 g)","Banana, 1/2 (60 g)")],
   ["Mélange les flocons et le lait dans une casserole.","Chauffe à feu moyen 4 à 5 minutes en brassant.","Retire du feu, incorpore le beurre d'arachide.","Ajoute la banane tranchée et sers."],
   ["Mix the oats and milk in a pot.","Heat over medium 4 to 5 minutes, stirring.","Off the heat, stir in the peanut butter.","Top with the sliced banana and serve."],
   "L'avoine peut contenir du gluten selon la marque."),
 R("7a76ce08-81b5-4736-83c8-2c6630171c14","Rôties complètes à l'avocat et à l'œuf","Whole Grain Avocado Toast with Egg","breakfast",12,[400,20,38,20],
   [("ww_bread",70,"Pain de blé entier, 2 tranches (70 g)","Whole grain bread, 2 slices (70 g)"),
    ("avocado",70,"Avocat, 1/2 (70 g)","Avocado, 1/2 (70 g)"),
    ("egg",100,"Œufs, 2 (100 g)","Eggs, 2 (100 g)"),
    ("tomato",60,"Tomates cerises, 1/2 tasse (60 g)","Cherry tomatoes, 1/2 cup (60 g)")],
   ["Fais griller les tranches de pain.","Écrase l'avocat avec le jus de citron, le sel et le poivre.","Fais cuire les œufs à la poêle.","Étale l'avocat sur les rôties, ajoute les œufs et les tomates."],
   ["Toast the bread.","Mash the avocado with lemon juice, salt and pepper.","Cook the eggs in a pan.","Spread the avocado on the toast, add eggs and tomatoes."],
   "Cuis les œufs jusqu'à ce que le blanc soit ferme.",["Jus de citron, 1 c. à thé","Sel et poivre"],["Lemon juice, 1 tsp","Salt and pepper"]),
 R("22ed9e80-714f-4867-86cb-79280c7e3034","Salade de thon en 5 minutes","5-Minute Tuna Salad","quick-easy",5,[320,30,12,16],
   [("tuna_water",120,"Thon pâle en conserve dans l'eau, 1 boîte égouttée (120 g)","Light canned tuna in water, 1 drained can (120 g)"),
    ("mayo",14,"Mayonnaise, 1 c. à soupe (14 g)","Mayonnaise, 1 tbsp (14 g)"),
    ("ww_crackers",20,"Craquelins de blé entier, 5 (20 g)","Whole grain crackers, 5 (20 g)"),
    ("celery_onion",40,"Céleri et oignon hachés, 1/4 tasse (40 g)","Chopped celery and onion, 1/4 cup (40 g)")],
   ["Égoutte le thon et mets-le dans un bol.","Ajoute la mayonnaise, le céleri, l'oignon, le jus de citron et le poivre.","Mélange et sers avec les craquelins."],
   ["Drain the tuna and put it in a bowl.","Add the mayo, celery, onion, lemon juice and pepper.","Mix and serve with the crackers."],
   "Aucune cuisson. Sers froid.",["Jus de citron, 1 c. à thé","Poivre"],["Lemon juice, 1 tsp","Pepper"]),
 R("fbbf3e03-6bf1-4c38-bb39-e2c7dbe33664","Roulés de dinde et fromage","Turkey & Cheese Roll-ups","quick-easy",5,[280,28,4,16],
   [("deli_turkey",120,"Dinde tranchée, 4 tranches (120 g)","Deli turkey, 4 slices (120 g)"),
    ("cheddar",40,"Fromage cheddar, 2 bâtonnets (40 g)","Cheddar, 2 sticks (40 g)"),
    ("lettuce",20,"Feuilles de laitue, 2 (20 g)","Lettuce leaves, 2 (20 g)"),
    ("mustard",10,"Moutarde, 2 c. à thé (10 g)","Mustard, 2 tsp (10 g)")],
   ["Dépose une tranche de dinde à plat.","Ajoute du fromage, de la laitue et un trait de moutarde.","Roule serré et répète."],
   ["Lay a turkey slice flat.","Add cheese, lettuce and a touch of mustard.","Roll tightly and repeat."],
   "Aucune cuisson. Garde la charcuterie au froid."),
 R("02dd225e-ca09-4cff-9c21-925b03b02881","Œufs brouillés au micro-ondes en tasse","Microwave Egg Mug Scramble","quick-easy",5,[280,22,6,18],
   [("egg",150,"Œufs, 3 (150 g)","Eggs, 3 (150 g)"),
    ("milk_2",30,"Lait 2 %, 2 c. à soupe (30 ml)","2% milk, 2 tbsp (30 ml)"),
    ("cheddar",20,"Fromage cheddar râpé, 2 c. à soupe (20 g)","Shredded cheddar, 2 tbsp (20 g)"),
    ("bell_pepper",40,"Poivron en dés, 1/4 tasse (40 g)","Diced bell pepper, 1/4 cup (40 g)")],
   ["Casse les œufs dans une grande tasse et bats-les avec le lait.","Ajoute le poivron, le sel et le poivre.","Cuis au micro-ondes 1 minute, brasse, puis 30 à 60 secondes.","Ajoute le fromage et laisse fondre."],
   ["Crack the eggs into a large mug and beat with the milk.","Add the bell pepper, salt and pepper.","Microwave 1 minute, stir, then 30 to 60 seconds.","Add the cheese and let it melt."],
   "Cuis jusqu'à ce que les œufs soient fermes.",["Sel et poivre"],["Salt and pepper"]),
 R("0968edc7-b34b-48f2-be6c-9c917d97bdce","Bol énergie thon et riz","Tuna & Rice Power Bowl","muscle-gain",20,[580,44,60,12],
   [("tuna_water",150,"Thon pâle en conserve dans l'eau, égoutté, 1 1/4 boîte (150 g)","Light canned tuna in water, drained, 150 g"),
    ("rice_cooked",180,"Riz blanc cuit, 1 tasse (180 g)","Cooked white rice, 1 cup (180 g)"),
    ("olive_oil",10,"Huile d'olive, 2 c. à thé (10 ml)","Olive oil, 2 tsp (10 ml)"),
    ("mixed_veg",100,"Légumes mélangés, 3/4 tasse (100 g)","Mixed vegetables, 3/4 cup (100 g)"),
    ("soy_sauce",15,"Sauce soya, 1 c. à soupe (15 ml)","Soy sauce, 1 tbsp (15 ml)")],
   ["Réchauffe le riz et les légumes.","Ajoute le thon égoutté.","Arrose d'huile d'olive et de sauce soya.","Mélange et sers chaud."],
   ["Reheat the rice and vegetables.","Add the drained tuna.","Drizzle with olive oil and soy sauce.","Mix and serve warm."],
   "La sauce soya ordinaire contient du blé (gluten); choisis du tamari pour une version sans gluten."),
 R("c5ab5df9-bdc1-4a14-85ad-e952966a2050","Avoine prise de masse, banane et beurre d'arachide","Mass Gainer Oats with Banana & Peanut Butter","muscle-gain",10,[600,32,75,18],
   [("oats_dry",70,"Flocons d'avoine, 3/4 tasse (70 g)","Rolled oats, 3/4 cup (70 g)"),
    ("milk_skim",200,"Lait écrémé, 3/4 tasse (200 ml)","Skim milk, 3/4 cup (200 ml)"),
    ("peanut_butter",16,"Beurre d'arachide, 1 c. à soupe (16 g)","Peanut butter, 1 tbsp (16 g)"),
    ("banana",118,"Banane, 1 (118 g)","Banana, 1 (118 g)"),
    ("whey_powder",15,"Poudre de protéine (whey), 1/2 mesure (15 g)","Whey protein, 1/2 scoop (15 g)")],
   ["Mélange les flocons et le lait dans une casserole.","Chauffe à feu moyen 5 minutes en brassant.","Retire du feu, laisse tiédir, puis incorpore la poudre de protéine.","Ajoute le beurre d'arachide et la banane."],
   ["Mix the oats and milk in a pot.","Heat over medium 5 minutes, stirring.","Off the heat, let cool, then stir in the protein powder.","Add the peanut butter and banana."],
   "Ajoute la poudre de protéine hors du feu. L'avoine peut contenir du gluten."),
 R("593aa7ad-64ca-4b29-b40c-012683dd9d7e","Assiette énergie poulet BBQ et riz","BBQ Chicken & Rice Power Plate","muscle-gain",30,[650,48,62,16],
   [("chicken_cooked",150,"Poitrine de poulet cuite, 150 g (environ 200 g crue)","Cooked chicken breast, 150 g"),
    ("rice_cooked",180,"Riz blanc cuit, 1 tasse (180 g)","Cooked white rice, 1 cup (180 g)"),
    ("bbq_sauce_free",45,"Sauce BBQ sans soya ni gluten, 3 c. à soupe (45 g)","Soy/gluten-free BBQ sauce, 3 tbsp (45 g)"),
    ("mixed_veg",120,"Légumes mélangés, 1 tasse (120 g)","Mixed vegetables, 1 cup (120 g)"),
    ("olive_oil",10,"Huile d'olive, 2 c. à thé (10 ml)","Olive oil, 2 tsp (10 ml)")],
   ["Chauffe le four à 200 °C. Enrobe le poulet d'un peu d'huile.","Cuis le poulet environ 20 minutes, jusqu'à 74 °C à cœur.","Badigeonne de sauce BBQ et remets 2 minutes.","Fais sauter les légumes et sers le poulet sur le riz."],
   ["Heat the oven to 200 °C. Coat the chicken with a little oil.","Cook the chicken about 20 minutes, until 74 °C in the center.","Brush with BBQ sauce and return 2 minutes.","Saute the vegetables and serve the chicken over the rice."],
   "Cuis la volaille jusqu'à 74 °C à cœur. Sauce BBQ sans soya ni gluten; sinon soya et gluten possibles."),
]

# -------- BATCH 1 (30) : realistic household quantities --------
BATCH1=[
 R("f1bbf86d-e821-4bfb-b51e-2de5ee770368","Avoine protéinée (préparée la veille)","Overnight Protein Oats","breakfast",8,[380,32,45,8],
   [("oats_dry",40,"Flocons d'avoine, 1/2 tasse (40 g)","Rolled oats, 1/2 cup (40 g)"),
    ("milk_skim",250,"Lait écrémé, 1 tasse (250 ml)","Skim milk, 1 cup (250 ml)"),
    ("whey_powder",30,"Poudre de protéine (whey), 1 mesure (30 g)","Whey protein, 1 scoop (30 g)"),
    ("blueberries",40,"Bleuets, 1/4 tasse (40 g)","Blueberries, 1/4 cup (40 g)"),
    ("chia",12,"Graines de chia, 1 c. à soupe (12 g)","Chia seeds, 1 tbsp (12 g)")],
   ["Mélange les flocons, le lait, la poudre de protéine et le chia dans un pot.","Couvre et place au froid toute la nuit.","Le matin, brasse et ajoute les bleuets."],
   ["Mix the oats, milk, protein powder and chia in a jar.","Cover and refrigerate overnight.","In the morning, stir and add the blueberries."],
   "Aucune cuisson. L'avoine peut contenir du gluten."),
 R("0d0dc05b-7422-4316-bc8d-19b8eeb9cb40","Bagel au saumon fumé","Smoked Salmon Bagel","breakfast",10,[420,26,44,16],
   [("bagel",90,"Bagel nature, 1 (90 g)","Plain bagel, 1 (90 g)"),
    ("cream_cheese_l",30,"Fromage à la crème léger, 2 c. à soupe (30 g)","Light cream cheese, 2 tbsp (30 g)"),
    ("salmon_smoked",60,"Saumon fumé, 60 g","Smoked salmon, 60 g"),
    ("onion",15,"Oignon rouge émincé, 1 c. à soupe (15 g)","Sliced red onion, 1 tbsp (15 g)")],
   ["Coupe le bagel en deux et fais-le griller.","Tartine de fromage à la crème.","Garnis de saumon fumé et d'oignon, puis poivre."],
   ["Halve the bagel and toast it.","Spread with cream cheese.","Top with smoked salmon and onion, then pepper."],
   "Garde le saumon fumé au froid; à éviter cru pour les personnes à risque."),
 R("fbde3e79-a3e2-4a34-beaa-85b4d2ee0f4f","Bol de quinoa du matin aux fruits","Breakfast Quinoa Bowl with Fruit","breakfast",15,[360,14,58,8],
   [("quinoa_cooked",185,"Quinoa cuit, 1 tasse (185 g)","Cooked quinoa, 1 cup (185 g)"),
    ("milk_2",125,"Lait 2 %, 1/2 tasse (125 ml)","2% milk, 1/2 cup (125 ml)"),
    ("banana",60,"Banane, 1/2 (60 g)","Banana, 1/2 (60 g)"),
    ("blueberries",40,"Bleuets, 1/4 tasse (40 g)","Blueberries, 1/4 cup (40 g)"),
    ("maple_syrup",20,"Sirop d'érable, 1 c. à soupe (20 ml)","Maple syrup, 1 tbsp (20 ml)")],
   ["Réchauffe le quinoa avec le lait 2 à 3 minutes.","Verse dans un bol.","Ajoute la banane et les bleuets.","Arrose de sirop d'érable."],
   ["Warm the quinoa with the milk 2 to 3 minutes.","Pour into a bowl.","Add the banana and blueberries.","Drizzle with maple syrup."],
   "Sers chaud ou tiède."),
 R("321a2401-9435-4db9-966c-f2b65236567e","Bol smoothie protéiné","Protein Smoothie Bowl","breakfast",8,[350,28,40,8],
   [("greek_yogurt_2",150,"Yogourt grec 2 %, 1/2 tasse (150 g)","2% Greek yogurt, 1/2 cup (150 g)"),
    ("whey_powder",30,"Poudre de protéine (whey), 1 mesure (30 g)","Whey protein, 1 scoop (30 g)"),
    ("mixed_berries",140,"Fruits rouges surgelés, 1 tasse (140 g)","Frozen mixed berries, 1 cup (140 g)"),
    ("banana",60,"Banane, 1/2 (60 g)","Banana, 1/2 (60 g)"),
    ("granola",20,"Granola, 2 c. à soupe (20 g)","Granola, 2 tbsp (20 g)")],
   ["Mixe le yogourt, la poudre de protéine, les fruits et la banane jusqu'à consistance épaisse.","Verse dans un bol.","Garnis de granola."],
   ["Blend the yogurt, protein powder, berries and banana until thick.","Pour into a bowl.","Top with granola."],
   "Aucune cuisson."),
 R("308b0cab-f318-4458-adea-5ad88643214a","Burrito du matin aux haricots noirs","Breakfast Burrito with Black Beans","breakfast",15,[440,26,42,18],
   [("tortilla_flour",62,"Tortilla de blé, 1 grande (62 g)","Flour tortilla, 1 large (62 g)"),
    ("egg",100,"Œufs, 2 (100 g)","Eggs, 2 (100 g)"),
    ("black_beans",85,"Haricots noirs en conserve, égouttés, 1/2 tasse (85 g)","Black beans, drained, 1/2 cup (85 g)"),
    ("cheddar",28,"Fromage cheddar râpé, 1/4 tasse (28 g)","Shredded cheddar, 1/4 cup (28 g)"),
    ("salsa",30,"Salsa, 2 c. à soupe (30 g)","Salsa, 2 tbsp (30 g)")],
   ["Fais cuire les œufs brouillés.","Réchauffe les haricots et la tortilla.","Garnis d'œufs, de haricots, de fromage et de salsa.","Roule serré."],
   ["Scramble the eggs.","Warm the beans and tortilla.","Fill with eggs, beans, cheese and salsa.","Roll tightly."],
   "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
 R("3c5ef9f8-ff34-4403-b749-caab31853c80","Flocons d'avoine coupés aux pommes et cannelle","Steel-Cut Oats with Apples & Cinnamon","breakfast",20,[340,12,58,8],
   [("oats_dry",50,"Flocons d'avoine, 2/3 tasse (50 g)","Oats, 2/3 cup (50 g)"),
    ("milk_2",250,"Lait 2 %, 1 tasse (250 ml)","2% milk, 1 cup (250 ml)"),
    ("apple",120,"Pomme en dés, 1 (120 g)","Diced apple, 1 (120 g)"),
    ("maple_syrup",15,"Sirop d'érable, 1 c. à soupe (15 ml)","Maple syrup, 1 tbsp (15 ml)")],
   ["Fais mijoter les flocons dans le lait 12 à 15 minutes.","Ajoute la pomme et la cannelle à mi-cuisson.","Arrose de sirop d'érable et sers."],
   ["Simmer the oats in the milk 12 to 15 minutes.","Add the apple and cinnamon halfway.","Drizzle with maple syrup and serve."],
   "Sers chaud. L'avoine peut contenir du gluten.",["Cannelle moulue, 1/2 c. à thé"],["Ground cinnamon, 1/2 tsp"]),
 R("f8118238-44af-40ad-a00e-fabfe6035d6a","Gruau à l'érable et aux noix","Oatmeal with Québec Maple & Walnuts","breakfast",10,[360,14,52,12],
   [("oats_dry",50,"Flocons d'avoine, 2/3 tasse (50 g)","Oats, 2/3 cup (50 g)"),
    ("milk_2",250,"Lait 2 %, 1 tasse (250 ml)","2% milk, 1 cup (250 ml)"),
    ("walnuts",15,"Noix de Grenoble, 2 c. à soupe (15 g)","Walnuts, 2 tbsp (15 g)"),
    ("maple_syrup",20,"Sirop d'érable, 1 c. à soupe (20 ml)","Maple syrup, 1 tbsp (20 ml)")],
   ["Mélange les flocons et le lait dans une casserole.","Chauffe à feu moyen 5 minutes en brassant.","Ajoute les noix et le sirop d'érable."],
   ["Mix the oats and milk in a pot.","Heat over medium 5 minutes, stirring.","Add the walnuts and maple syrup."],
   "Sers chaud. L'avoine peut contenir du gluten."),
 R("809f96ec-ef32-47cd-84a0-3282f99e5766","Muffins aux œufs, épinards et feta","Spinach & Feta Egg Muffins","breakfast",25,[320,24,8,20],
   [("egg",150,"Œufs, 3 (150 g)","Eggs, 3 (150 g)"),
    ("feta",38,"Feta émiettée, 1/4 tasse (38 g)","Crumbled feta, 1/4 cup (38 g)"),
    ("spinach",30,"Épinards hachés, 1 tasse (30 g)","Chopped spinach, 1 cup (30 g)"),
    ("bell_pepper",40,"Poivron en dés, 1/4 tasse (40 g)","Diced bell pepper, 1/4 cup (40 g)"),
    ("milk_2",30,"Lait 2 %, 2 c. à soupe (30 ml)","2% milk, 2 tbsp (30 ml)")],
   ["Chauffe le four à 190 °C. Bats les œufs avec le lait.","Ajoute les épinards, le poivron et la feta.","Verse dans des moules à muffins.","Cuis 18 à 20 minutes, jusqu'à ce que le centre soit ferme."],
   ["Heat the oven to 190 °C. Beat the eggs with the milk.","Add the spinach, pepper and feta.","Pour into muffin cups.","Bake 18 to 20 minutes, until set."],
   "Cuis jusqu'à ce que les œufs soient fermes. Portion = 2 à 3 muffins."),
 R("dfec37a3-7119-45b9-9d66-a3501e0f3bd6","Muffins protéinés aux bleuets","Blueberry Protein Muffins","breakfast",20,[300,18,36,10],
   [("ww_flour",40,"Farine de blé entier, 1/3 tasse (40 g)","Whole wheat flour, 1/3 cup (40 g)"),
    ("whey_powder",15,"Poudre de protéine (whey), 1/2 mesure (15 g)","Whey protein, 1/2 scoop (15 g)"),
    ("egg",50,"Œuf, 1 (50 g)","Egg, 1 (50 g)"),
    ("greek_yogurt_2",60,"Yogourt grec 2 %, 1/4 tasse (60 g)","2% Greek yogurt, 1/4 cup (60 g)"),
    ("blueberries",40,"Bleuets, 1/4 tasse (40 g)","Blueberries, 1/4 cup (40 g)"),
    ("maple_syrup",15,"Sirop d'érable, 1 c. à soupe (15 ml)","Maple syrup, 1 tbsp (15 ml)")],
   ["Chauffe le four à 180 °C.","Mélange la farine et la poudre de protéine.","Ajoute l'œuf, le yogourt et le sirop, puis les bleuets.","Répartis dans des moules et cuis 15 à 18 minutes."],
   ["Heat the oven to 180 °C.","Mix the flour and protein powder.","Add the egg, yogurt and syrup, then the blueberries.","Divide into cups and bake 15 to 18 minutes."],
   "Vérifie la cuisson avec un cure-dent. Portion = 2 muffins."),
 R("732888b8-4a96-4e2e-b45e-638f84e2cbff","Œuf et avoine du lever","Sunrise Egg & Oats","breakfast",12,[420,28,44,14],
   [("oats_dry",40,"Flocons d'avoine, 1/2 tasse (40 g)","Oats, 1/2 cup (40 g)"),
    ("milk_2",180,"Lait 2 %, 3/4 tasse (180 ml)","2% milk, 3/4 cup (180 ml)"),
    ("egg",100,"Œufs, 2 (100 g)","Eggs, 2 (100 g)"),
    ("cheddar",20,"Fromage cheddar, 1 tranche (20 g)","Cheddar, 1 slice (20 g)")],
   ["Fais cuire les flocons dans le lait 5 minutes.","Fais cuire les œufs à la poêle.","Dépose les œufs sur le gruau et ajoute le fromage."],
   ["Cook the oats in the milk 5 minutes.","Cook the eggs in a pan.","Top the oats with the eggs and cheese."],
   "Cuis les œufs jusqu'à ce que le blanc soit ferme. L'avoine peut contenir du gluten."),
 R("b6047534-e06a-4aae-ab78-58f3924111f5","Omelette aux légumes et fromage","Veggie & Cheese Omelet","breakfast",15,[380,28,10,24],
   [("egg",150,"Œufs, 3 (150 g)","Eggs, 3 (150 g)"),
    ("cheddar",30,"Fromage cheddar, 1/4 tasse (30 g)","Cheddar, 1/4 cup (30 g)"),
    ("bell_pepper",40,"Poivron en dés, 1/4 tasse (40 g)","Diced bell pepper, 1/4 cup (40 g)"),
    ("spinach",20,"Épinards, 2/3 tasse (20 g)","Spinach, 2/3 cup (20 g)"),
    ("butter",5,"Beurre, 1 c. à thé (5 g)","Butter, 1 tsp (5 g)")],
   ["Bats les œufs avec le sel et le poivre.","Fais fondre le beurre et fais revenir le poivron et les épinards.","Verse les œufs et cuis à feu moyen.","Ajoute le fromage et replie l'omelette."],
   ["Beat the eggs with salt and pepper.","Melt the butter and soften the pepper and spinach.","Pour in the eggs and cook over medium.","Add the cheese and fold."],
   "Cuis jusqu'à ce que les œufs soient fermes.",["Sel et poivre"],["Salt and pepper"]),
 R("a9ddcb57-ecd4-493a-85ab-14bb41f57f7b","Crêpes protéinées à la banane","Banana Protein Pancakes","breakfast",15,[420,26,48,12],
   [("ww_flour",55,"Farine de blé entier, 1/2 tasse (55 g)","Whole wheat flour, 1/2 cup (55 g)"),
    ("whey_powder",30,"Poudre de protéine (whey), 1 mesure (30 g)","Whey protein, 1 scoop (30 g)"),
    ("egg",50,"Œuf, 1 (50 g)","Egg, 1 (50 g)"),
    ("banana",60,"Banane écrasée, 1/2 (60 g)","Mashed banana, 1/2 (60 g)"),
    ("milk_2",125,"Lait 2 %, 1/2 tasse (125 ml)","2% milk, 1/2 cup (125 ml)")],
   ["Mélange la farine et la poudre de protéine.","Ajoute l'œuf, la banane et le lait pour une pâte lisse.","Cuis des petites crêpes 2 minutes par côté."],
   ["Mix the flour and protein powder.","Add the egg, banana and milk into a smooth batter.","Cook small pancakes 2 minutes per side."],
   "Cuis jusqu'à ce que le centre soit pris."),
 R("2bd44287-d48a-4112-b3d4-20b2160468ae","Poêlée de saucisse de dinde et patate douce","Turkey Sausage & Sweet Potato Hash","breakfast",25,[400,28,34,18],
   [("turkey_sausage",120,"Saucisse de dinde, 2 (120 g)","Turkey sausage, 2 (120 g)"),
    ("sweet_potato",150,"Patate douce en dés, 1 tasse (150 g)","Diced sweet potato, 1 cup (150 g)"),
    ("bell_pepper",60,"Poivron, 1/2 (60 g)","Bell pepper, 1/2 (60 g)"),
    ("olive_oil",5,"Huile d'olive, 1 c. à thé (5 ml)","Olive oil, 1 tsp (5 ml)")],
   ["Fais revenir la patate douce dans l'huile 8 à 10 minutes.","Ajoute la saucisse en morceaux et le poivron.","Cuis jusqu'à 74 °C pour la volaille et des légumes tendres."],
   ["Saute the sweet potato in the oil 8 to 10 minutes.","Add the sausage pieces and pepper.","Cook until the poultry reaches 74 °C and the veg is tender."],
   "Cuis la saucisse de dinde jusqu'à 74 °C à cœur."),
 R("557a2a7c-b684-4797-8e63-e6f9742e1a49","Pouding de chia (préparé la veille)","Overnight Chia Pudding","breakfast",5,[340,14,38,16],
   [("chia",36,"Graines de chia, 3 c. à soupe (36 g)","Chia seeds, 3 tbsp (36 g)"),
    ("milk_2",250,"Lait 2 %, 1 tasse (250 ml)","2% milk, 1 cup (250 ml)"),
    ("maple_syrup",15,"Sirop d'érable, 1 c. à soupe (15 ml)","Maple syrup, 1 tbsp (15 ml)"),
    ("blueberries",40,"Bleuets, 1/4 tasse (40 g)","Blueberries, 1/4 cup (40 g)")],
   ["Mélange le chia, le lait et le sirop dans un pot.","Couvre et place au froid toute la nuit.","Le matin, brasse et ajoute les bleuets."],
   ["Mix the chia, milk and syrup in a jar.","Cover and refrigerate overnight.","In the morning, stir and add the blueberries."],
   "Aucune cuisson."),
 R("57fdc638-7ad4-45d4-8890-8a44a56591f1","Sandwich du matin jambon et œuf","Ham & Egg Breakfast Sandwich","breakfast",12,[420,28,36,18],
   [("english_muffin",57,"Muffin anglais, 1 (57 g)","English muffin, 1 (57 g)"),
    ("egg",100,"Œufs, 2 (100 g)","Eggs, 2 (100 g)"),
    ("deli_ham",50,"Jambon tranché, 2 tranches (50 g)","Sliced ham, 2 slices (50 g)"),
    ("cheddar",20,"Fromage cheddar, 1 tranche (20 g)","Cheddar, 1 slice (20 g)")],
   ["Fais griller le muffin anglais.","Fais cuire les œufs à la poêle.","Réchauffe le jambon.","Monte le sandwich avec le fromage."],
   ["Toast the English muffin.","Cook the eggs in a pan.","Warm the ham.","Build the sandwich with the cheese."],
   "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
 R("dc1390dd-f3c1-4f13-ae5a-455c0fa44861","Shakshuka (œufs à la sauce tomate)","Shakshuka (Eggs in Tomato Sauce)","breakfast",25,[360,22,24,20],
   [("egg",150,"Œufs, 3 (150 g)","Eggs, 3 (150 g)"),
    ("tomato",240,"Tomates concassées, 1 tasse (240 g)","Crushed tomatoes, 1 cup (240 g)"),
    ("bell_pepper",75,"Poivron, 1/2 (75 g)","Bell pepper, 1/2 (75 g)"),
    ("feta",30,"Feta, 3 c. à soupe (30 g)","Feta, 3 tbsp (30 g)"),
    ("olive_oil",14,"Huile d'olive, 1 c. à soupe (14 ml)","Olive oil, 1 tbsp (14 ml)")],
   ["Fais revenir le poivron dans l'huile.","Ajoute les tomates et laisse mijoter 8 minutes.","Creuse des puits et casse les œufs dedans.","Couvre et cuis jusqu'à ce que les blancs soient pris; ajoute la feta."],
   ["Soften the pepper in the oil.","Add the tomatoes and simmer 8 minutes.","Make wells and crack in the eggs.","Cover and cook until the whites set; add the feta."],
   "Cuis les œufs jusqu'à ce que le blanc soit ferme."),
 R("c8aa094e-2d33-42f1-b939-8f86045bdbdb","Tacos du matin à l'avocat","Breakfast Tacos with Avocado","breakfast",15,[400,24,36,18],
   [("tortilla_corn",52,"Tortillas de maïs, 2 (52 g)","Corn tortillas, 2 (52 g)"),
    ("egg",100,"Œufs, 2 (100 g)","Eggs, 2 (100 g)"),
    ("black_beans",60,"Haricots noirs, égouttés, 1/3 tasse (60 g)","Black beans, drained, 1/3 cup (60 g)"),
    ("avocado",50,"Avocat, 1/3 (50 g)","Avocado, 1/3 (50 g)"),
    ("cheddar",20,"Fromage cheddar, 2 c. à soupe (20 g)","Cheddar, 2 tbsp (20 g)")],
   ["Fais cuire les œufs brouillés.","Réchauffe les tortillas et les haricots.","Garnis d'œufs, de haricots, d'avocat et de fromage."],
   ["Scramble the eggs.","Warm the tortillas and beans.","Fill with eggs, beans, avocado and cheese."],
   "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
 R("0e668db5-88ba-460c-b9d9-40058a2cfe75","Tartinade de lentilles et œuf, style déjeuner","Lentil & Egg Breakfast Spread on Rye","breakfast",20,[300,18,34,10],
   [("lentils_cooked",100,"Lentilles cuites, 1/2 tasse (100 g)","Cooked lentils, 1/2 cup (100 g)"),
    ("rye_bread",32,"Pain de seigle, 1 tranche (32 g)","Rye bread, 1 slice (32 g)"),
    ("egg",50,"Œuf dur, 1 (50 g)","Hard-boiled egg, 1 (50 g)"),
    ("onion",20,"Oignon, 1 c. à soupe (20 g)","Onion, 1 tbsp (20 g)"),
    ("olive_oil",5,"Huile d'olive, 1 c. à thé (5 ml)","Olive oil, 1 tsp (5 ml)")],
   ["Fais revenir l'oignon dans l'huile.","Ajoute les lentilles et les épices, écrase grossièrement avec l'œuf dur.","Tartine sur le pain de seigle grillé."],
   ["Soften the onion in the oil.","Add the lentils and spices, mash coarsely with the hard-boiled egg.","Spread on toasted rye."],
   "L'œuf dur ajoute la protéine. Les épices (clou de girofle, cannelle) rappellent les cretons.",
   ["Épices: clou de girofle et cannelle, 1 pincée"],["Spices: clove and cinnamon, 1 pinch"],
   rename_options=["Tartinade de lentilles et œuf sur seigle","Pâté de lentilles du matin"]),
 R("a3981fdd-ca7b-4a4a-aeae-6e7e6a2102ff","Rôties au beurre d'amande et banane","Almond Butter Toast with Banana","breakfast",8,[380,16,46,16],
   [("ww_bread",70,"Pain de blé entier, 2 tranches (70 g)","Whole grain bread, 2 slices (70 g)"),
    ("almond_butter",32,"Beurre d'amande, 2 c. à soupe (32 g)","Almond butter, 2 tbsp (32 g)"),
    ("banana",60,"Banane, 1/2 (60 g)","Banana, 1/2 (60 g)")],
   ["Fais griller les tranches de pain.","Tartine de beurre d'amande.","Ajoute la banane en rondelles."],
   ["Toast the bread.","Spread with almond butter.","Top with banana slices."],
   "Aucune cuisson au-delà du grille-pain."),
 R("df0af222-c7ad-4253-bced-df61af575798","Wrap du matin aux légumes","Veggie Breakfast Wrap","breakfast",12,[350,20,38,14],
   [("tortilla_flour",62,"Tortilla de blé, 1 grande (62 g)","Flour tortilla, 1 large (62 g)"),
    ("egg",100,"Œufs, 2 (100 g)","Eggs, 2 (100 g)"),
    ("spinach",20,"Épinards, 2/3 tasse (20 g)","Spinach, 2/3 cup (20 g)"),
    ("bell_pepper",40,"Poivron, 1/4 tasse (40 g)","Bell pepper, 1/4 cup (40 g)"),
    ("cheddar",20,"Fromage cheddar, 2 c. à soupe (20 g)","Cheddar, 2 tbsp (20 g)")],
   ["Fais cuire les œufs brouillés avec les épinards et le poivron.","Réchauffe la tortilla.","Garnis d'œufs et de fromage, puis roule."],
   ["Scramble the eggs with the spinach and pepper.","Warm the tortilla.","Fill with eggs and cheese, then roll."],
   "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
 R("c6e4261e-147e-4370-a46c-5fd69431dc9e","Bol de fromage cottage et tomate","Cottage Cheese & Tomato Bowl","quick-easy",5,[260,24,12,10],
   [("cottage_2",225,"Fromage cottage 2 %, 1 tasse (225 g)","2% cottage cheese, 1 cup (225 g)"),
    ("tomato",120,"Tomate en dés, 1 (120 g)","Diced tomato, 1 (120 g)"),
    ("olive_oil",5,"Huile d'olive, 1 c. à thé (5 ml)","Olive oil, 1 tsp (5 ml)")],
   ["Verse le fromage cottage dans un bol.","Ajoute la tomate en dés.","Arrose d'huile, sel et poivre."],
   ["Spoon the cottage cheese into a bowl.","Add the diced tomato.","Drizzle with oil, salt and pepper."],
   "Aucune cuisson.",["Sel et poivre"],["Salt and pepper"]),
 R("c346025a-321d-4f9c-ab37-d9b879b12a8b","Assiette de saumon en conserve et craquelins","Canned Salmon & Crackers Plate","quick-easy",5,[340,28,24,14],
   [("canned_salmon",120,"Saumon rose en conserve, égoutté, 1 boîte (120 g)","Canned pink salmon, drained, 1 can (120 g)"),
    ("ww_crackers",30,"Craquelins de blé entier, 8 (30 g)","Whole grain crackers, 8 (30 g)"),
    ("mayo",14,"Mayonnaise, 1 c. à soupe (14 g)","Mayonnaise, 1 tbsp (14 g)"),
    ("cucumber",80,"Concombre, 1/2 (80 g)","Cucumber, 1/2 (80 g)")],
   ["Égoutte le saumon et mélange-le avec la mayonnaise.","Tranche le concombre en rondelles.","Dresse le saumon avec les craquelins et le concombre."],
   ["Drain the salmon and mix with the mayo.","Slice the cucumber.","Plate the salmon with the crackers and cucumber."],
   "Aucune cuisson. Garde au froid."),
 R("92233239-13b1-44b7-8b5f-b07d1d91278c","Bol de crevettes cocktail prêtes à l'emploi","Pre-cooked Shrimp Cocktail Bowl","quick-easy",8,[250,28,18,6],
   [("shrimp_cooked",120,"Crevettes cuites, 1 tasse (120 g)","Cooked shrimp, 1 cup (120 g)"),
    ("cocktail_sauce",60,"Sauce cocktail, 1/4 tasse (60 g)","Cocktail sauce, 1/4 cup (60 g)"),
    ("cucumber",80,"Concombre, 1/2 (80 g)","Cucumber, 1/2 (80 g)"),
    ("avocado",35,"Avocat, 1/4 (35 g)","Avocado, 1/4 (35 g)")],
   ["Dépose les crevettes froides dans un bol.","Ajoute la sauce cocktail, le concombre et l'avocat.","Presse un peu de citron."],
   ["Put the cold shrimp in a bowl.","Add the cocktail sauce, cucumber and avocado.","Squeeze a little lemon."],
   "Garde les crevettes au froid; utilise des crevettes déjà cuites.",["Jus de citron, 1 c. à thé"],["Lemon juice, 1 tsp"]),
 R("40fccda3-b1a9-4a6c-89a7-a109c7c56deb","Coupe de yogourt grec et granola","Greek Yogurt & Granola Cup","quick-easy",3,[300,20,38,8],
   [("greek_yogurt_2",175,"Yogourt grec 2 %, 3/4 tasse (175 g)","2% Greek yogurt, 3/4 cup (175 g)"),
    ("granola",30,"Granola, 1/4 tasse (30 g)","Granola, 1/4 cup (30 g)"),
    ("honey",14,"Miel, 2 c. à thé (14 g)","Honey, 2 tsp (14 g)")],
   ["Verse le yogourt dans une coupe.","Ajoute le granola.","Arrose de miel."],
   ["Spoon the yogurt into a cup.","Add the granola.","Drizzle with honey."],
   "Aucune cuisson."),
 R("d5154db6-37e8-4923-882f-b00e1ce64ca2","Poulet rôti et salade en sachet","Rotisserie Chicken & Bagged Salad","quick-easy",10,[380,36,14,18],
   [("chicken_cooked",120,"Poulet rôti du commerce, déjà cuit, 120 g","Store rotisserie chicken, pre-cooked, 120 g"),
    ("salad_greens",60,"Mélange de salade, 2 tasses (60 g)","Bagged salad, 2 cups (60 g)"),
    ("tomato",75,"Tomates cerises, 1/2 tasse (75 g)","Cherry tomatoes, 1/2 cup (75 g)"),
    ("olive_oil",14,"Huile d'olive (vinaigrette), 1 c. à soupe (14 ml)","Olive oil (dressing), 1 tbsp (14 ml)"),
    ("cheddar",20,"Fromage, 2 c. à soupe (20 g)","Cheese, 2 tbsp (20 g)")],
   ["Effiloche le poulet rôti.","Dépose la salade et les tomates dans un bol.","Ajoute le poulet et le fromage, arrose d'huile et de vinaigre."],
   ["Shred the rotisserie chicken.","Put the salad and tomatoes in a bowl.","Add the chicken and cheese, dress with oil and vinegar."],
   "Poulet rôti du commerce, déjà cuit: garde-le au froid ou réchauffe-le à 74 °C si tu le sers chaud.",
   ["Vinaigre, 1 c. à thé","Sel et poivre"],["Vinegar, 1 tsp","Salt and pepper"]),
 R("c759906c-90a3-4b82-828b-fd286351a837","Lait fouetté protéiné et amandes","Protein Shake & Almonds","quick-easy",3,[320,30,18,14],
   [("whey_powder",30,"Poudre de protéine (whey), 1 mesure (30 g)","Whey protein, 1 scoop (30 g)"),
    ("milk_2",250,"Lait 2 %, 1 tasse (250 ml)","2% milk, 1 cup (250 ml)"),
    ("almonds",18,"Amandes, environ 15 (18 g)","Almonds, about 15 (18 g)")],
   ["Verse le lait dans un shaker ou un grand verre.","Ajoute la poudre de protéine et secoue ou fouette jusqu'à ce que ce soit lisse.","Sers avec les amandes à côté."],
   ["Pour the milk into a shaker or large glass.","Add the protein powder and shake or whisk until smooth.","Serve with the almonds on the side."],
   "Aucune cuisson."),
 R("59c19abd-ac65-4502-b052-085b359b201f","Roulés de laitue à la dinde","Deli Turkey Lettuce Wraps","quick-easy",8,[260,26,8,12],
   [("deli_turkey",120,"Dinde tranchée, 4 tranches (120 g)","Deli turkey, 4 slices (120 g)"),
    ("lettuce",60,"Grandes feuilles de laitue, 4 (60 g)","Large lettuce leaves, 4 (60 g)"),
    ("cheddar",20,"Fromage cheddar, 1 tranche (20 g)","Cheddar, 1 slice (20 g)"),
    ("mustard",10,"Moutarde, 2 c. à thé (10 g)","Mustard, 2 tsp (10 g)"),
    ("tomato",40,"Tomate, 1/3 (40 g)","Tomato, 1/3 (40 g)")],
   ["Étale les feuilles de laitue.","Garnis de dinde, de fromage, de tomate et de moutarde.","Roule et sers."],
   ["Lay out the lettuce leaves.","Fill with turkey, cheese, tomato and mustard.","Roll and serve."],
   "Aucune cuisson. Garde la charcuterie au froid."),
 R("8535516c-fd9c-40b4-9b03-f6fa4356f7e9","Bol énergétique prise de masse","Mass Building Trail Mix Bowl","muscle-gain",10,[560,28,60,22],
   [("greek_yogurt_2",200,"Yogourt grec 2 %, 3/4 tasse (200 g)","2% Greek yogurt, 3/4 cup (200 g)"),
    ("granola",30,"Granola, 1/4 tasse (30 g)","Granola, 1/4 cup (30 g)"),
    ("trail_mix",35,"Mélange de randonnée, 1/4 tasse (35 g)","Trail mix, 1/4 cup (35 g)"),
    ("banana",60,"Banane, 1/2 (60 g)","Banana, 1/2 (60 g)"),
    ("honey",21,"Miel, 1 c. à soupe (21 g)","Honey, 1 tbsp (21 g)")],
   ["Verse le yogourt dans un grand bol.","Ajoute le granola, le mélange de randonnée et la banane.","Arrose de miel."],
   ["Spoon the yogurt into a large bowl.","Add the granola, trail mix and banana.","Drizzle with honey."],
   "Aucune cuisson. Le mélange de randonnée peut contenir arachides et noix."),
 R("3978fa66-a715-4973-98d5-896a7100fbfc","Riz sauté au poulet riche en protéines","High-Protein Chicken Fried Rice","muscle-gain",25,[610,40,62,18],
   [("chicken_cooked",120,"Poulet cuit en dés, 120 g","Cooked diced chicken, 120 g"),
    ("rice_cooked",200,"Riz blanc cuit, 1 tasse (200 g)","Cooked white rice, 1 cup (200 g)"),
    ("egg",50,"Œuf, 1 (50 g)","Egg, 1 (50 g)"),
    ("peas_carrots",80,"Pois et carottes, 1/2 tasse (80 g)","Peas and carrots, 1/2 cup (80 g)"),
    ("sesame_oil",14,"Huile de sésame, 1 c. à soupe (14 ml)","Sesame oil, 1 tbsp (14 ml)"),
    ("soy_sauce",15,"Sauce soya, 1 c. à soupe (15 ml)","Soy sauce, 1 tbsp (15 ml)")],
   ["Chauffe l'huile de sésame dans une grande poêle.","Fais sauter les pois et carottes, pousse-les de côté et cuis l'œuf brouillé.","Ajoute le riz et le poulet, réchauffe jusqu'à 74 °C pour la volaille.","Assaisonne de sauce soya."],
   ["Heat the sesame oil in a large pan.","Saute the peas and carrots, push aside and scramble the egg.","Add the rice and chicken, reheat until the poultry reaches 74 °C.","Season with soy sauce."],
   "Réchauffe la volaille jusqu'à 74 °C à cœur. La sauce soya contient du blé (gluten)."),
 R("36e08217-f804-4b2b-bad1-dbd044b07895","Bol protéiné du guerrier","Warrior Protein Bowl","muscle-gain",20,[540,45,48,16],
   [("chicken_cooked",140,"Poulet cuit, 140 g","Cooked chicken, 140 g"),
    ("rice_cooked",150,"Riz blanc cuit, 3/4 tasse (150 g)","Cooked white rice, 3/4 cup (150 g)"),
    ("black_beans",85,"Haricots noirs, égouttés, 1/2 tasse (85 g)","Black beans, drained, 1/2 cup (85 g)"),
    ("corn",60,"Maïs en grains, 1/3 tasse (60 g)","Corn, 1/3 cup (60 g)"),
    ("salsa",30,"Salsa, 2 c. à soupe (30 g)","Salsa, 2 tbsp (30 g)"),
    ("cheddar",20,"Fromage cheddar, 2 c. à soupe (20 g)","Cheddar, 2 tbsp (20 g)")],
   ["Réchauffe le riz, les haricots et le maïs.","Ajoute le poulet cuit chaud (74 °C).","Garnis de salsa et de fromage."],
   ["Reheat the rice, beans and corn.","Add the hot cooked chicken (74 °C).","Top with salsa and cheese."],
   "Réchauffe la volaille jusqu'à 74 °C à cœur."),
]

def pct(c,b):
    if b==0: return 0.0 if c==0 else 100.0
    return (c-b)/b*100.0

def compute(recipes):
    out=[]
    for r in recipes:
        tot=[0.0,0,0,0]
        for key,g,*_ in r["ingredients"]:
            m=macro(key,g); tot=[a+b for a,b in zip(tot,m)]
        calc={"calories":tot[0],"protein_g":tot[1],"carbs_g":tot[2],"fat_g":tot[3]}
        d={k:pct(calc[k],r["base"][k]) for k in calc}
        ok=abs(d["calories"])<=10 and all(abs(d[k])<=15 for k in ("protein_g","carbs_g","fat_g"))
        out.append((r,calc,d,ok))
    return out

pilot_res=compute(PILOT)
batch_res=compute(BATCH1)

# ---- automated QC ----
OILS={"olive_oil","sesame_oil","butter"}
CONDIMENTS={"honey","maple_syrup","mustard","soy_sauce"}
def qc(res):
    issues=[]
    for r,calc,d,ok in res:
        al=auto_allergens(r["ingredients"])
        # steps count
        n=len(r["steps_fr"])
        if not (3<=n<=8): issues.append(f"{r['name_fr']}: nb étapes={n} hors 3-8")
        # minimum quantities
        for key,g,*_ in r["ingredients"]:
            if key in OILS:
                if g<5: issues.append(f"{r['name_fr']}: {key} {g} g < 5 ml")
            elif key in CONDIMENTS:
                pass
            elif g<10:
                issues.append(f"{r['name_fr']}: ingrédient principal {key} {g} g < 10 g")
            if key=="egg" and g%25!=0:
                issues.append(f"{r['name_fr']}: œuf {g} g non multiple de 1/2")
        # poultry temp
        if any(k in ("chicken_cooked","turkey_sausage") for k,*_ in r["ingredients"]):
            if "74" not in r["safety_fr"] and not any("74" in s for s in r["steps_fr"]):
                issues.append(f"{r['name_fr']}: volaille sans mention 74 °C")
        # allergens derived vs declared always match (auto) -> nothing to flag
    return issues

qc_issues=qc(pilot_res)+qc(batch_res)

OUT="/home/user/desktop-tutorial/docs/recipes"
ALLERGEN_FR={"gluten":"gluten","peanuts":"arachides","tree_nuts":"noix","fish":"poisson",
 "shellfish":"crustacés et mollusques","dairy":"produits laitiers","eggs":"œufs","soy":"soya","sesame":"sésame"}
CAT_FR={"breakfast":"Petit-déjeuner","quick-easy":"Rapide et facile","muscle-gain":"Prise de masse"}
def lig(s):
    for a,b in [("oeufs","œufs"),("Oeufs","Œufs"),("oeuf","œuf"),("Oeuf","Œuf"),("coeur","cœur")]:
        s=s.replace(a,b)
    return s
def fmt(x): return f"{x:.0f}" if abs(x-round(x))<0.05 else f"{x:.1f}"
def propose(calc):
    return {"calories":round(calc["calories"]/5)*5,"protein_g":round(calc["protein_g"]),
            "carbs_g":round(calc["carbs_g"]),"fat_g":round(calc["fat_g"])}

GLOBAL_NOTE=("Valeurs nutritives **approximatives** (références par 100 g, CNF 2015 / USDA; le fichier "
 "CNF fourni était la mise à jour sans les aliments de base). Étape 3 : les **quantités réalistes "
 "sont la référence**. Quand l'écart avec la base dépasse 10 % (kcal) ou 15 % (macro), on ne force "
 "pas; on **propose** de nouveaux chiffres à écrire en base (voir base-updates.md), à valider. "
 "Allergènes **à vérifier par un humain**. Rien n'est écrit en base.")

def to_json(res):
    out=[]
    for r,calc,d,ok in res:
        al=auto_allergens(r["ingredients"])
        fr=[lig(i[2]) for i in r["ingredients"]]+[lig(x) for x in r.get("extra_fr",[])]
        en=[i[3] for i in r["ingredients"]]+r.get("extra_en",[])
        rec={"id":r["id"],"name_fr":lig(r["name_fr"]),"name":r["name"],"category":r["category"],
             "minutes":r["minutes"],"servings":1,"allergens":al,"allergens_status":"a_verifier_par_humain",
             "allergens_verified":False,"nutrition_basis":"valeurs_approximatives",
             "ingredients_fr":fr,"ingredients":en,"steps_fr":[lig(s) for s in r["steps_fr"]],"steps":r["steps_en"],
             "base":r["base"],"computed":{k:round(calc[k],1) for k in calc},
             "delta_pct":{k:round(d[k],1) for k in d},"within_tolerance":ok,"safety_fr":lig(r["safety_fr"])}
        if not ok: rec["proposed_base"]=propose(calc)
        if r.get("rename_options"): rec["rename_options"]=r["rename_options"]
        out.append(rec)
    return out

def write_md(path,title,intro,res):
    md=[f"# {title}\n",intro+"\n","## Note\n",GLOBAL_NOTE+"\n","Tolérance : calories 10 %, chaque macro 15 %. Portion : 1.\n"]
    for r,calc,d,ok in res:
        al=auto_allergens(r["ingredients"])
        md.append(f"## {lig(r['name_fr'])}\n"); md.append(f"_{r['name']}_  \n")
        md.append(f"- Catégorie : {CAT_FR[r['category']]}")
        md.append(f"- Temps : {r['minutes']} minutes")
        md.append("- Portions : 1  |  Valeurs : approximatives")
        if r.get("rename_options"): md.append(f"- Autres noms proposés : {', '.join(r['rename_options'])}")
        alt=", ".join(ALLERGEN_FR[a] for a in al) if al else "aucun des 9 prioritaires identifié"
        md.append(f"- Allergènes (à vérifier par un humain, non vérifiés) : {alt}\n")
        md.append("Ingrédients (1 portion) :")
        for i in r["ingredients"]: md.append(f"- {lig(i[2])}")
        for x in r.get("extra_fr",[]): md.append(f"- {lig(x)}")
        md.append("\nÉtapes :")
        for i,s in enumerate(r["steps_fr"],1): md.append(f"{i}. {lig(s)}")
        md.append(f"\nSécurité : {lig(r['safety_fr'])}\n")
        md.append("| Mesure | Base | Calculée | Écart |"); md.append("| --- | ---: | ---: | ---: |")
        for k,l in [("calories","Calories (kcal)"),("protein_g","Protéines (g)"),("carbs_g","Glucides (g)"),("fat_g","Lipides (g)")]:
            md.append(f"| {l} | {fmt(r['base'][k])} | {fmt(calc[k])} | {d[k]:+.1f} % |")
        if ok:
            md.append("\nStatut : dans la tolérance (on garde les valeurs de la base).\n")
        else:
            p=propose(calc)
            md.append(f"\nStatut : écart hors tolérance. **Valeurs proposées à écrire en base (à valider)** : "
                      f"{p['calories']} kcal, {p['protein_g']} g prot, {p['carbs_g']} g gluc, {p['fat_g']} g lip.\n")
    open(path,"w",encoding="utf-8").write("\n".join(md)+"\n")

json.dump({"note":lig(GLOBAL_NOTE),"tolerance":{"calories_pct":10,"macro_pct":15},"recipes":to_json(pilot_res)},
          open(os.path.join(OUT,"pilot.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
json.dump({"note":lig(GLOBAL_NOTE),"tolerance":{"calories_pct":10,"macro_pct":15},"recipes":to_json(batch_res)},
          open(os.path.join(OUT,"batch1.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
write_md(os.path.join(OUT,"pilot.md"),"Recettes complètes - pilote de 10 (quantités réalistes)",
         "Pilote avec quantités domestiques réalistes. Fichiers pour relecture, rien en base.",pilot_res)
write_md(os.path.join(OUT,"batch1.md"),"Recettes complètes - lot 1 (30, quantités réalistes)",
         "Lot 1 : 20 petits-déjeuners, 7 rapides et faciles, 3 prise de masse. Quantités domestiques "
         "réalistes. Fichiers pour relecture, rien en base.",batch_res)

# base-updates (old vs proposed new) for every out-of-tolerance recipe
updates=[]
for res in (pilot_res,batch_res):
    for r,calc,d,ok in res:
        if ok: continue
        updates.append({"id":r["id"],"name_fr":lig(r["name_fr"]),"old":r["base"],"new":propose(calc)})
bm=["# Valeurs nutritives à écrire en base (à valider)\n",
    "Produites par les quantités réalistes de l'étape 3. **À valider avant toute écriture.** "
    "Valeurs approximatives. Les recettes absentes de ce tableau restent dans la tolérance (base inchangée).\n",
    f"{len(updates)} recettes sur 40 à mettre à jour.\n",
    "| Recette | kcal (ancien / proposé) | Prot (a/p) | Gluc (a/p) | Lip (a/p) |",
    "| --- | --- | --- | --- | --- |"]
for u in updates:
    o,n=u["old"],u["new"]
    bm.append(f"| {u['name_fr']} | {o['calories']} / **{n['calories']}** | {o['protein_g']} / **{n['protein_g']}** | "
              f"{o['carbs_g']} / **{n['carbs_g']}** | {o['fat_g']} / **{n['fat_g']}** |")
open(os.path.join(OUT,"base-updates.md"),"w",encoding="utf-8").write("\n".join(bm)+"\n")
json.dump({"note":"Valeurs proposées (approximatives) à valider avant écriture en base.","updates":updates},
          open(os.path.join(OUT,"base-updates.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)

# QC report
qm=["# Contrôle automatique (relecture)\n",
    "Vérifie : allergènes dérivés des ingrédients, nombre d'étapes (3 à 8), température 74 °C pour la "
    "volaille, œufs en multiples de 1/2, et quantités minimales (ingrédient principal >= 10 g, huile >= 5 ml).\n"]
qm.append(f"- Recettes vérifiées : {len(pilot_res)+len(batch_res)}")
qm.append(f"- Problèmes détectés : {len(qc_issues)}")
for i in qc_issues: qm.append(f"  - {lig(i)}")
qm.append(f"- Hors tolérance (valeurs de base proposées) : {len(updates)} (voir base-updates.md)")
qm.append("- Allergènes : dérivés automatiquement des ingrédients, tous `allergens_verified = false`.")
open(os.path.join(OUT,"qc.md"),"w",encoding="utf-8").write("\n".join(qm)+"\n")

MIG="""-- PROPOSED, NOT APPLIED. Additive + replayable migration for complete recipes.
-- Review before use. Nothing in these steps writes to the database.
--
-- ROLLBACK:
--   alter table public.recipes drop column if exists allergens;
--   alter table public.recipes drop column if exists servings;
--   alter table public.recipes drop column if exists allergens_verified;

alter table public.recipes
  add column if not exists allergens text[] not null default '{}',
  add column if not exists servings smallint not null default 1,
  add column if not exists allergens_verified boolean not null default false;

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'recipes_allergens_valid') then
    alter table public.recipes add constraint recipes_allergens_valid check (
      allergens <@ array['gluten','peanuts','tree_nuts','fish','shellfish',
                         'dairy','eggs','soy','sesame']::text[]
    );
  end if;
  if not exists (select 1 from pg_constraint where conname = 'recipes_servings_positive') then
    alter table public.recipes add constraint recipes_servings_positive check (servings >= 1);
  end if;
end $$;

-- DISPLAY RULE (bloc G):
--   * Show "Contient : <allergenes>" ONLY when allergens_verified is true.
--   * Otherwise show "Allergenes non verifies" (never imply zero allergens).
"""
open(os.path.join(OUT,"proposed-migration.sql"),"w",encoding="utf-8").write(MIG)

print("QC issues:", qc_issues if qc_issues else "none")
print("base updates proposed:", len(updates), "/ 40")
for p in ["pilot.md","pilot.json","batch1.md","batch1.json","base-updates.md","base-updates.json","qc.md","proposed-migration.sql"]:
    print("wrote", p)
