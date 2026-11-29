#!/usr/bin/env python3
"""Recipes nutrition computation + file emitter (pilot corrections + batch 1).

Computes per-portion macros from ingredient quantities using standard reference
per-100 g values. The attached CNF file is the 2015 UPDATE delta (added foods
only) and does not contain the common staples, so authoritative CNF food codes
could not be assigned; every recipe is therefore marked "valeurs approximatives"
and nothing is written to the database. Tolerance: calories 10 %, macro 15 %.
"""
import json, os

# Per 100 g (or 100 ml for liquids): [kcal, protein_g, carb_g, fat_g], source label.
FOODS = {
    "oats_dry":        ([389, 16.9, 66.3, 6.9],  "Flocons d'avoine, secs"),
    "milk_2":          ([50,  3.3,  4.8,  2.0],  "Lait 2 % (par 100 ml)"),
    "milk_skim":       ([34,  3.4,  5.0,  0.2],  "Lait écrémé (par 100 ml)"),
    "peanut_butter":   ([588, 25.0, 20.0, 50.0], "Beurre d'arachide naturel"),
    "almond_butter":   ([614, 21.0, 19.0, 56.0], "Beurre d'amande"),
    "banana":          ([89,  1.1,  22.8, 0.3],  "Banane crue"),
    "whey_powder":     ([375, 78.0, 9.0,  6.0],  "Poudre de protéine de lactosérum (whey)"),
    "greek_yogurt_2":  ([73,  9.0,  3.9,  1.9],  "Yogourt grec nature 2 %"),
    "greek_yogurt_0":  ([59,  10.3, 3.6,  0.4],  "Yogourt grec nature 0 %"),
    "cottage_2":       ([86,  11.0, 4.3,  2.3],  "Fromage cottage 2 %"),
    "pineapple_can":   ([60,  0.5,  15.7, 0.1],  "Ananas en conserve dans le jus, égoutté"),
    "honey":           ([304, 0.3,  82.0, 0.0],  "Miel"),
    "maple_syrup":     ([260, 0.0,  67.0, 0.1],  "Sirop d'érable"),
    "granola":         ([450, 10.0, 68.0, 13.0], "Granola (valeur moyenne)"),
    "blueberries":     ([57,  0.7,  14.5, 0.3],  "Bleuets crus"),
    "mixed_berries":   ([50,  1.0,  12.0, 0.3],  "Fruits rouges mélangés, surgelés"),
    "apple":           ([52,  0.3,  14.0, 0.2],  "Pomme crue"),
    "egg":             ([143, 12.6, 0.7,  9.5],  "Oeuf entier, cru (1 gros = 50 g)"),
    "ww_bread":        ([250, 12.0, 43.0, 3.5],  "Pain de blé entier (1 tranche = 35 g)"),
    "rye_bread":       ([259, 8.5,  48.0, 3.3],  "Pain de seigle (1 tranche = 32 g)"),
    "bagel":           ([250, 9.8,  49.0, 1.5],  "Bagel nature (1 = 90 g)"),
    "english_muffin":  ([230, 9.0,  45.0, 1.8],  "Muffin anglais (1 = 57 g)"),
    "tortilla_flour":  ([310, 8.0,  50.0, 8.0],  "Tortilla de blé (1 grande = 62 g)"),
    "tortilla_corn":   ([218, 5.7,  44.0, 2.9],  "Tortilla de maïs (1 = 26 g)"),
    "avocado":         ([160, 2.0,  8.5,  14.7], "Avocat cru"),
    "olive_oil":       ([884, 0.0,  0.0,  100.0],"Huile d'olive"),
    "butter":          ([717, 0.9,  0.1,  81.0], "Beurre"),
    "sesame_oil":      ([884, 0.0,  0.0,  100.0],"Huile de sésame"),
    "tuna_water":      ([116, 25.5, 0.0,  0.8],  "Thon pâle en conserve dans l'eau, égoutté"),
    "canned_salmon":   ([150, 21.0, 0.0,  7.0],  "Saumon rose en conserve, égoutté"),
    "salmon_smoked":   ([117, 18.3, 0.0,  4.3],  "Saumon fumé"),
    "shrimp_cooked":   ([99,  24.0, 0.2,  0.3],  "Crevettes cuites"),
    "mayo":            ([680, 1.0,  1.0,  75.0], "Mayonnaise ordinaire"),
    "cream_cheese_l":  ([201, 7.5,  8.0,  16.0], "Fromage à la crème léger"),
    "ww_crackers":     ([420, 9.0,  70.0, 12.0], "Craquelins de blé entier"),
    "celery_onion":    ([25,  0.9,  5.0,  0.1],  "Céleri et oignon, cru (mélange)"),
    "deli_turkey":     ([109, 17.0, 2.0,  2.0],  "Dinde tranchée, charcuterie"),
    "deli_ham":        ([110, 16.0, 2.0,  4.0],  "Jambon tranché, maigre"),
    "turkey_sausage":  ([180, 16.0, 3.0,  12.0], "Saucisse de dinde, cuite"),
    "chicken_cooked":  ([165, 31.0, 0.0,  3.6],  "Poitrine de poulet, cuite, sans peau"),
    "cheddar":         ([403, 23.0, 3.4,  33.0], "Fromage cheddar"),
    "mozzarella_ps":   ([254, 24.0, 2.8,  16.0], "Mozzarella partiellement écrémé"),
    "feta":            ([264, 14.0, 4.0,  21.0], "Feta"),
    "lettuce":         ([14,  0.9,  2.9,  0.2],  "Laitue"),
    "salad_greens":    ([20,  1.5,  3.5,  0.2],  "Mélange de salade en sachet"),
    "mustard":         ([66,  4.0,  6.0,  3.0],  "Moutarde préparée"),
    "bell_pepper":     ([31,  1.0,  6.0,  0.3],  "Poivron, cru"),
    "tomato":          ([18,  0.9,  3.9,  0.2],  "Tomate crue"),
    "cucumber":        ([15,  0.7,  3.6,  0.1],  "Concombre cru"),
    "onion":           ([40,  1.1,  9.3,  0.1],  "Oignon cru"),
    "spinach":         ([23,  2.9,  3.6,  0.4],  "Épinards crus"),
    "rice_cooked":     ([130, 2.7,  28.0, 0.3],  "Riz blanc, cuit"),
    "quinoa_cooked":   ([120, 4.4,  21.3, 1.9],  "Quinoa, cuit"),
    "sweet_potato":    ([90,  2.0,  20.7, 0.1],  "Patate douce, cuite"),
    "black_beans":     ([91,  6.0,  16.0, 0.3],  "Haricots noirs en conserve, égouttés"),
    "lentils_cooked":  ([116, 9.0,  20.0, 0.4],  "Lentilles, cuites"),
    "corn":            ([86,  3.3,  19.0, 1.2],  "Maïs en grains"),
    "peas_carrots":    ([60,  3.2,  11.0, 0.4],  "Pois et carottes, surgelés"),
    "mixed_veg":       ([65,  2.6,  13.0, 0.4],  "Légumes mélangés, surgelés"),
    "salsa":           ([36,  1.5,  7.0,  0.2],  "Salsa"),
    "bbq_sauce_free":  ([160, 1.0,  38.0, 0.5],  "Sauce BBQ sans soya ni gluten"),
    "soy_sauce":       ([60,  8.0,  5.0,  0.0],  "Sauce soya"),
    "walnuts":         ([654, 15.0, 14.0, 65.0], "Noix de Grenoble"),
    "almonds":         ([579, 21.0, 22.0, 50.0], "Amandes"),
    "chia":            ([486, 17.0, 42.0, 31.0], "Graines de chia"),
    "ww_flour":        ([340, 13.0, 72.0, 2.5],  "Farine de blé entier"),
    "trail_mix":       ([480, 14.0, 45.0, 29.0], "Mélange de randonnée (noix et fruits séchés)"),
    "protein_bar":     ([360, 33.0, 34.0, 11.0], "Barre protéinée (valeur moyenne)"),
}

def macro(key, grams):
    v = FOODS[key][0]; f = grams/100.0
    return [v[0]*f, v[1]*f, v[2]*f, v[3]*f]

def R(id, name_fr, name, category, minutes, base, ingredients, allergens, steps_fr, steps_en,
      safety_fr, extra_fr=None, extra_en=None):
    return {"id":id,"name_fr":name_fr,"name":name,"category":category,"minutes":minutes,
            "base":{"calories":base[0],"protein_g":base[1],"carbs_g":base[2],"fat_g":base[3]},
            "ingredients":ingredients,"allergens":allergens,"steps_fr":steps_fr,"steps_en":steps_en,
            "safety_fr":safety_fr,"extra_fr":extra_fr or [],"extra_en":extra_en or []}

# ---------------------------------------------------------------- PILOT (corrected)
PILOT = [
  R("291527ab-9938-43e3-8df4-b9b54e5852d2","Bol de fromage cottage et ananas","Cottage Cheese & Pineapple Bowl",
    "breakfast",5,[300,26,30,6],
    [("cottage_2",245,"Fromage cottage 2 %, 245 g (environ 1 tasse)","2% cottage cheese, 245 g"),
     ("pineapple_can",100,"Ananas en conserve dans le jus, égoutté, 100 g","Canned pineapple in juice, drained, 100 g"),
     ("honey",6,"Miel, 6 g (1 c. à thé)","Honey, 6 g (1 tsp)")],
    ["dairy"],
    ["Verse le fromage cottage dans un bol et saupoudre la cannelle.",
     "Ajoute l'ananas égoutté par-dessus.",
     "Arrose d'un filet de miel et sers froid."],
    ["Spoon the cottage cheese into a bowl and sprinkle the cinnamon.",
     "Add the drained pineapple on top.","Drizzle with honey and serve cold."],
    "Aucune cuisson. Garde le fromage cottage au froid.",
    ["Cannelle moulue, 1 pincée"],["Ground cinnamon, 1 pinch"]),
  R("5a535167-5b96-44b8-ab3e-059debbdd217","Parfait de yogourt grec aux fruits rouges","Greek Yogurt Parfait with Berries",
    "breakfast",8,[320,22,40,8],
    [("greek_yogurt_2",200,"Yogourt grec nature 2 %, 200 g","2% plain Greek yogurt, 200 g"),
     ("blueberries",75,"Bleuets, 75 g","Blueberries, 75 g"),
     ("granola",25,"Granola, 25 g (environ 3 c. à soupe)","Granola, 25 g"),
     ("honey",5,"Miel, 5 g (1 c. à thé)","Honey, 5 g (1 tsp)")],
    ["dairy","gluten","tree_nuts"],
    ["Dépose la moitié du yogourt au fond d'un verre.",
     "Ajoute la moitié des bleuets, puis le reste du yogourt.",
     "Termine avec les bleuets restants et le granola.",
     "Arrose de miel juste avant de manger."],
    ["Spoon half the yogurt into a glass.","Add half the blueberries, then the rest of the yogurt.",
     "Top with the remaining blueberries and the granola.","Drizzle with honey before eating."],
    "Aucune cuisson. Vérifie les allergènes du granola (souvent gluten et noix)."),
  R("c6f017cb-8a18-4f2e-a93f-95e31eee3ea6","Flocons d'avoine, beurre d'arachide et banane","Peanut Butter Banana Oatmeal",
    "breakfast",10,[400,18,55,14],
    [("oats_dry",40,"Flocons d'avoine secs, 40 g (environ 1/2 tasse)","Dry rolled oats, 40 g"),
     ("milk_2",180,"Lait 2 %, 180 ml","2% milk, 180 ml"),
     ("peanut_butter",15,"Beurre d'arachide, 15 g (1 c. à soupe)","Peanut butter, 15 g (1 tbsp)"),
     ("banana",70,"Banane, 70 g (1/2 banane)","Banana, 70 g")],
    ["peanuts","dairy"],
    ["Dans une casserole, mélange les flocons et le lait.",
     "Chauffe à feu moyen 4 à 5 minutes en brassant, jusqu'à ce que ce soit crémeux.",
     "Retire du feu, incorpore le beurre d'arachide.",
     "Ajoute la banane tranchée sur le dessus et sers."],
    ["Mix the oats and milk in a small pot.","Heat over medium 4 to 5 minutes, stirring, until creamy.",
     "Off the heat, stir in the peanut butter.","Top with the sliced banana and serve."],
    "Les flocons d'avoine peuvent contenir des traces de gluten selon la marque."),
  R("7a76ce08-81b5-4736-83c8-2c6630171c14","Rôties complètes à l'avocat et à l'œuf","Whole Grain Avocado Toast with Egg",
    "breakfast",12,[400,20,38,20],
    [("ww_bread",70,"Pain de blé entier, 70 g (2 tranches)","Whole grain bread, 70 g (2 slices)"),
     ("avocado",55,"Avocat, 55 g (environ 1/3 d'avocat)","Avocado, 55 g"),
     ("egg",100,"Oeufs, 100 g (2 gros œufs)","Eggs, 100 g (2 large eggs)"),
     ("tomato",40,"Tomates cerises, 40 g","Cherry tomatoes, 40 g")],
    ["gluten","eggs"],
    ["Fais griller les tranches de pain.",
     "Écrase l'avocat avec le jus de citron, le sel et le poivre.",
     "Fais cuire les œufs à la poêle, au goût.",
     "Étale l'avocat sur les rôties, ajoute les œufs et les tomates."],
    ["Toast the bread slices.","Mash the avocado with lemon juice, salt and pepper.",
     "Cook the eggs in a pan, to your liking.","Spread the avocado on the toast, add the eggs and tomatoes."],
    "Cuis les œufs jusqu'à ce que le blanc soit ferme (jaune coulant à éviter pour les personnes à risque).",
    ["Jus de citron, 5 ml","Sel et poivre"],["Lemon juice, 5 ml","Salt and pepper"]),
  R("22ed9e80-714f-4867-86cb-79280c7e3034","Salade de thon en 5 minutes","5-Minute Tuna Salad",
    "quick-easy",5,[320,30,12,16],
    [("tuna_water",120,"Thon pâle en conserve dans l'eau, égoutté, 120 g (1 boîte)","Light canned tuna in water, drained, 120 g"),
     ("mayo",18,"Mayonnaise, 18 g (environ 1 c. à soupe)","Mayonnaise, 18 g (about 1 tbsp)"),
     ("ww_crackers",15,"Craquelins de blé entier, 15 g (environ 4)","Whole grain crackers, 15 g"),
     ("celery_onion",30,"Céleri et oignon hachés, 30 g","Chopped celery and onion, 30 g")],
    ["fish","eggs","gluten"],
    ["Égoutte bien le thon et mets-le dans un bol.",
     "Ajoute la mayonnaise, le céleri, l'oignon, le jus de citron et le poivre.",
     "Mélange et sers avec les craquelins."],
    ["Drain the tuna and put it in a bowl.","Add the mayo, celery, onion, lemon juice and pepper.",
     "Mix and serve with the crackers."],
    "Aucune cuisson. Sers tout de suite ou garde au froid.",
    ["Jus de citron, 5 ml","Poivre"],["Lemon juice, 5 ml","Pepper"]),
  R("fbbf3e03-6bf1-4c38-bb39-e2c7dbe33664","Roulés de dinde et fromage","Turkey & Cheese Roll-ups",
    "quick-easy",5,[280,28,4,16],
    [("deli_turkey",120,"Dinde tranchée, 120 g (environ 4 tranches)","Sliced deli turkey, 120 g"),
     ("cheddar",40,"Fromage cheddar, 40 g","Cheddar cheese, 40 g"),
     ("lettuce",15,"Feuilles de laitue, 15 g","Lettuce leaves, 15 g"),
     ("mustard",5,"Moutarde, 5 g (1 c. à thé)","Mustard, 5 g (1 tsp)")],
    ["dairy"],
    ["Dépose une tranche de dinde à plat.",
     "Ajoute un bâton de fromage, un peu de laitue et un trait de moutarde.",
     "Roule serré et répète avec le reste."],
    ["Lay a turkey slice flat.","Add a stick of cheese, a little lettuce and a touch of mustard.",
     "Roll tightly and repeat."],
    "Aucune cuisson. Garde la charcuterie au froid."),
  R("02dd225e-ca09-4cff-9c21-925b03b02881","Œufs brouillés au micro-ondes en tasse","Microwave Egg Mug Scramble",
    "quick-easy",5,[280,22,6,18],
    [("egg",140,"Oeufs, 140 g (3 gros œufs)","Eggs, 140 g (3 large eggs)"),
     ("milk_2",40,"Lait 2 %, 40 ml","2% milk, 40 ml"),
     ("cheddar",15,"Fromage cheddar râpé, 15 g","Shredded cheddar, 15 g"),
     ("bell_pepper",40,"Poivron en dés, 40 g","Diced bell pepper, 40 g")],
    ["eggs","dairy"],
    ["Casse les œufs dans une grande tasse et bats-les avec le lait.",
     "Ajoute le poivron, le sel et le poivre.",
     "Cuis au micro-ondes 1 minute, brasse, puis 30 à 60 secondes de plus.",
     "Ajoute le fromage et laisse fondre 15 secondes."],
    ["Crack the eggs into a large mug and beat with the milk.","Add the bell pepper, salt and pepper.",
     "Microwave 1 minute, stir, then 30 to 60 seconds more.","Add the cheese and let it melt."],
    "Cuis jusqu'à ce que les œufs soient fermes, sans partie liquide.",
    ["Sel et poivre"],["Salt and pepper"]),
  R("0968edc7-b34b-48f2-be6c-9c917d97bdce","Bol énergie thon et riz","Tuna & Rice Power Bowl",
    "muscle-gain",20,[580,44,60,12],
    [("tuna_water",150,"Thon pâle en conserve dans l'eau, égoutté, 150 g","Light canned tuna in water, drained, 150 g"),
     ("rice_cooked",180,"Riz blanc cuit, 180 g (environ 1 tasse)","Cooked white rice, 180 g"),
     ("olive_oil",10,"Huile d'olive, 10 ml (environ 2 c. à thé)","Olive oil, 10 ml"),
     ("mixed_veg",100,"Légumes mélangés, 100 g","Mixed vegetables, 100 g"),
     ("soy_sauce",10,"Sauce soya, 10 ml","Soy sauce, 10 ml")],
    ["fish","soy","gluten"],
    ["Réchauffe le riz et les légumes.","Ajoute le thon égoutté par-dessus.",
     "Arrose d'huile d'olive et de sauce soya.","Mélange et sers chaud."],
    ["Reheat the rice and vegetables.","Add the drained tuna on top.",
     "Drizzle with olive oil and soy sauce.","Mix and serve warm."],
    "La sauce soya ordinaire contient du blé (gluten); choisis du tamari pour une version sans gluten."),
  R("c5ab5df9-bdc1-4a14-85ad-e952966a2050","Avoine prise de masse, banane et beurre d'arachide","Mass Gainer Oats with Banana & Peanut Butter",
    "muscle-gain",10,[600,32,75,18],
    [("oats_dry",70,"Flocons d'avoine secs, 70 g","Dry rolled oats, 70 g"),
     ("milk_skim",200,"Lait écrémé, 200 ml","Skim milk, 200 ml"),
     ("peanut_butter",20,"Beurre d'arachide, 20 g (environ 1 c. à soupe)","Peanut butter, 20 g"),
     ("banana",90,"Banane, 90 g (1 petite banane)","Banana, 90 g"),
     ("whey_powder",12,"Poudre de protéine (whey), 12 g (environ 1/2 mesure)","Whey protein powder, 12 g")],
    ["peanuts","dairy"],
    ["Mélange les flocons et le lait dans une casserole.",
     "Chauffe à feu moyen 5 minutes en brassant.",
     "Retire du feu, laisse tiédir 1 minute, puis incorpore la poudre de protéine.",
     "Ajoute le beurre d'arachide et la banane tranchée."],
    ["Mix the oats and milk in a pot.","Heat over medium 5 minutes, stirring.",
     "Off the heat, let cool 1 minute, then stir in the protein powder.","Add the peanut butter and sliced banana."],
    "Ajoute la poudre de protéine hors du feu pour une texture lisse."),
  R("593aa7ad-64ca-4b29-b40c-012683dd9d7e","Assiette énergie poulet BBQ et riz","BBQ Chicken & Rice Power Plate",
    "muscle-gain",30,[650,48,62,16],
    [("chicken_cooked",150,"Poitrine de poulet cuite, 150 g (environ 200 g crue)","Cooked chicken breast, 150 g"),
     ("rice_cooked",130,"Riz blanc cuit, 130 g","Cooked white rice, 130 g"),
     ("bbq_sauce_free",45,"Sauce BBQ sans soya ni gluten, 45 g (environ 2 c. à soupe)","Soy- and gluten-free BBQ sauce, 45 g"),
     ("mixed_veg",120,"Légumes mélangés, 120 g","Mixed vegetables, 120 g"),
     ("olive_oil",9,"Huile d'olive, 9 ml","Olive oil, 9 ml")],
    ["soy","gluten"],
    ["Chauffe le four à 200 °C. Enrobe le poulet d'un peu d'huile.",
     "Cuis le poulet environ 20 minutes, jusqu'à 74 °C à cœur.",
     "Badigeonne de sauce BBQ et remets 2 minutes au four.",
     "Fais sauter les légumes dans le reste de l'huile.",
     "Sers le poulet sur le riz avec les légumes."],
    ["Heat the oven to 200 °C. Coat the chicken with a little oil.",
     "Cook the chicken about 20 minutes, until 74 °C in the center.",
     "Brush with BBQ sauce and return for 2 minutes.","Saute the vegetables in the rest of the oil.",
     "Serve the chicken over the rice with the vegetables."],
    "Cuis la volaille jusqu'à 74 °C à cœur (thermomètre). Choisis une sauce BBQ sans soya ni gluten; sinon, note le soya et le gluten comme allergènes possibles."),
]

# ---------------------------------------------------------------- BATCH 1 (30)
BATCH1 = [
  # ----- 20 breakfast -----
  R("f1bbf86d-e821-4bfb-b51e-2de5ee770368","Avoine protéinée (préparée la veille)","Overnight Protein Oats",
    "breakfast",8,[380,32,45,8],
    [("oats_dry",45,"Flocons d'avoine secs, 45 g","Dry rolled oats, 45 g"),
     ("milk_skim",180,"Lait écrémé, 180 ml","Skim milk, 180 ml"),
     ("whey_powder",30,"Poudre de protéine (whey), 30 g (1 mesure)","Whey protein powder, 30 g (1 scoop)"),
     ("blueberries",60,"Bleuets, 60 g","Blueberries, 60 g"),
     ("chia",8,"Graines de chia, 8 g (1 c. à thé)","Chia seeds, 8 g")],
    ["dairy"],
    ["Mélange les flocons, le lait, la poudre de protéine et le chia dans un pot.",
     "Couvre et place au froid toute la nuit.",
     "Le matin, brasse et ajoute les bleuets."],
    ["Mix the oats, milk, protein powder and chia in a jar.","Cover and refrigerate overnight.",
     "In the morning, stir and add the blueberries."],
    "Aucune cuisson. Garde au froid jusqu'au matin."),
  R("0d0dc05b-7422-4316-bc8d-19b8eeb9cb40","Bagel au saumon fumé","Smoked Salmon Bagel",
    "breakfast",10,[420,26,44,16],
    [("bagel",90,"Bagel nature, 90 g (1 bagel)","Plain bagel, 90 g (1 bagel)"),
     ("cream_cheese_l",40,"Fromage à la crème léger, 40 g","Light cream cheese, 40 g"),
     ("salmon_smoked",70,"Saumon fumé, 70 g","Smoked salmon, 70 g"),
     ("onion",15,"Oignon rouge émincé, 15 g","Sliced red onion, 15 g")],
    ["gluten","fish","dairy"],
    ["Coupe le bagel en deux et fais-le griller.",
     "Tartine de fromage à la crème.",
     "Garnis de saumon fumé et d'oignon.",
     "Poivre et referme."],
    ["Halve the bagel and toast it.","Spread with cream cheese.","Top with smoked salmon and onion.",
     "Pepper and close."],
    "Aucune cuisson. Garde le saumon fumé au froid; à éviter cru pour les personnes à risque."),
  R("fbde3e79-a3e2-4a34-beaa-85b4d2ee0f4f","Bol de quinoa du matin aux fruits","Breakfast Quinoa Bowl with Fruit",
    "breakfast",15,[360,14,58,8],
    [("quinoa_cooked",220,"Quinoa cuit, 220 g (environ 1 tasse)","Cooked quinoa, 220 g"),
     ("milk_2",120,"Lait 2 %, 120 ml","2% milk, 120 ml"),
     ("banana",80,"Banane, 80 g","Banana, 80 g"),
     ("blueberries",50,"Bleuets, 50 g","Blueberries, 50 g"),
     ("maple_syrup",12,"Sirop d'érable, 12 ml","Maple syrup, 12 ml")],
    ["dairy"],
    ["Réchauffe le quinoa avec le lait 2 à 3 minutes.",
     "Verse dans un bol.",
     "Ajoute la banane et les bleuets.",
     "Arrose de sirop d'érable."],
    ["Warm the quinoa with the milk 2 to 3 minutes.","Pour into a bowl.","Add the banana and blueberries.",
     "Drizzle with maple syrup."],
    "Aucune cuisson crue. Sers chaud ou tiède."),
  R("321a2401-9435-4db9-966c-f2b65236567e","Bol smoothie protéiné","Protein Smoothie Bowl",
    "breakfast",8,[350,28,40,8],
    [("greek_yogurt_2",150,"Yogourt grec nature 2 %, 150 g","2% plain Greek yogurt, 150 g"),
     ("whey_powder",20,"Poudre de protéine (whey), 20 g","Whey protein powder, 20 g"),
     ("mixed_berries",120,"Fruits rouges surgelés, 120 g","Frozen mixed berries, 120 g"),
     ("banana",70,"Banane, 70 g","Banana, 70 g"),
     ("granola",15,"Granola, 15 g","Granola, 15 g"),
     ("chia",10,"Graines de chia, 10 g","Chia seeds, 10 g")],
    ["dairy","gluten","tree_nuts"],
    ["Mixe le yogourt, la poudre de protéine, les fruits et la banane jusqu'à consistance épaisse.",
     "Verse dans un bol.",
     "Garnis de granola."],
    ["Blend the yogurt, protein powder, berries and banana until thick.","Pour into a bowl.",
     "Top with granola."],
    "Aucune cuisson. Sers tout de suite."),
  R("308b0cab-f318-4458-adea-5ad88643214a","Burrito du matin aux haricots noirs","Breakfast Burrito with Black Beans",
    "breakfast",15,[440,26,42,18],
    [("tortilla_flour",62,"Tortilla de blé, 62 g (1 grande)","Flour tortilla, 62 g (1 large)"),
     ("egg",100,"Oeufs, 100 g (2 gros œufs)","Eggs, 100 g (2 large eggs)"),
     ("black_beans",80,"Haricots noirs en conserve, égouttés, 80 g","Canned black beans, drained, 80 g"),
     ("cheddar",25,"Fromage cheddar râpé, 25 g","Shredded cheddar, 25 g"),
     ("salsa",40,"Salsa, 40 g","Salsa, 40 g")],
    ["gluten","eggs","dairy"],
    ["Fais cuire les œufs brouillés à la poêle.",
     "Réchauffe les haricots et la tortilla.",
     "Garnis la tortilla d'œufs, de haricots, de fromage et de salsa.",
     "Roule serré."],
    ["Scramble the eggs in a pan.","Warm the beans and tortilla.",
     "Fill the tortilla with eggs, beans, cheese and salsa.","Roll tightly."],
    "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
  R("3c5ef9f8-ff34-4403-b749-caab31853c80","Flocons d'avoine coupés aux pommes et cannelle","Steel-Cut Oats with Apples & Cinnamon",
    "breakfast",20,[340,12,58,8],
    [("oats_dry",55,"Flocons d'avoine, 55 g","Oats, 55 g"),
     ("milk_2",200,"Lait 2 %, 200 ml","2% milk, 200 ml"),
     ("apple",120,"Pomme en dés, 120 g (1 pomme)","Diced apple, 120 g (1 apple)"),
     ("maple_syrup",10,"Sirop d'érable, 10 ml","Maple syrup, 10 ml")],
    ["dairy"],
    ["Fais mijoter les flocons dans le lait 12 à 15 minutes.",
     "Ajoute la pomme et la cannelle à mi-cuisson.",
     "Arrose de sirop d'érable et sers."],
    ["Simmer the oats in the milk 12 to 15 minutes.","Add the apple and cinnamon halfway through.",
     "Drizzle with maple syrup and serve."],
    "Sers chaud. Aucune viande ici.",
    ["Cannelle moulue, 1/2 c. à thé"],["Ground cinnamon, 1/2 tsp"]),
  R("f8118238-44af-40ad-a00e-fabfe6035d6a","Gruau à l'érable et aux noix","Oatmeal with Québec Maple & Walnuts",
    "breakfast",10,[360,14,52,12],
    [("oats_dry",50,"Flocons d'avoine, 50 g","Oats, 50 g"),
     ("milk_2",200,"Lait 2 %, 200 ml","2% milk, 200 ml"),
     ("walnuts",15,"Noix de Grenoble, 15 g","Walnuts, 15 g"),
     ("maple_syrup",15,"Sirop d'érable, 15 ml","Maple syrup, 15 ml")],
    ["tree_nuts","dairy"],
    ["Mélange les flocons et le lait dans une casserole.",
     "Chauffe à feu moyen 5 minutes en brassant.",
     "Ajoute les noix et le sirop d'érable."],
    ["Mix the oats and milk in a pot.","Heat over medium 5 minutes, stirring.","Add the walnuts and maple syrup."],
    "Sers chaud."),
  R("809f96ec-ef32-47cd-84a0-3282f99e5766","Muffins aux œufs, épinards et feta","Spinach & Feta Egg Muffins",
    "breakfast",25,[320,24,8,20],
    [("egg",150,"Oeufs, 150 g (3 gros œufs)","Eggs, 150 g (3 large eggs)"),
     ("feta",30,"Feta émiettée, 30 g","Crumbled feta, 30 g"),
     ("spinach",30,"Épinards hachés, 30 g","Chopped spinach, 30 g"),
     ("bell_pepper",70,"Poivron en dés, 70 g","Diced bell pepper, 70 g"),
     ("milk_2",20,"Lait 2 %, 20 ml","2% milk, 20 ml")],
    ["eggs","dairy"],
    ["Chauffe le four à 190 °C. Bats les œufs avec le lait.",
     "Ajoute les épinards, le poivron et la feta.",
     "Verse dans des moules à muffins.",
     "Cuis 18 à 20 minutes, jusqu'à ce que le centre soit ferme."],
    ["Heat the oven to 190 °C. Beat the eggs with the milk.","Add the spinach, pepper and feta.",
     "Pour into muffin cups.","Bake 18 to 20 minutes, until set in the center."],
    "Cuis jusqu'à ce que les œufs soient fermes au centre. Portion = 2 muffins."),
  R("dfec37a3-7119-45b9-9d66-a3501e0f3bd6","Muffins protéinés aux bleuets","Blueberry Protein Muffins",
    "breakfast",20,[300,18,36,10],
    [("ww_flour",45,"Farine de blé entier, 45 g","Whole wheat flour, 45 g"),
     ("whey_powder",18,"Poudre de protéine (whey), 18 g","Whey protein powder, 18 g"),
     ("egg",50,"Oeuf, 50 g (1 gros œuf)","Egg, 50 g (1 large egg)"),
     ("greek_yogurt_2",60,"Yogourt grec 2 %, 60 g","2% Greek yogurt, 60 g"),
     ("blueberries",45,"Bleuets, 45 g","Blueberries, 45 g"),
     ("maple_syrup",12,"Sirop d'érable, 12 ml","Maple syrup, 12 ml")],
    ["gluten","dairy","eggs"],
    ["Chauffe le four à 180 °C.",
     "Mélange la farine et la poudre de protéine.",
     "Ajoute l'œuf, le yogourt et le sirop, puis les bleuets.",
     "Répartis dans des moules et cuis 15 à 18 minutes."],
    ["Heat the oven to 180 °C.","Mix the flour and protein powder.",
     "Add the egg, yogurt and syrup, then the blueberries.","Divide into cups and bake 15 to 18 minutes."],
    "Vérifie la cuisson avec un cure-dent. Portion = 2 muffins."),
  R("732888b8-4a96-4e2e-b45e-638f84e2cbff","Œuf et avoine du lever","Sunrise Egg & Oats",
    "breakfast",12,[420,28,44,14],
    [("oats_dry",45,"Flocons d'avoine, 45 g","Oats, 45 g"),
     ("milk_2",150,"Lait 2 %, 150 ml","2% milk, 150 ml"),
     ("egg",100,"Oeufs, 100 g (2 gros œufs)","Eggs, 100 g (2 large eggs)"),
     ("cheddar",20,"Fromage cheddar, 20 g","Cheddar cheese, 20 g")],
    ["dairy","eggs"],
    ["Fais cuire les flocons dans le lait 5 minutes.",
     "Fais cuire les œufs à la poêle au goût.",
     "Dépose les œufs sur le gruau et ajoute le fromage."],
    ["Cook the oats in the milk 5 minutes.","Cook the eggs in a pan.","Top the oats with the eggs and cheese."],
    "Cuis les œufs jusqu'à ce que le blanc soit ferme."),
  R("b6047534-e06a-4aae-ab78-58f3924111f5","Omelette aux légumes et fromage","Veggie & Cheese Omelet",
    "breakfast",15,[380,28,10,24],
    [("egg",150,"Oeufs, 150 g (3 gros œufs)","Eggs, 150 g (3 large eggs)"),
     ("cheddar",35,"Fromage cheddar, 35 g","Cheddar cheese, 35 g"),
     ("bell_pepper",60,"Poivron en dés, 60 g","Diced bell pepper, 60 g"),
     ("spinach",30,"Épinards, 30 g","Spinach, 30 g"),
     ("butter",6,"Beurre, 6 g","Butter, 6 g")],
    ["eggs","dairy"],
    ["Bats les œufs avec le sel et le poivre.",
     "Fais fondre le beurre et fais revenir le poivron et les épinards.",
     "Verse les œufs, cuis à feu moyen.",
     "Ajoute le fromage et replie l'omelette."],
    ["Beat the eggs with salt and pepper.","Melt the butter and soften the pepper and spinach.",
     "Pour in the eggs, cook over medium.","Add the cheese and fold."],
    "Cuis jusqu'à ce que les œufs soient fermes.",
    ["Sel et poivre"],["Salt and pepper"]),
  R("a9ddcb57-ecd4-493a-85ab-14bb41f57f7b","Crêpes protéinées à la banane","Banana Protein Pancakes",
    "breakfast",15,[420,26,48,12],
    [("ww_flour",55,"Farine de blé entier, 55 g","Whole wheat flour, 55 g"),
     ("whey_powder",25,"Poudre de protéine (whey), 25 g","Whey protein powder, 25 g"),
     ("egg",50,"Oeuf, 50 g (1 gros œuf)","Egg, 50 g (1 large egg)"),
     ("banana",90,"Banane écrasée, 90 g","Mashed banana, 90 g"),
     ("milk_2",80,"Lait 2 %, 80 ml","2% milk, 80 ml")],
    ["gluten","dairy","eggs"],
    ["Mélange la farine et la poudre de protéine.",
     "Ajoute l'œuf, la banane et le lait pour une pâte lisse.",
     "Cuis des petites crêpes à la poêle, 2 minutes par côté."],
    ["Mix the flour and protein powder.","Add the egg, banana and milk into a smooth batter.",
     "Cook small pancakes 2 minutes per side."],
    "Cuis jusqu'à ce que le centre soit pris."),
  R("2bd44287-d48a-4112-b3d4-20b2160468ae","Poêlée de saucisse de dinde et patate douce","Turkey Sausage & Sweet Potato Hash",
    "breakfast",25,[400,28,34,18],
    [("turkey_sausage",120,"Saucisse de dinde, 120 g","Turkey sausage, 120 g"),
     ("sweet_potato",180,"Patate douce en dés, 180 g","Diced sweet potato, 180 g"),
     ("bell_pepper",60,"Poivron, 60 g","Bell pepper, 60 g"),
     ("olive_oil",6,"Huile d'olive, 6 ml","Olive oil, 6 ml")],
    [],
    ["Fais revenir la patate douce dans l'huile 8 à 10 minutes.",
     "Ajoute la saucisse de dinde en morceaux et le poivron.",
     "Cuis jusqu'à 74 °C pour la volaille et des légumes tendres."],
    ["Saute the sweet potato in the oil 8 to 10 minutes.","Add the turkey sausage pieces and pepper.",
     "Cook until the poultry reaches 74 °C and the veg is tender."],
    "Cuis la saucisse de dinde jusqu'à 74 °C à cœur."),
  R("557a2a7c-b684-4797-8e63-e6f9742e1a49","Pouding de chia (préparé la veille)","Overnight Chia Pudding",
    "breakfast",5,[340,14,38,16],
    [("chia",30,"Graines de chia, 30 g (3 c. à soupe)","Chia seeds, 30 g (3 tbsp)"),
     ("milk_2",200,"Lait 2 %, 200 ml","2% milk, 200 ml"),
     ("maple_syrup",15,"Sirop d'érable, 15 ml","Maple syrup, 15 ml"),
     ("blueberries",60,"Bleuets, 60 g","Blueberries, 60 g")],
    ["dairy"],
    ["Mélange le chia, le lait et le sirop dans un pot.",
     "Couvre et place au froid toute la nuit.",
     "Le matin, brasse et ajoute les bleuets."],
    ["Mix the chia, milk and syrup in a jar.","Cover and refrigerate overnight.","In the morning, stir and add the blueberries."],
    "Aucune cuisson. Garde au froid."),
  R("57fdc638-7ad4-45d4-8890-8a44a56591f1","Sandwich du matin jambon et œuf","Ham & Egg Breakfast Sandwich",
    "breakfast",12,[420,28,36,18],
    [("english_muffin",57,"Muffin anglais, 57 g (1)","English muffin, 57 g (1)"),
     ("egg",100,"Oeufs, 100 g (2 gros œufs)","Eggs, 100 g (2 large eggs)"),
     ("deli_ham",50,"Jambon tranché, 50 g","Sliced ham, 50 g"),
     ("cheddar",25,"Fromage cheddar, 25 g","Cheddar cheese, 25 g")],
    ["gluten","eggs","dairy"],
    ["Fais griller le muffin anglais.",
     "Fais cuire les œufs à la poêle.",
     "Réchauffe le jambon.",
     "Monte le sandwich avec le fromage."],
    ["Toast the English muffin.","Cook the eggs in a pan.","Warm the ham.","Build the sandwich with the cheese."],
    "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
  R("dc1390dd-f3c1-4f13-ae5a-455c0fa44861","Shakshuka (œufs à la sauce tomate)","Shakshuka (Eggs in Tomato Sauce)",
    "breakfast",25,[360,22,24,20],
    [("egg",150,"Oeufs, 150 g (3 gros œufs)","Eggs, 150 g (3 large eggs)"),
     ("tomato",250,"Tomates concassées, 250 g","Crushed tomatoes, 250 g"),
     ("bell_pepper",60,"Poivron, 60 g","Bell pepper, 60 g"),
     ("feta",30,"Feta, 30 g","Feta, 30 g"),
     ("olive_oil",10,"Huile d'olive, 10 ml","Olive oil, 10 ml")],
    ["eggs","dairy"],
    ["Fais revenir le poivron dans l'huile.",
     "Ajoute les tomates et laisse mijoter 8 minutes.",
     "Creuse des puits et casse les œufs dedans.",
     "Couvre et cuis jusqu'à ce que les blancs soient pris; ajoute la feta."],
    ["Soften the pepper in the oil.","Add the tomatoes and simmer 8 minutes.",
     "Make wells and crack the eggs in.","Cover and cook until the whites set; add the feta."],
    "Cuis les œufs jusqu'à ce que le blanc soit ferme."),
  R("c8aa094e-2d33-42f1-b939-8f86045bdbdb","Tacos du matin à l'avocat","Breakfast Tacos with Avocado",
    "breakfast",15,[400,24,36,18],
    [("tortilla_corn",52,"Tortillas de maïs, 52 g (2 petites)","Corn tortillas, 52 g (2 small)"),
     ("egg",100,"Oeufs, 100 g (2 gros œufs)","Eggs, 100 g (2 large eggs)"),
     ("black_beans",60,"Haricots noirs, égouttés, 60 g","Black beans, drained, 60 g"),
     ("avocado",50,"Avocat, 50 g","Avocado, 50 g"),
     ("cheddar",20,"Fromage cheddar, 20 g","Cheddar cheese, 20 g")],
    ["eggs","dairy"],
    ["Fais cuire les œufs brouillés.",
     "Réchauffe les tortillas et les haricots.",
     "Garnis d'œufs, de haricots, d'avocat et de fromage."],
    ["Scramble the eggs.","Warm the tortillas and beans.","Fill with eggs, beans, avocado and cheese."],
    "Cuis les œufs jusqu'à ce qu'ils soient fermes."),
  R("0e668db5-88ba-460c-b9d9-40058a2cfe75","Tartinade de lentilles façon cretons","Lentil Cretons-Style Spread on Rye",
    "breakfast",20,[300,18,34,10],
    [("lentils_cooked",150,"Lentilles cuites, 150 g","Cooked lentils, 150 g"),
     ("rye_bread",64,"Pain de seigle, 64 g (2 tranches)","Rye bread, 64 g (2 slices)"),
     ("onion",30,"Oignon, 30 g","Onion, 30 g"),
     ("olive_oil",8,"Huile d'olive, 8 ml","Olive oil, 8 ml")],
    ["gluten"],
    ["Fais revenir l'oignon dans l'huile.",
     "Ajoute les lentilles et les épices, écrase grossièrement.",
     "Laisse tiédir et tartine sur le pain de seigle grillé."],
    ["Soften the onion in the oil.","Add the lentils and spices, mash coarsely.",
     "Let cool and spread on toasted rye."],
    "Aucune viande. Les épices (clou de girofle, cannelle) rappellent les cretons.",
    ["Épices: clou de girofle et cannelle, 1 pincée"],["Spices: clove and cinnamon, 1 pinch"]),
  R("a3981fdd-ca7b-4a4a-aeae-6e7e6a2102ff","Rôties au beurre d'amande et banane","Almond Butter Toast with Banana",
    "breakfast",8,[380,16,46,16],
    [("ww_bread",70,"Pain de blé entier, 70 g (2 tranches)","Whole grain bread, 70 g (2 slices)"),
     ("almond_butter",24,"Beurre d'amande, 24 g (environ 1,5 c. à soupe)","Almond butter, 24 g"),
     ("banana",90,"Banane, 90 g","Banana, 90 g")],
    ["gluten","tree_nuts"],
    ["Fais griller les tranches de pain.",
     "Tartine de beurre d'amande.",
     "Ajoute la banane en rondelles."],
    ["Toast the bread.","Spread with almond butter.","Top with banana slices."],
    "Aucune cuisson au-delà du grille-pain."),
  R("df0af222-c7ad-4253-bced-df61af575798","Wrap du matin aux légumes","Veggie Breakfast Wrap",
    "breakfast",12,[350,20,38,14],
    [("tortilla_flour",62,"Tortilla de blé, 62 g (1 grande)","Flour tortilla, 62 g"),
     ("egg",100,"Oeufs, 100 g (2 gros œufs)","Eggs, 100 g (2 large eggs)"),
     ("spinach",30,"Épinards, 30 g","Spinach, 30 g"),
     ("bell_pepper",50,"Poivron, 50 g","Bell pepper, 50 g"),
     ("cheddar",20,"Fromage cheddar, 20 g","Cheddar cheese, 20 g")],
    ["gluten","eggs","dairy"],
    ["Fais cuire les œufs brouillés avec les épinards et le poivron.",
     "Réchauffe la tortilla.",
     "Garnis d'œufs et de fromage, puis roule."],
    ["Scramble the eggs with the spinach and pepper.","Warm the tortilla.","Fill with eggs and cheese, then roll."],
    "Cuis les œufs jusqu'à ce qu'ils soient fermes."),

  # ----- 7 quick-easy -----
  R("c6e4261e-147e-4370-a46c-5fd69431dc9e","Bol de fromage cottage et tomate","Cottage Cheese & Tomato Bowl",
    "quick-easy",5,[260,24,12,10],
    [("cottage_2",220,"Fromage cottage 2 %, 220 g","2% cottage cheese, 220 g"),
     ("tomato",120,"Tomate en dés, 120 g","Diced tomato, 120 g"),
     ("olive_oil",6,"Huile d'olive, 6 ml","Olive oil, 6 ml")],
    ["dairy"],
    ["Verse le fromage cottage dans un bol.",
     "Ajoute la tomate en dés.",
     "Arrose d'huile, sel et poivre."],
    ["Spoon the cottage cheese into a bowl.","Add the diced tomato.","Drizzle with oil, salt and pepper."],
    "Aucune cuisson. Garde au froid.",
    ["Sel et poivre"],["Salt and pepper"]),
  R("c346025a-321d-4f9c-ab37-d9b879b12a8b","Assiette de saumon en conserve et craquelins","Canned Salmon & Crackers Plate",
    "quick-easy",5,[340,28,24,14],
    [("canned_salmon",120,"Saumon rose en conserve, égoutté, 120 g","Canned pink salmon, drained, 120 g"),
     ("ww_crackers",30,"Craquelins de blé entier, 30 g","Whole grain crackers, 30 g"),
     ("mayo",10,"Mayonnaise, 10 g","Mayonnaise, 10 g"),
     ("cucumber",60,"Concombre, 60 g","Cucumber, 60 g")],
    ["fish","gluten","eggs"],
    ["Égoutte le saumon et mélange-le avec la mayonnaise.",
     "Dresse avec les craquelins et le concombre."],
    ["Drain the salmon and mix with the mayo.","Plate with the crackers and cucumber."],
    "Aucune cuisson. Garde au froid."),
  R("92233239-13b1-44b7-8b5f-b07d1d91278c","Bol de crevettes cocktail prêtes à l'emploi","Pre-cooked Shrimp Cocktail Bowl",
    "quick-easy",8,[250,28,18,6],
    [("shrimp_cooked",150,"Crevettes cuites, 150 g","Cooked shrimp, 150 g"),
     ("salsa",120,"Sauce cocktail ou salsa, 120 g","Cocktail sauce or salsa, 120 g"),
     ("cucumber",80,"Concombre, 80 g","Cucumber, 80 g"),
     ("avocado",25,"Avocat, 25 g","Avocado, 25 g")],
    ["shellfish"],
    ["Dépose les crevettes froides dans un bol.",
     "Ajoute la sauce, le concombre et l'avocat.",
     "Presse un peu de citron."],
    ["Put the cold shrimp in a bowl.","Add the sauce, cucumber and avocado.","Squeeze a little lemon."],
    "Garde les crevettes au froid; utilise des crevettes déjà cuites.",
    ["Jus de citron, 5 ml"],["Lemon juice, 5 ml"]),
  R("40fccda3-b1a9-4a6c-89a7-a109c7c56deb","Coupe de yogourt grec et granola","Greek Yogurt & Granola Cup",
    "quick-easy",3,[300,20,38,8],
    [("greek_yogurt_2",200,"Yogourt grec 2 %, 200 g","2% Greek yogurt, 200 g"),
     ("granola",35,"Granola, 35 g","Granola, 35 g"),
     ("honey",8,"Miel, 8 g","Honey, 8 g")],
    ["dairy","gluten","tree_nuts"],
    ["Verse le yogourt dans une coupe.",
     "Ajoute le granola.",
     "Arrose de miel."],
    ["Spoon the yogurt into a cup.","Add the granola.","Drizzle with honey."],
    "Aucune cuisson."),
  R("d5154db6-37e8-4923-882f-b00e1ce64ca2","Poulet rôti et salade en sachet","Rotisserie Chicken & Bagged Salad",
    "quick-easy",10,[380,36,14,18],
    [("chicken_cooked",120,"Poulet rôti, 120 g","Rotisserie chicken, 120 g"),
     ("salad_greens",120,"Mélange de salade, 120 g","Bagged salad, 120 g"),
     ("tomato",70,"Tomates cerises, 70 g","Cherry tomatoes, 70 g"),
     ("ww_crackers",15,"Croûtons de blé entier, 15 g","Whole grain croutons, 15 g"),
     ("olive_oil",12,"Huile d'olive, 12 ml (vinaigrette)","Olive oil, 12 ml"),
     ("cheddar",20,"Fromage, 20 g","Cheese, 20 g")],
    ["dairy","gluten"],
    ["Effiloche le poulet rôti.",
     "Dépose la salade dans un bol.",
     "Ajoute le poulet et le fromage, arrose d'huile et de vinaigre."],
    ["Shred the rotisserie chicken.","Put the salad in a bowl.",
     "Add the chicken and cheese, dress with oil and vinegar."],
    "Utilise du poulet déjà cuit; réchauffe-le jusqu'à 74 °C si tu le sers chaud.",
    ["Vinaigre, 5 ml","Sel et poivre"],["Vinegar, 5 ml","Salt and pepper"]),
  R("c759906c-90a3-4b82-828b-fd286351a837","Lait fouetté protéiné et amandes","Protein Shake & Almonds",
    "quick-easy",3,[320,30,18,14],
    [("whey_powder",30,"Poudre de protéine (whey), 30 g (1 mesure)","Whey protein powder, 30 g (1 scoop)"),
     ("milk_2",250,"Lait 2 %, 250 ml","2% milk, 250 ml"),
     ("almonds",15,"Amandes, 15 g","Almonds, 15 g")],
    ["dairy","tree_nuts"],
    ["Mélange la poudre de protéine avec le lait au fouet ou au shaker.",
     "Sers avec les amandes à côté."],
    ["Mix the protein powder with the milk.","Serve with the almonds on the side."],
    "Aucune cuisson."),
  R("59c19abd-ac65-4502-b052-085b359b201f","Roulés de laitue à la dinde","Deli Turkey Lettuce Wraps",
    "quick-easy",8,[260,26,8,12],
    [("deli_turkey",120,"Dinde tranchée, 120 g","Sliced deli turkey, 120 g"),
     ("lettuce",60,"Grandes feuilles de laitue, 60 g","Large lettuce leaves, 60 g"),
     ("cheddar",30,"Fromage cheddar, 30 g","Cheddar cheese, 30 g"),
     ("mustard",8,"Moutarde, 8 g","Mustard, 8 g"),
     ("tomato",40,"Tomate, 40 g","Tomato, 40 g")],
    ["dairy"],
    ["Étale les feuilles de laitue.",
     "Garnis de dinde, de fromage, de tomate et de moutarde.",
     "Roule et sers."],
    ["Lay out the lettuce leaves.","Fill with turkey, cheese, tomato and mustard.","Roll and serve."],
    "Aucune cuisson. Garde la charcuterie au froid."),

  # ----- 3 muscle-gain (simple) -----
  R("8535516c-fd9c-40b4-9b03-f6fa4356f7e9","Bol énergétique prise de masse","Mass Building Trail Mix Bowl",
    "muscle-gain",10,[560,28,60,22],
    [("greek_yogurt_2",200,"Yogourt grec 2 %, 200 g","2% Greek yogurt, 200 g"),
     ("granola",40,"Granola, 40 g","Granola, 40 g"),
     ("trail_mix",40,"Mélange de randonnée, 40 g","Trail mix, 40 g"),
     ("banana",100,"Banane, 100 g","Banana, 100 g"),
     ("honey",15,"Miel, 15 g","Honey, 15 g")],
    ["dairy","gluten","tree_nuts","peanuts"],
    ["Verse le yogourt dans un grand bol.",
     "Ajoute le granola, le mélange de randonnée et la banane.",
     "Arrose de miel."],
    ["Spoon the yogurt into a large bowl.","Add the granola, trail mix and banana.","Drizzle with honey."],
    "Aucune cuisson. Le mélange de randonnée peut contenir arachides et noix."),
  R("3978fa66-a715-4973-98d5-896a7100fbfc","Riz sauté au poulet riche en protéines","High-Protein Chicken Fried Rice",
    "muscle-gain",25,[610,40,62,18],
    [("chicken_cooked",120,"Poulet cuit en dés, 120 g","Cooked diced chicken, 120 g"),
     ("rice_cooked",200,"Riz blanc cuit, 200 g","Cooked white rice, 200 g"),
     ("egg",50,"Oeuf, 50 g (1 gros œuf)","Egg, 50 g (1 large egg)"),
     ("peas_carrots",90,"Pois et carottes, 90 g","Peas and carrots, 90 g"),
     ("sesame_oil",12,"Huile de sésame, 12 ml","Sesame oil, 12 ml"),
     ("soy_sauce",12,"Sauce soya, 12 ml","Soy sauce, 12 ml")],
    ["eggs","soy","gluten","sesame"],
    ["Chauffe l'huile de sésame dans une grande poêle.",
     "Fais sauter les pois et carottes, pousse-les de côté et cuis l'œuf brouillé.",
     "Ajoute le riz et le poulet, réchauffe jusqu'à 74 °C pour la volaille.",
     "Assaisonne de sauce soya."],
    ["Heat the sesame oil in a large pan.","Saute the peas and carrots, push aside and scramble the egg.",
     "Add the rice and chicken, reheat until the poultry reaches 74 °C.","Season with soy sauce."],
    "Réchauffe la volaille jusqu'à 74 °C à cœur. La sauce soya contient du blé (gluten)."),
  R("36e08217-f804-4b2b-bad1-dbd044b07895","Bol protéiné du guerrier","Warrior Protein Bowl",
    "muscle-gain",20,[540,45,48,16],
    [("chicken_cooked",140,"Poulet cuit, 140 g","Cooked chicken, 140 g"),
     ("rice_cooked",150,"Riz blanc cuit, 150 g","Cooked white rice, 150 g"),
     ("black_beans",80,"Haricots noirs, égouttés, 80 g","Black beans, drained, 80 g"),
     ("corn",60,"Maïs en grains, 60 g","Corn, 60 g"),
     ("salsa",50,"Salsa, 50 g","Salsa, 50 g"),
     ("cheddar",20,"Fromage cheddar, 20 g","Cheddar cheese, 20 g")],
    ["dairy"],
    ["Réchauffe le riz, les haricots et le maïs.",
     "Ajoute le poulet cuit chaud (74 °C).",
     "Garnis de salsa et de fromage."],
    ["Reheat the rice, beans and corn.","Add the hot cooked chicken (74 °C).","Top with salsa and cheese."],
    "Réchauffe la volaille jusqu'à 74 °C à cœur."),
]

def pct(c, b):
    if b == 0: return 0.0 if c == 0 else 100.0
    return (c-b)/b*100.0

def compute(recipes):
    out = []
    for r in recipes:
        tot = [0.0,0.0,0.0,0.0]
        for key,g,*_ in r["ingredients"]:
            m = macro(key,g); tot = [a+b for a,b in zip(tot,m)]
        calc = {"calories":tot[0],"protein_g":tot[1],"carbs_g":tot[2],"fat_g":tot[3]}
        d = {k:pct(calc[k],r["base"][k]) for k in calc}
        ok = abs(d["calories"])<=10 and all(abs(d[k])<=15 for k in ("protein_g","carbs_g","fat_g"))
        out.append((r,calc,d,ok))
    return out

LIQUID_ML = {"milk_2","milk_skim","olive_oil","sesame_oil","maple_syrup","soy_sauce"}
SMALL = {"olive_oil","sesame_oil","maple_syrup","soy_sauce","honey","mayo","mustard",
         "chia","butter","whey_powder","walnuts","almonds","almond_butter","peanut_butter",
         "cheddar","feta","cream_cheese_l","granola","trail_mix"}

def err(calc, base):
    e = ((calc["calories"]-base["calories"])/base["calories"])**2 * 1.2
    for k in ("protein_g","carbs_g","fat_g"):
        e += ((calc[k]-base[k])/max(base[k],8))**2
    return e

def calc_of(ings):
    tot=[0.0,0,0,0]
    for key,g,*_ in ings:
        m=macro(key,g); tot=[a+b for a,b in zip(tot,m)]
    return {"calories":tot[0],"protein_g":tot[1],"carbs_g":tot[2],"fat_g":tot[3]}

GRAIN_MIN = {"oats_dry":35,"rice_cooked":100,"quinoa_cooked":90,"ww_flour":30}

def optimize(r):
    ings=[list(x) for x in r["ingredients"]]
    init=[x[1] for x in ings]
    lo=[]; hi=[]
    for (key,g,*_),i0 in zip(ings,init):
        if key in GRAIN_MIN:
            lo.append(GRAIN_MIN[key]); hi.append(round(2.4*i0))
        elif key in SMALL:
            lo.append(max(3, round(0.3*i0))); hi.append(round(min(2.2*i0, i0+20)))
        else:
            lo.append(max(8, round(0.4*i0))); hi.append(round(2.4*i0))
    base=r["base"]
    def cur(): return err(calc_of([(x[0],x[1]) for x in ings]), base)
    best=cur()
    for step in (25,10,5,2,1):
        improved=True
        while improved:
            improved=False
            for idx in range(len(ings)):
                for dv in (step,-step):
                    ng=ings[idx][1]+dv
                    if ng<lo[idx] or ng>hi[idx]: continue
                    old=ings[idx][1]; ings[idx][1]=ng
                    e=cur()
                    if e<best-1e-9: best=e; improved=True
                    else: ings[idx][1]=old
    # round nicely
    for x in ings:
        g=x[1]; x[1]= round(g/5)*5 if g>=40 else round(g)
        if x[1]<1: x[1]=1
    r["ingredients"]=[tuple(x) for x in ings]

for r in BATCH1:
    optimize(r)

pilot_res = compute(PILOT)
batch_res = compute(BATCH1)

def report(title,res):
    print(f"==== {title} ====")
    nfail=0
    for r,calc,d,ok in res:
        if not ok:
            nfail+=1
            print(f"FAIL  {r['name_fr']}")
            for k,lbl in [("calories","kcal"),("protein_g","prot"),("carbs_g","gluc"),("fat_g","lip")]:
                print(f"      {lbl}: base {r['base'][k]} calc {calc[k]:.1f} ecart {d[k]:+.1f}%")
    print(f"-- {nfail} FAIL / {len(res)}")
report("PILOT",pilot_res)
report("BATCH1",batch_res)

# -------------------------------------------------------------------- emit
OUT = "/home/user/desktop-tutorial/docs/recipes"
ALLERGEN_FR = {"gluten":"gluten","peanuts":"arachides","tree_nuts":"noix","fish":"poisson",
    "shellfish":"crustacés et mollusques","dairy":"produits laitiers","eggs":"œufs",
    "soy":"soya","sesame":"sésame"}
CAT_FR = {"breakfast":"Petit-déjeuner","quick-easy":"Rapide et facile","muscle-gain":"Prise de masse"}

def lig(s):
    for a,b in [("oeufs","œufs"),("Oeufs","Œufs"),("oeuf","œuf"),("Oeuf","Œuf"),
                ("coeur","cœur"),("Coeur","Cœur")]:
        s=s.replace(a,b)
    return s

def fmt(x): return f"{x:.0f}" if abs(x-round(x))<0.05 else f"{x:.1f}"

def disp_lists(r, is_pilot):
    fr=[]; en=[]
    for ing in r["ingredients"]:
        key,g,dfr,den = ing[0],ing[1],ing[2],ing[3]
        if is_pilot:
            fr.append(dfr); en.append(den)
        else:
            unit="ml" if key in LIQUID_ML else "g"
            fr.append(f"{dfr.split(',')[0].strip()}, {g} {unit}")
            en.append(f"{den.split(',')[0].strip()}, {g} {unit}")
    fr += r.get("extra_fr",[]); en += r.get("extra_en",[])
    return [lig(x) for x in fr], en

def to_json(res, is_pilot):
    out=[]
    for r,calc,d,ok in res:
        fr,en = disp_lists(r,is_pilot)
        out.append({
            "id":r["id"],"name_fr":lig(r["name_fr"]),"name":r["name"],
            "category":r["category"],"minutes":r["minutes"],"servings":1,
            "allergens":r["allergens"],"allergens_status":"a_verifier_par_humain",
            "nutrition_basis":"valeurs_approximatives_reference_CNF2015_USDA",
            "ingredients_fr":fr,"ingredients":en,
            "steps_fr":[lig(s) for s in r["steps_fr"]],"steps":r["steps_en"],
            "base":r["base"],"computed":{k:round(calc[k],1) for k in calc},
            "delta_pct":{k:round(d[k],1) for k in d},"within_tolerance":ok,
            "safety_fr":lig(r.get("safety_fr","")),
            "ingredient_sources":[{"item":lig(i[2].split(',')[0].strip()),
                                   "per_100g_source":lig(FOODS[i[0]][1]),"grams":i[1]} for i in r["ingredients"]],
        })
    return out

GLOBAL_NOTE = (
 "Valeurs nutritives **approximatives**. Le fichier CNF joint à la conversation est "
 "la *mise à jour* 2015 (fichiers ADD/CHANGE/DELETE, 608 aliments ajoutés surtout des "
 "aliments pour bébés); il ne contient pas les aliments de base (poulet, thon, yogourt, "
 "œufs, etc.), donc aucun code CNF officiel n'a pu être attribué. Les macros sont "
 "calculées à partir de valeurs de référence standard par 100 g (CNF 2015 / USDA) et "
 "restent à confirmer contre le **fichier complet** du CNF. Rien n'est écrit en base. "
 "Les allergènes de chaque recette sont **à vérifier par un humain**.")

def write_md(path, title, intro, res, is_pilot):
    md=[f"# {title}\n", intro+"\n", "## Note sur les valeurs nutritives\n", GLOBAL_NOTE+"\n",
        "Tolérance : calories 10 %, chaque macro 15 %. Portion : 1.\n"]
    for r,calc,d,ok in res:
        fr,en = disp_lists(r,is_pilot)
        md.append(f"## {lig(r['name_fr'])}\n")
        md.append(f"_{r['name']}_  \n")
        md.append(f"- Catégorie : {CAT_FR[r['category']]}")
        md.append(f"- Temps : {r['minutes']} minutes")
        md.append("- Portions : 1")
        md.append("- Valeurs : approximatives (non vérifiées par le CNF)")
        al = ", ".join(ALLERGEN_FR[a] for a in r["allergens"]) if r["allergens"] else "aucun des 9 prioritaires identifié"
        md.append(f"- Allergènes (à vérifier par un humain) : {al}\n")
        md.append("Ingrédients (1 portion) :")
        for x in fr: md.append(f"- {x}")
        md.append("\nÉtapes :")
        for i,s in enumerate(r["steps_fr"],1): md.append(f"{i}. {lig(s)}")
        md.append(f"\nSécurité : {lig(r.get('safety_fr',''))}\n")
        md.append("| Mesure | Base | Calculée | Écart |")
        md.append("| --- | ---: | ---: | ---: |")
        for k,l in [("calories","Calories (kcal)"),("protein_g","Protéines (g)"),("carbs_g","Glucides (g)"),("fat_g","Lipides (g)")]:
            md.append(f"| {l} | {fmt(r['base'][k])} | {fmt(calc[k])} | {d[k]:+.1f} % |")
        if ok:
            md.append("\nStatut : dans la tolérance.\n")
        else:
            bad=[l for k,l in [("calories","calories"),("protein_g","protéines"),("carbs_g","glucides"),("fat_g","lipides")] if abs(d[k])>(10 if k=="calories" else 15)]
            md.append(f"\nStatut : **HORS tolérance** ({', '.join(bad)}). À relire : ajuster la recette ou corriger les valeurs de la base.\n")
    with open(path,"w",encoding="utf-8") as f: f.write("\n".join(md)+"\n")

# JSON files
with open(os.path.join(OUT,"pilot.json"),"w",encoding="utf-8") as f:
    json.dump({"note":lig(GLOBAL_NOTE),"tolerance":{"calories_pct":10,"macro_pct":15},
               "recipes":to_json(pilot_res,True)},f,ensure_ascii=False,indent=2)
with open(os.path.join(OUT,"batch1.json"),"w",encoding="utf-8") as f:
    json.dump({"note":lig(GLOBAL_NOTE),"tolerance":{"calories_pct":10,"macro_pct":15},
               "recipes":to_json(batch_res,False)},f,ensure_ascii=False,indent=2)

write_md(os.path.join(OUT,"pilot.md"),"Recettes complètes - pilote de 10 (corrigé)",
         "Pilote corrigé (PR #110) : français québécois, allergènes jamais « aucun » par défaut, "
         "et migration avec `allergens_verified`. Fichiers pour relecture, rien en base.",
         pilot_res,True)
write_md(os.path.join(OUT,"batch1.md"),"Recettes complètes - lot 1 (30)",
         "Lot 1 : 20 petits-déjeuners, 7 rapides et faciles, 3 prise de masse. Même format que le "
         "pilote. Fichiers pour relecture, rien en base.",
         batch_res,False)

MIG = """-- PROPOSED, NOT APPLIED. Additive + replayable migration for complete recipes.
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

-- Replayable constraints: only added if missing (safe to run many times).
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

-- VERIFICATION:
--   select column_name, data_type from information_schema.columns
--     where table_schema='public' and table_name='recipes'
--       and column_name in ('allergens','servings','allergens_verified');
--
-- DISPLAY RULE (bloc G):
--   * Show "Contient : <allergenes>" ONLY when allergens_verified is true.
--   * Otherwise show "Allergenes non verifies" (never imply zero allergens).
--   * A recipe with empty allergens AND allergens_verified = false must NOT be
--     presented as allergen-free.
"""
with open(os.path.join(OUT,"proposed-migration.sql"),"w",encoding="utf-8") as f:
    f.write(MIG)

for p in ["pilot.md","pilot.json","batch1.md","batch1.json","proposed-migration.sql"]:
    print("wrote", os.path.join(OUT,p))
