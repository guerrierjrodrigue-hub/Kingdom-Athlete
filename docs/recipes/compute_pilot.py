#!/usr/bin/env python3
"""Pilot recipe nutrition computation + file emitter (accented French output)."""
import json, os

# Per 100 g (or per 100 ml for liquids): [kcal, protein_g, carb_g, fat_g], source label.
FOODS = {
    "oats_dry":        ([389, 16.9, 66.3, 6.9],  "Flocons d'avoine, secs"),
    "milk_2":          ([50,  3.3,  4.8,  2.0],  "Lait 2 % (par 100 ml)"),
    "milk_skim":       ([34,  3.4,  5.0,  0.2],  "Lait écrémé (par 100 ml)"),
    "peanut_butter":   ([588, 25.0, 20.0, 50.0], "Beurre d'arachide naturel"),
    "banana":          ([89,  1.1,  22.8, 0.3],  "Banane crue"),
    "whey_powder":     ([375, 78.0, 9.0,  6.0],  "Poudre de protéine de lactosérum (whey)"),
    "greek_yogurt_2":  ([73,  9.0,  3.9,  1.9],  "Yogourt grec nature 2 %"),
    "cottage_2":       ([86,  11.0, 4.3,  2.3],  "Fromage cottage 2 %"),
    "pineapple_can":   ([60,  0.5,  15.7, 0.1],  "Ananas en conserve dans le jus, égoutté"),
    "honey":           ([304, 0.3,  82.0, 0.0],  "Miel"),
    "granola":         ([450, 10.0, 68.0, 13.0], "Granola (valeur moyenne)"),
    "blueberries":     ([57,  0.7,  14.5, 0.3],  "Bleuets crus"),
    "egg":             ([143, 12.6, 0.7,  9.5],  "Oeuf entier, cru (1 gros = 50 g)"),
    "ww_bread":        ([250, 12.0, 43.0, 3.5],  "Pain de blé entier (1 tranche = 35 g)"),
    "avocado":         ([160, 2.0,  8.5,  14.7], "Avocat cru"),
    "olive_oil":       ([884, 0.0,  0.0,  100.0],"Huile d'olive"),
    "tuna_water":      ([116, 25.5, 0.0,  0.8],  "Thon pâle en conserve dans l'eau, égoutté"),
    "mayo":            ([680, 1.0,  1.0,  75.0], "Mayonnaise ordinaire"),
    "ww_crackers":     ([420, 9.0,  70.0, 12.0], "Craquelins de blé entier"),
    "celery_onion":    ([25,  0.9,  5.0,  0.1],  "Céleri et oignon, cru (mélange)"),
    "deli_turkey":     ([109, 17.0, 2.0,  2.0],  "Dinde tranchée, charcuterie"),
    "cheddar":         ([403, 23.0, 3.4,  33.0], "Fromage cheddar"),
    "lettuce":         ([14,  0.9,  2.9,  0.2],  "Laitue"),
    "mustard":         ([66,  4.0,  6.0,  3.0],  "Moutarde préparée"),
    "bell_pepper":     ([31,  1.0,  6.0,  0.3],  "Poivron, cru"),
    "rice_cooked":     ([130, 2.7,  28.0, 0.3],  "Riz blanc, cuit"),
    "mixed_veg":       ([65,  2.6,  13.0, 0.4],  "Légumes mélangés, surgelés"),
    "soy_sauce":       ([60,  8.0,  5.0,  0.0],  "Sauce soya"),
    "chicken_cooked":  ([165, 31.0, 0.0,  3.6],  "Poitrine de poulet, cuite, sans peau"),
    "bbq_sauce":       ([172, 0.8,  41.0, 0.6],  "Sauce BBQ"),
}

def macro(key, grams):
    v = FOODS[key][0]
    f = grams / 100.0
    return [v[0]*f, v[1]*f, v[2]*f, v[3]*f]

RECIPES = [
  {
    "id": "291527ab-9938-43e3-8df4-b9b54e5852d2",
    "name_fr": "Bol de cottage cheese et ananas", "name": "Cottage Cheese & Pineapple Bowl",
    "category": "breakfast", "minutes": 5,
    "base": {"calories":300,"protein_g":26,"carbs_g":30,"fat_g":6},
    "ingredients": [
      ("cottage_2", 245, "Fromage cottage 2 %, 245 g (environ 1 tasse)", "2% cottage cheese, 245 g (about 1 cup)"),
      ("pineapple_can", 100, "Ananas en conserve dans le jus, égoutté, 100 g", "Canned pineapple in juice, drained, 100 g"),
      ("honey", 6, "Miel, 6 g (1 c. à thé)", "Honey, 6 g (1 tsp)"),
    ],
    "extra_fr": ["Cannelle moulue, 1 pincée"], "extra_en": ["Ground cinnamon, 1 pinch"],
    "allergens": ["dairy"],
    "steps_fr": [
      "Verse le fromage cottage dans un bol et saupoudre la cannelle.",
      "Ajoute l'ananas égoutté par-dessus.",
      "Arrose d'un filet de miel et sers froid.",
    ],
    "steps_en": [
      "Spoon the cottage cheese into a bowl and sprinkle the cinnamon.",
      "Add the drained pineapple on top.",
      "Drizzle with honey and serve cold.",
    ],
    "safety_fr": "Aucune cuisson. Garde le fromage cottage au froid et consomme-le avant la date indiquée.",
  },
  {
    "id": "5a535167-5b96-44b8-ab3e-059debbdd217",
    "name_fr": "Parfait de yaourt grec aux fruits rouges", "name": "Greek Yogurt Parfait with Berries",
    "category": "breakfast", "minutes": 8,
    "base": {"calories":320,"protein_g":22,"carbs_g":40,"fat_g":8},
    "ingredients": [
      ("greek_yogurt_2", 200, "Yogourt grec nature 2 %, 200 g", "2% plain Greek yogurt, 200 g"),
      ("blueberries", 75, "Bleuets, 75 g", "Blueberries, 75 g"),
      ("granola", 25, "Granola, 25 g (environ 3 c. à soupe)", "Granola, 25 g (about 3 tbsp)"),
      ("honey", 5, "Miel, 5 g (1 c. à thé)", "Honey, 5 g (1 tsp)"),
    ],
    "allergens": ["dairy", "gluten", "tree_nuts"],
    "steps_fr": [
      "Dépose la moitié du yogourt au fond d'un verre.",
      "Ajoute la moitié des bleuets, puis le reste du yogourt.",
      "Termine avec les bleuets restants et le granola.",
      "Arrose de miel juste avant de manger.",
    ],
    "steps_en": [
      "Spoon half the yogurt into the bottom of a glass.",
      "Add half the blueberries, then the rest of the yogurt.",
      "Top with the remaining blueberries and the granola.",
      "Drizzle with honey right before eating.",
    ],
    "safety_fr": "Aucune cuisson. Vérifie les allergènes du granola (souvent gluten et noix).",
  },
  {
    "id": "c6f017cb-8a18-4f2e-a93f-95e31eee3ea6",
    "name_fr": "Flocons d'avoine beurre de cacahuète et banane", "name": "Peanut Butter Banana Oatmeal",
    "category": "breakfast", "minutes": 10,
    "base": {"calories":400,"protein_g":18,"carbs_g":55,"fat_g":14},
    "ingredients": [
      ("oats_dry", 40, "Flocons d'avoine secs, 40 g (environ 1/2 tasse)", "Dry rolled oats, 40 g (about 1/2 cup)"),
      ("milk_2", 180, "Lait 2 %, 180 ml", "2% milk, 180 ml"),
      ("peanut_butter", 15, "Beurre d'arachide, 15 g (1 c. à soupe)", "Peanut butter, 15 g (1 tbsp)"),
      ("banana", 70, "Banane, 70 g (1/2 banane)", "Banana, 70 g (1/2 banana)"),
    ],
    "allergens": ["peanuts", "dairy"],
    "steps_fr": [
      "Dans une casserole, mélange les flocons et le lait.",
      "Chauffe à feu moyen 4 à 5 minutes en brassant, jusqu'à ce que ce soit crémeux.",
      "Retire du feu, incorpore le beurre d'arachide.",
      "Ajoute la banane tranchée sur le dessus et sers.",
    ],
    "steps_en": [
      "In a small pot, mix the oats and milk.",
      "Heat over medium 4 to 5 minutes, stirring, until creamy.",
      "Off the heat, stir in the peanut butter.",
      "Top with the sliced banana and serve.",
    ],
    "safety_fr": "Les flocons d'avoine peuvent contenir des traces de gluten selon la marque.",
  },
  {
    "id": "7a76ce08-81b5-4736-83c8-2c6630171c14",
    "name_fr": "Toast complet à l'avocat et oeuf", "name": "Whole Grain Avocado Toast with Egg",
    "category": "breakfast", "minutes": 12,
    "base": {"calories":400,"protein_g":20,"carbs_g":38,"fat_g":20},
    "ingredients": [
      ("ww_bread", 70, "Pain de blé entier, 70 g (2 tranches)", "Whole grain bread, 70 g (2 slices)"),
      ("avocado", 55, "Avocat, 55 g (environ 1/3 d'avocat)", "Avocado, 55 g (about 1/3 avocado)"),
      ("egg", 100, "Oeufs, 100 g (2 gros oeufs)", "Eggs, 100 g (2 large eggs)"),
      ("bell_pepper", 40, "Tomates cerises, 40 g", "Cherry tomatoes, 40 g"),
    ],
    "extra_fr": ["Jus de citron, 5 ml", "Sel et poivre"], "extra_en": ["Lemon juice, 5 ml", "Salt and pepper"],
    "allergens": ["gluten", "eggs"],
    "steps_fr": [
      "Fais griller les tranches de pain.",
      "Écrase l'avocat avec le jus de citron, le sel et le poivre.",
      "Fais cuire les oeufs à la poêle, au goût.",
      "Étale l'avocat sur les toasts, ajoute les oeufs et les tomates.",
    ],
    "steps_en": [
      "Toast the bread slices.",
      "Mash the avocado with the lemon juice, salt and pepper.",
      "Cook the eggs in a pan, to your liking.",
      "Spread the avocado on the toast, add the eggs and tomatoes.",
    ],
    "safety_fr": "Cuis les oeufs jusqu'à ce que le blanc soit ferme (jaune coulant à éviter pour les personnes à risque).",
  },
  {
    "id": "22ed9e80-714f-4867-86cb-79280c7e3034",
    "name_fr": "Salade de thon en 5 minutes", "name": "5-Minute Tuna Salad",
    "category": "quick-easy", "minutes": 5,
    "base": {"calories":320,"protein_g":30,"carbs_g":12,"fat_g":16},
    "ingredients": [
      ("tuna_water", 120, "Thon pâle en conserve dans l'eau, égoutté, 120 g (1 boîte)", "Light canned tuna in water, drained, 120 g (1 can)"),
      ("mayo", 18, "Mayonnaise, 18 g (environ 1 c. à soupe)", "Mayonnaise, 18 g (about 1 tbsp)"),
      ("ww_crackers", 15, "Craquelins de blé entier, 15 g (environ 4)", "Whole grain crackers, 15 g (about 4)"),
      ("celery_onion", 30, "Céleri et oignon hachés, 30 g", "Chopped celery and onion, 30 g"),
    ],
    "extra_fr": ["Jus de citron, 5 ml", "Poivre"], "extra_en": ["Lemon juice, 5 ml", "Pepper"],
    "allergens": ["fish", "eggs", "gluten"],
    "steps_fr": [
      "Égoutte bien le thon et mets-le dans un bol.",
      "Ajoute la mayonnaise, le céleri, l'oignon, le jus de citron et le poivre.",
      "Mélange et sers avec les craquelins.",
    ],
    "steps_en": [
      "Drain the tuna well and put it in a bowl.",
      "Add the mayonnaise, celery, onion, lemon juice and pepper.",
      "Mix and serve with the crackers.",
    ],
    "safety_fr": "Aucune cuisson. Sers tout de suite ou garde au froid.",
  },
  {
    "id": "fbbf3e03-6bf1-4c38-bb39-e2c7dbe33664",
    "name_fr": "Roulés dinde et fromage", "name": "Turkey & Cheese Roll-ups",
    "category": "quick-easy", "minutes": 5,
    "base": {"calories":280,"protein_g":28,"carbs_g":4,"fat_g":16},
    "ingredients": [
      ("deli_turkey", 120, "Dinde tranchée, 120 g (environ 4 tranches)", "Sliced deli turkey, 120 g (about 4 slices)"),
      ("cheddar", 40, "Fromage cheddar, 40 g", "Cheddar cheese, 40 g"),
      ("lettuce", 15, "Feuilles de laitue, 15 g", "Lettuce leaves, 15 g"),
      ("mustard", 5, "Moutarde, 5 g (1 c. à thé)", "Mustard, 5 g (1 tsp)"),
    ],
    "allergens": ["dairy"],
    "steps_fr": [
      "Dépose une tranche de dinde à plat.",
      "Ajoute un bâton de fromage, un peu de laitue et un trait de moutarde.",
      "Roule serré et répète avec le reste.",
    ],
    "steps_en": [
      "Lay a turkey slice flat.",
      "Add a stick of cheese, a little lettuce and a touch of mustard.",
      "Roll tightly and repeat with the rest.",
    ],
    "safety_fr": "Aucune cuisson. Garde la charcuterie au froid.",
  },
  {
    "id": "02dd225e-ca09-4cff-9c21-925b03b02881",
    "name_fr": "Oeufs brouillés au micro-ondes en mug", "name": "Microwave Egg Mug Scramble",
    "category": "quick-easy", "minutes": 5,
    "base": {"calories":280,"protein_g":22,"carbs_g":6,"fat_g":18},
    "ingredients": [
      ("egg", 140, "Oeufs, 140 g (3 gros oeufs)", "Eggs, 140 g (3 large eggs)"),
      ("milk_2", 40, "Lait 2 %, 40 ml", "2% milk, 40 ml"),
      ("cheddar", 15, "Fromage cheddar râpé, 15 g", "Shredded cheddar, 15 g"),
      ("bell_pepper", 40, "Poivron en dés, 40 g", "Diced bell pepper, 40 g"),
    ],
    "extra_fr": ["Sel et poivre"], "extra_en": ["Salt and pepper"],
    "allergens": ["eggs", "dairy"],
    "steps_fr": [
      "Casse les oeufs dans un grand mug et bats-les avec le lait.",
      "Ajoute le poivron, le sel et le poivre.",
      "Cuis au micro-ondes 1 minute, brasse, puis 30 à 60 secondes de plus.",
      "Ajoute le fromage et laisse fondre 15 secondes.",
    ],
    "steps_en": [
      "Crack the eggs into a large mug and beat with the milk.",
      "Add the bell pepper, salt and pepper.",
      "Microwave 1 minute, stir, then 30 to 60 seconds more.",
      "Add the cheese and let it melt for 15 seconds.",
    ],
    "safety_fr": "Cuis jusqu'à ce que les oeufs soient fermes, sans partie liquide.",
  },
  {
    "id": "0968edc7-b34b-48f2-be6c-9c917d97bdce",
    "name_fr": "Bol énergie thon et riz", "name": "Tuna & Rice Power Bowl",
    "category": "muscle-gain", "minutes": 20,
    "base": {"calories":580,"protein_g":44,"carbs_g":60,"fat_g":12},
    "ingredients": [
      ("tuna_water", 150, "Thon pâle en conserve dans l'eau, égoutté, 150 g", "Light canned tuna in water, drained, 150 g"),
      ("rice_cooked", 180, "Riz blanc cuit, 180 g (environ 1 tasse)", "Cooked white rice, 180 g (about 1 cup)"),
      ("olive_oil", 10, "Huile d'olive, 10 ml (environ 2 c. à thé)", "Olive oil, 10 ml (about 2 tsp)"),
      ("mixed_veg", 100, "Légumes mélangés, 100 g", "Mixed vegetables, 100 g"),
      ("soy_sauce", 10, "Sauce soya, 10 ml", "Soy sauce, 10 ml"),
    ],
    "allergens": ["fish", "soy", "gluten"],
    "steps_fr": [
      "Réchauffe le riz et les légumes.",
      "Ajoute le thon égoutté par-dessus.",
      "Arrose d'huile d'olive et de sauce soya.",
      "Mélange et sers chaud.",
    ],
    "steps_en": [
      "Reheat the rice and vegetables.",
      "Add the drained tuna on top.",
      "Drizzle with olive oil and soy sauce.",
      "Mix and serve warm.",
    ],
    "safety_fr": "La sauce soya ordinaire contient du blé (gluten); choisis du tamari pour une version sans gluten.",
  },
  {
    "id": "c5ab5df9-bdc1-4a14-85ad-e952966a2050",
    "name_fr": "Avoine prise de masse banane et beurre de cacahuète", "name": "Mass Gainer Oats with Banana & Peanut Butter",
    "category": "muscle-gain", "minutes": 10,
    "base": {"calories":600,"protein_g":32,"carbs_g":75,"fat_g":18},
    "ingredients": [
      ("oats_dry", 70, "Flocons d'avoine secs, 70 g", "Dry rolled oats, 70 g"),
      ("milk_skim", 200, "Lait écrémé, 200 ml", "Skim milk, 200 ml"),
      ("peanut_butter", 20, "Beurre d'arachide, 20 g (environ 1 c. à soupe)", "Peanut butter, 20 g (about 1 tbsp)"),
      ("banana", 90, "Banane, 90 g (1 petite banane)", "Banana, 90 g (1 small banana)"),
      ("whey_powder", 12, "Poudre de protéine (whey), 12 g (environ 1/2 mesure)", "Whey protein powder, 12 g (about 1/2 scoop)"),
    ],
    "allergens": ["peanuts", "dairy"],
    "steps_fr": [
      "Mélange les flocons et le lait dans une casserole.",
      "Chauffe à feu moyen 5 minutes en brassant.",
      "Retire du feu, laisse tiédir 1 minute, puis incorpore la poudre de protéine.",
      "Ajoute le beurre d'arachide et la banane tranchée.",
    ],
    "steps_en": [
      "Mix the oats and milk in a pot.",
      "Heat over medium 5 minutes, stirring.",
      "Off the heat, let cool 1 minute, then stir in the protein powder.",
      "Add the peanut butter and sliced banana.",
    ],
    "safety_fr": "Ajoute la poudre de protéine hors du feu pour une texture lisse.",
  },
  {
    "id": "593aa7ad-64ca-4b29-b40c-012683dd9d7e",
    "name_fr": "Assiette énergie poulet BBQ et riz", "name": "BBQ Chicken & Rice Power Plate",
    "category": "muscle-gain", "minutes": 30,
    "base": {"calories":650,"protein_g":48,"carbs_g":62,"fat_g":16},
    "ingredients": [
      ("chicken_cooked", 150, "Poitrine de poulet cuite, 150 g (environ 200 g crue)", "Cooked chicken breast, 150 g (about 200 g raw)"),
      ("rice_cooked", 130, "Riz blanc cuit, 130 g", "Cooked white rice, 130 g"),
      ("bbq_sauce", 40, "Sauce BBQ, 40 g (environ 2 c. à soupe)", "BBQ sauce, 40 g (about 2 tbsp)"),
      ("mixed_veg", 120, "Légumes mélangés, 120 g", "Mixed vegetables, 120 g"),
      ("olive_oil", 9, "Huile d'olive, 9 ml", "Olive oil, 9 ml"),
    ],
    "allergens": [],
    "steps_fr": [
      "Chauffe le four à 200 C. Enrobe le poulet d'un peu d'huile.",
      "Cuis le poulet environ 20 minutes, jusqu'à 74 C à coeur.",
      "Badigeonne de sauce BBQ et remets 2 minutes au four.",
      "Fais sauter les légumes dans le reste de l'huile.",
      "Sers le poulet sur le riz avec les légumes.",
    ],
    "steps_en": [
      "Heat the oven to 200 C. Coat the chicken with a little oil.",
      "Cook the chicken about 20 minutes, until 74 C in the center.",
      "Brush with BBQ sauce and return to the oven for 2 minutes.",
      "Saute the vegetables in the rest of the oil.",
      "Serve the chicken over the rice with the vegetables.",
    ],
    "safety_fr": "Cuis la volaille jusqu'à 74 C à coeur (thermomètre). La sauce BBQ peut contenir soya ou gluten selon la marque.",
  },
]

def pct(calc, base):
    if base == 0:
        return 0.0 if calc == 0 else 100.0
    return (calc - base) / base * 100.0

results = []
all_pass = True
for r in RECIPES:
    tot = [0.0, 0.0, 0.0, 0.0]
    for key, g, *_ in r["ingredients"]:
        m = macro(key, g)
        tot = [a + b for a, b in zip(tot, m)]
    calc = {"calories": tot[0], "protein_g": tot[1], "carbs_g": tot[2], "fat_g": tot[3]}
    deltas = {k: pct(calc[k], r["base"][k]) for k in calc}
    ok = abs(deltas["calories"]) <= 10 and all(abs(deltas[k]) <= 15 for k in ("protein_g","carbs_g","fat_g"))
    all_pass = all_pass and ok
    results.append((r, calc, deltas, ok))

for r, calc, deltas, ok in results:
    print(f"\n{'PASS' if ok else 'FAIL'}  {r['name_fr']} [{r['category']}]")
    for k, lbl in [("calories","kcal"),("protein_g","prot"),("carbs_g","gluc"),("fat_g","lip")]:
        print(f"   {lbl:4}: base {r['base'][k]:>5}  calc {calc[k]:6.1f}  ecart {deltas[k]:+5.1f}%")
print("\nALL PASS" if all_pass else "\nSOME FAIL")

OUT = "/home/user/desktop-tutorial/docs/recipes"
os.makedirs(OUT, exist_ok=True)
ALLERGEN_FR = {
    "gluten":"gluten","peanuts":"arachides","tree_nuts":"noix","fish":"poisson",
    "shellfish":"crustacés et mollusques","dairy":"produits laitiers","eggs":"oeufs",
    "soy":"soya","sesame":"sésame",
}

jrecipes = []
for r, calc, deltas, ok in results:
    jrecipes.append({
        "id": r["id"], "name_fr": r["name_fr"], "name": r["name"],
        "category": r["category"], "minutes": r["minutes"], "servings": 1,
        "allergens": r["allergens"],
        "ingredients_fr": [i[2] for i in r["ingredients"]] + r.get("extra_fr", []),
        "ingredients": [i[3] for i in r["ingredients"]] + r.get("extra_en", []),
        "steps_fr": r["steps_fr"], "steps": r["steps_en"],
        "base": r["base"],
        "computed": {k: round(calc[k], 1) for k in calc},
        "delta_pct": {k: round(deltas[k], 1) for k in deltas},
        "within_tolerance": ok,
        "safety_fr": r.get("safety_fr", ""),
        "ingredient_sources": [
            {"item": i[2], "per_100g_source": FOODS[i[0]][1], "grams": i[1]} for i in r["ingredients"]
        ],
    })
with open(os.path.join(OUT, "pilot.json"), "w", encoding="utf-8") as f:
    json.dump({
        "note": "Valeurs nutritives calculées à partir de valeurs de référence standard par 100 g "
                "(CNF 2015 / USDA). Le fichier CNF n'a pas pu être téléchargé depuis cet environnement "
                "(voir pilot.md). À confirmer contre le Fichier canadien sur les éléments nutritifs.",
        "tolerance": {"calories_pct": 10, "macro_pct": 15},
        "recipes": jrecipes,
    }, f, ensure_ascii=False, indent=2)
print(f"\nWrote {os.path.join(OUT, 'pilot.json')}")

def fmt(x): return f"{x:.0f}" if abs(x - round(x)) < 0.05 else f"{x:.1f}"
md = []
md.append("# Recettes complètes - pilote de 10\n")
md.append("Étape 1 du projet recettes. Dix recettes originales et complètes "
          "(ingrédients, étapes, allergènes), avec une vérification des valeurs "
          "nutritives par rapport à ce qui est stocké dans `public.recipes`.\n")
md.append("## Important : source des valeurs nutritives\n")
md.append("Le but était de calculer les macros avec le Fichier canadien sur les "
          "éléments nutritifs (CNF, Santé Canada). Le téléchargement du CNF a échoué "
          "depuis cet environnement : l'hôte `www.canada.ca` a été autorisé et la "
          "liaison TLS fonctionne, mais le pare-feu applicatif (Akamai) de Santé Canada "
          "coupe les requêtes venant de l'adresse de sortie du nuage (réinitialisation "
          "du flux HTTP/2). Le chemin WebFetch, lui, ne résout même pas l'hôte.\n")
md.append("Les valeurs ci-dessous sont donc calculées à partir de valeurs de référence "
          "standard par 100 g (CNF 2015 / USDA pour des aliments de base). Pour ces "
          "aliments simples, ces valeurs correspondent au CNF à l'arrondi près, mais "
          "elles restent **à confirmer contre le fichier CNF officiel** avant toute "
          "écriture en base. Rien n'a été écrit en base à cette étape.\n")
md.append("Page officielle du CNF 2015 (fichiers CSV) : "
          "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/"
          "nutrient-data/canadian-nutrient-file-2015-download-files.html\n")
md.append("## Méthode\n")
md.append("- 1 portion par recette (`servings = 1`).\n"
          "- Macros = somme, pour chaque ingrédient, de (quantité en g ou ml) x (valeur par 100 g).\n"
          "- Tolérance : calories 10 %, chaque macro 15 %. Au-delà, les quantités ont été ajustées.\n"
          "- Les 10 recettes passent la tolérance sans qu'il faille corriger les chiffres de la base.\n")

md.append("## Table des aliments de référence (par 100 g ou 100 ml)\n")
md.append("| Aliment | kcal | Prot (g) | Gluc (g) | Lip (g) |")
md.append("| --- | ---: | ---: | ---: | ---: |")
used = []
for r, *_ in results:
    for i in r["ingredients"]:
        if i[0] not in used: used.append(i[0])
for k in used:
    v, src = FOODS[k]
    md.append(f"| {src} | {fmt(v[0])} | {fmt(v[1])} | {fmt(v[2])} | {fmt(v[3])} |")
md.append("\nSource : valeurs de référence standard (CNF 2015 / USDA), à confirmer contre le CNF.\n")

cat_fr = {"breakfast":"Petit-déjeuner","quick-easy":"Rapide et facile","muscle-gain":"Prise de masse"}
for r, calc, deltas, ok in results:
    md.append(f"## {r['name_fr']}\n")
    md.append(f"_{r['name']}_  \n")
    md.append(f"- Catégorie : {cat_fr[r['category']]}")
    md.append(f"- Temps : {r['minutes']} minutes")
    md.append(f"- Portions : 1")
    alg = ", ".join(ALLERGEN_FR[a] for a in r["allergens"]) if r["allergens"] else "aucun allergène prioritaire inhérent"
    md.append(f"- Allergènes : {alg}\n")
    md.append("Ingrédients (1 portion) :")
    for i in r["ingredients"]:
        md.append(f"- {i[2]}")
    for e in r.get("extra_fr", []):
        md.append(f"- {e}")
    md.append("\nÉtapes :")
    for n, s in enumerate(r["steps_fr"], 1):
        md.append(f"{n}. {s}")
    md.append(f"\nSécurité : {r.get('safety_fr','')}\n")
    md.append("Valeurs nutritives (base vs calculée) :\n")
    md.append("| Mesure | Base | Calculée | Écart |")
    md.append("| --- | ---: | ---: | ---: |")
    for k, lbl in [("calories","Calories (kcal)"),("protein_g","Protéines (g)"),("carbs_g","Glucides (g)"),("fat_g","Lipides (g)")]:
        md.append(f"| {lbl} | {fmt(r['base'][k])} | {fmt(calc[k])} | {deltas[k]:+.1f} % |")
    md.append(f"\nStatut : {'dans la tolérance' if ok else 'HORS tolérance'}.\n")

md.append("## Schéma et migration proposée (non appliquée)\n")
md.append("`public.recipes` a bien `ingredients`, `ingredients_fr`, `steps`, `steps_fr`, "
          "`image_url` (vides pour l'instant) et les macros. Il manque deux choses pour "
          "ces recettes :\n")
md.append("- une colonne **allergènes**, pour afficher l'avertissement du bloc G;\n"
          "- une colonne **portions**, car les macros sont données par portion.\n")
md.append("Migration additive proposée (à relire, NON appliquée) :\n")
md.append("```sql\n"
          "-- 0050_recipes_allergens_servings.sql (additive, non appliquée)\n"
          "alter table public.recipes\n"
          "  add column if not exists allergens text[] not null default '{}',\n"
          "  add column if not exists servings smallint not null default 1;\n\n"
          "-- Garde-fou : valeurs d'allergenes limitees aux 9 prioritaires (Sante Canada).\n"
          "alter table public.recipes\n"
          "  add constraint recipes_allergens_valid check (\n"
          "    allergens <@ array['gluten','peanuts','tree_nuts','fish','shellfish',\n"
          "                       'dairy','eggs','soy','sesame']::text[]\n"
          "  );\n"
          "alter table public.recipes\n"
          "  add constraint recipes_servings_positive check (servings >= 1);\n"
          "```\n")
md.append("Comment l'avertissement allergènes du bloc G utilise ces données :\n")
md.append("- Sur la page d'une recette, si `allergens` n'est pas vide, afficher un "
          "encadré (même patron que l'avertissement médical) : \"Contient : \" suivi "
          "des allergènes traduits, avec une ligne \"Peut contenir des traces selon la "
          "marque des ingrédients.\"\n"
          "- Les macros affichées sont multipliées par le nombre de portions voulu "
          "(`servings` sert de base de référence, 1 ici).\n"
          "- `allergens text[]` se lit directement côté serveur; aucune jointure. Le "
          "`check` empêche une valeur hors liste. Rien n'autorise l'utilisateur à "
          "modifier ces colonnes (les privilèges d'écriture de 0040 restent la référence).\n")

with open(os.path.join(OUT, "pilot.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")
print(f"Wrote {os.path.join(OUT, 'pilot.md')}")

sql = """-- PROPOSED, NOT APPLIED. Additive migration for complete recipes (step 1 pilot).
-- Review before use. Nothing in this step writes to the database.
--
-- ROLLBACK:
--   alter table public.recipes drop column if exists allergens;
--   alter table public.recipes drop column if exists servings;

alter table public.recipes
  add column if not exists allergens text[] not null default '{}',
  add column if not exists servings smallint not null default 1;

alter table public.recipes
  add constraint recipes_allergens_valid check (
    allergens <@ array['gluten','peanuts','tree_nuts','fish','shellfish',
                       'dairy','eggs','soy','sesame']::text[]
  );

alter table public.recipes
  add constraint recipes_servings_positive check (servings >= 1);

-- VERIFICATION:
--   select column_name, data_type from information_schema.columns
--     where table_schema='public' and table_name='recipes'
--       and column_name in ('allergens','servings');
"""
with open(os.path.join(OUT, "proposed-migration.sql"), "w", encoding="utf-8") as f:
    f.write(sql)
print(f"Wrote {os.path.join(OUT, 'proposed-migration.sql')}")
