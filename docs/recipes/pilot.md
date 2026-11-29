# Recettes complètes - pilote de 10

Étape 1 du projet recettes. Dix recettes originales et complètes (ingrédients, étapes, allergènes), avec une vérification des valeurs nutritives par rapport à ce qui est stocké dans `public.recipes`.

## Important : source des valeurs nutritives

Le but était de calculer les macros avec le Fichier canadien sur les éléments nutritifs (CNF, Santé Canada). Le téléchargement du CNF a échoué depuis cet environnement : l'hôte `www.canada.ca` a été autorisé et la liaison TLS fonctionne, mais le pare-feu applicatif (Akamai) de Santé Canada coupe les requêtes venant de l'adresse de sortie du nuage (réinitialisation du flux HTTP/2). Le chemin WebFetch, lui, ne résout même pas l'hôte.

Les valeurs ci-dessous sont donc calculées à partir de valeurs de référence standard par 100 g (CNF 2015 / USDA pour des aliments de base). Pour ces aliments simples, ces valeurs correspondent au CNF à l'arrondi près, mais elles restent **à confirmer contre le fichier CNF officiel** avant toute écriture en base. Rien n'a été écrit en base à cette étape.

Page officielle du CNF 2015 (fichiers CSV) : https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/nutrient-data/canadian-nutrient-file-2015-download-files.html

## Méthode

- 1 portion par recette (`servings = 1`).
- Macros = somme, pour chaque ingrédient, de (quantité en g ou ml) x (valeur par 100 g).
- Tolérance : calories 10 %, chaque macro 15 %. Au-delà, les quantités ont été ajustées.
- Les 10 recettes passent la tolérance sans qu'il faille corriger les chiffres de la base.

## Table des aliments de référence (par 100 g ou 100 ml)

| Aliment | kcal | Prot (g) | Gluc (g) | Lip (g) |
| --- | ---: | ---: | ---: | ---: |
| Fromage cottage 2 % | 86 | 11 | 4.3 | 2.3 |
| Ananas en conserve dans le jus, égoutté | 60 | 0.5 | 15.7 | 0.1 |
| Miel | 304 | 0.3 | 82 | 0 |
| Yogourt grec nature 2 % | 73 | 9 | 3.9 | 1.9 |
| Bleuets crus | 57 | 0.7 | 14.5 | 0.3 |
| Granola (valeur moyenne) | 450 | 10 | 68 | 13 |
| Flocons d'avoine, secs | 389 | 16.9 | 66.3 | 6.9 |
| Lait 2 % (par 100 ml) | 50 | 3.3 | 4.8 | 2 |
| Beurre d'arachide naturel | 588 | 25 | 20 | 50 |
| Banane crue | 89 | 1.1 | 22.8 | 0.3 |
| Pain de blé entier (1 tranche = 35 g) | 250 | 12 | 43 | 3.5 |
| Avocat cru | 160 | 2 | 8.5 | 14.7 |
| Oeuf entier, cru (1 gros = 50 g) | 143 | 12.6 | 0.7 | 9.5 |
| Poivron, cru | 31 | 1 | 6 | 0.3 |
| Thon pâle en conserve dans l'eau, égoutté | 116 | 25.5 | 0 | 0.8 |
| Mayonnaise ordinaire | 680 | 1 | 1 | 75 |
| Craquelins de blé entier | 420 | 9 | 70 | 12 |
| Céleri et oignon, cru (mélange) | 25 | 0.9 | 5 | 0.1 |
| Dinde tranchée, charcuterie | 109 | 17 | 2 | 2 |
| Fromage cheddar | 403 | 23 | 3.4 | 33 |
| Laitue | 14 | 0.9 | 2.9 | 0.2 |
| Moutarde préparée | 66 | 4 | 6 | 3 |
| Riz blanc, cuit | 130 | 2.7 | 28 | 0.3 |
| Huile d'olive | 884 | 0 | 0 | 100 |
| Légumes mélangés, surgelés | 65 | 2.6 | 13 | 0.4 |
| Sauce soya | 60 | 8 | 5 | 0 |
| Lait écrémé (par 100 ml) | 34 | 3.4 | 5 | 0.2 |
| Poudre de protéine de lactosérum (whey) | 375 | 78 | 9 | 6 |
| Poitrine de poulet, cuite, sans peau | 165 | 31 | 0 | 3.6 |
| Sauce BBQ | 172 | 0.8 | 41 | 0.6 |

Source : valeurs de référence standard (CNF 2015 / USDA), à confirmer contre le CNF.

## Bol de cottage cheese et ananas

_Cottage Cheese & Pineapple Bowl_  

- Catégorie : Petit-déjeuner
- Temps : 5 minutes
- Portions : 1
- Allergènes : produits laitiers

Ingrédients (1 portion) :
- Fromage cottage 2 %, 245 g (environ 1 tasse)
- Ananas en conserve dans le jus, égoutté, 100 g
- Miel, 6 g (1 c. à thé)
- Cannelle moulue, 1 pincée

Étapes :
1. Verse le fromage cottage dans un bol et saupoudre la cannelle.
2. Ajoute l'ananas égoutté par-dessus.
3. Arrose d'un filet de miel et sers froid.

Sécurité : Aucune cuisson. Garde le fromage cottage au froid et consomme-le avant la date indiquée.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 300 | 288.9 | -3.7 % |
| Protéines (g) | 26 | 27.5 | +5.6 % |
| Glucides (g) | 30 | 31.2 | +3.9 % |
| Lipides (g) | 6 | 5.7 | -4.4 % |

Statut : dans la tolérance.

## Parfait de yaourt grec aux fruits rouges

_Greek Yogurt Parfait with Berries_  

- Catégorie : Petit-déjeuner
- Temps : 8 minutes
- Portions : 1
- Allergènes : produits laitiers, gluten, noix

Ingrédients (1 portion) :
- Yogourt grec nature 2 %, 200 g
- Bleuets, 75 g
- Granola, 25 g (environ 3 c. à soupe)
- Miel, 5 g (1 c. à thé)

Étapes :
1. Dépose la moitié du yogourt au fond d'un verre.
2. Ajoute la moitié des bleuets, puis le reste du yogourt.
3. Termine avec les bleuets restants et le granola.
4. Arrose de miel juste avant de manger.

Sécurité : Aucune cuisson. Vérifie les allergènes du granola (souvent gluten et noix).

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 320 | 316.4 | -1.1 % |
| Protéines (g) | 22 | 21 | -4.4 % |
| Glucides (g) | 40 | 39.8 | -0.6 % |
| Lipides (g) | 8 | 7.3 | -9.1 % |

Statut : dans la tolérance.

## Flocons d'avoine beurre de cacahuète et banane

_Peanut Butter Banana Oatmeal_  

- Catégorie : Petit-déjeuner
- Temps : 10 minutes
- Portions : 1
- Allergènes : arachides, produits laitiers

Ingrédients (1 portion) :
- Flocons d'avoine secs, 40 g (environ 1/2 tasse)
- Lait 2 %, 180 ml
- Beurre d'arachide, 15 g (1 c. à soupe)
- Banane, 70 g (1/2 banane)

Étapes :
1. Dans une casserole, mélange les flocons et le lait.
2. Chauffe à feu moyen 4 à 5 minutes en brassant, jusqu'à ce que ce soit crémeux.
3. Retire du feu, incorpore le beurre d'arachide.
4. Ajoute la banane tranchée sur le dessus et sers.

Sécurité : Les flocons d'avoine peuvent contenir des traces de gluten selon la marque.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 400 | 396.1 | -1.0 % |
| Protéines (g) | 18 | 17.2 | -4.3 % |
| Glucides (g) | 55 | 54.1 | -1.6 % |
| Lipides (g) | 14 | 14.1 | +0.5 % |

Statut : dans la tolérance.

## Toast complet à l'avocat et oeuf

_Whole Grain Avocado Toast with Egg_  

- Catégorie : Petit-déjeuner
- Temps : 12 minutes
- Portions : 1
- Allergènes : gluten, oeufs

Ingrédients (1 portion) :
- Pain de blé entier, 70 g (2 tranches)
- Avocat, 55 g (environ 1/3 d'avocat)
- Oeufs, 100 g (2 gros oeufs)
- Tomates cerises, 40 g
- Jus de citron, 5 ml
- Sel et poivre

Étapes :
1. Fais griller les tranches de pain.
2. Écrase l'avocat avec le jus de citron, le sel et le poivre.
3. Fais cuire les oeufs à la poêle, au goût.
4. Étale l'avocat sur les toasts, ajoute les oeufs et les tomates.

Sécurité : Cuis les oeufs jusqu'à ce que le blanc soit ferme (jaune coulant à éviter pour les personnes à risque).

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 400 | 418.4 | +4.6 % |
| Protéines (g) | 20 | 22.5 | +12.5 % |
| Glucides (g) | 38 | 37.9 | -0.3 % |
| Lipides (g) | 20 | 20.2 | +0.8 % |

Statut : dans la tolérance.

## Salade de thon en 5 minutes

_5-Minute Tuna Salad_  

- Catégorie : Rapide et facile
- Temps : 5 minutes
- Portions : 1
- Allergènes : poisson, oeufs, gluten

Ingrédients (1 portion) :
- Thon pâle en conserve dans l'eau, égoutté, 120 g (1 boîte)
- Mayonnaise, 18 g (environ 1 c. à soupe)
- Craquelins de blé entier, 15 g (environ 4)
- Céleri et oignon hachés, 30 g
- Jus de citron, 5 ml
- Poivre

Étapes :
1. Égoutte bien le thon et mets-le dans un bol.
2. Ajoute la mayonnaise, le céleri, l'oignon, le jus de citron et le poivre.
3. Mélange et sers avec les craquelins.

Sécurité : Aucune cuisson. Sers tout de suite ou garde au froid.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 320 | 332.1 | +3.8 % |
| Protéines (g) | 30 | 32.4 | +8.0 % |
| Glucides (g) | 12 | 12.2 | +1.5 % |
| Lipides (g) | 16 | 16.3 | +1.8 % |

Statut : dans la tolérance.

## Roulés dinde et fromage

_Turkey & Cheese Roll-ups_  

- Catégorie : Rapide et facile
- Temps : 5 minutes
- Portions : 1
- Allergènes : produits laitiers

Ingrédients (1 portion) :
- Dinde tranchée, 120 g (environ 4 tranches)
- Fromage cheddar, 40 g
- Feuilles de laitue, 15 g
- Moutarde, 5 g (1 c. à thé)

Étapes :
1. Dépose une tranche de dinde à plat.
2. Ajoute un bâton de fromage, un peu de laitue et un trait de moutarde.
3. Roule serré et répète avec le reste.

Sécurité : Aucune cuisson. Garde la charcuterie au froid.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 280 | 297.4 | +6.2 % |
| Protéines (g) | 28 | 29.9 | +6.9 % |
| Glucides (g) | 4 | 4.5 | +12.4 % |
| Lipides (g) | 16 | 15.8 | -1.4 % |

Statut : dans la tolérance.

## Oeufs brouillés au micro-ondes en mug

_Microwave Egg Mug Scramble_  

- Catégorie : Rapide et facile
- Temps : 5 minutes
- Portions : 1
- Allergènes : oeufs, produits laitiers

Ingrédients (1 portion) :
- Oeufs, 140 g (3 gros oeufs)
- Lait 2 %, 40 ml
- Fromage cheddar râpé, 15 g
- Poivron en dés, 40 g
- Sel et poivre

Étapes :
1. Casse les oeufs dans un grand mug et bats-les avec le lait.
2. Ajoute le poivron, le sel et le poivre.
3. Cuis au micro-ondes 1 minute, brasse, puis 30 à 60 secondes de plus.
4. Ajoute le fromage et laisse fondre 15 secondes.

Sécurité : Cuis jusqu'à ce que les oeufs soient fermes, sans partie liquide.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 280 | 293 | +4.7 % |
| Protéines (g) | 22 | 22.8 | +3.7 % |
| Glucides (g) | 6 | 5.8 | -3.2 % |
| Lipides (g) | 18 | 19.2 | +6.5 % |

Statut : dans la tolérance.

## Bol énergie thon et riz

_Tuna & Rice Power Bowl_  

- Catégorie : Prise de masse
- Temps : 20 minutes
- Portions : 1
- Allergènes : poisson, soya, gluten

Ingrédients (1 portion) :
- Thon pâle en conserve dans l'eau, égoutté, 150 g
- Riz blanc cuit, 180 g (environ 1 tasse)
- Huile d'olive, 10 ml (environ 2 c. à thé)
- Légumes mélangés, 100 g
- Sauce soya, 10 ml

Étapes :
1. Réchauffe le riz et les légumes.
2. Ajoute le thon égoutté par-dessus.
3. Arrose d'huile d'olive et de sauce soya.
4. Mélange et sers chaud.

Sécurité : La sauce soya ordinaire contient du blé (gluten); choisis du tamari pour une version sans gluten.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 580 | 567.4 | -2.2 % |
| Protéines (g) | 44 | 46.5 | +5.7 % |
| Glucides (g) | 60 | 63.9 | +6.5 % |
| Lipides (g) | 12 | 12.1 | +1.2 % |

Statut : dans la tolérance.

## Avoine prise de masse banane et beurre de cacahuète

_Mass Gainer Oats with Banana & Peanut Butter_  

- Catégorie : Prise de masse
- Temps : 10 minutes
- Portions : 1
- Allergènes : arachides, produits laitiers

Ingrédients (1 portion) :
- Flocons d'avoine secs, 70 g
- Lait écrémé, 200 ml
- Beurre d'arachide, 20 g (environ 1 c. à soupe)
- Banane, 90 g (1 petite banane)
- Poudre de protéine (whey), 12 g (environ 1/2 mesure)

Étapes :
1. Mélange les flocons et le lait dans une casserole.
2. Chauffe à feu moyen 5 minutes en brassant.
3. Retire du feu, laisse tiédir 1 minute, puis incorpore la poudre de protéine.
4. Ajoute le beurre d'arachide et la banane tranchée.

Sécurité : Ajoute la poudre de protéine hors du feu pour une texture lisse.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 600 | 583 | -2.8 % |
| Protéines (g) | 32 | 34 | +6.2 % |
| Glucides (g) | 75 | 82 | +9.3 % |
| Lipides (g) | 18 | 16.2 | -9.9 % |

Statut : dans la tolérance.

## Assiette énergie poulet BBQ et riz

_BBQ Chicken & Rice Power Plate_  

- Catégorie : Prise de masse
- Temps : 30 minutes
- Portions : 1
- Allergènes : aucun allergène prioritaire inhérent

Ingrédients (1 portion) :
- Poitrine de poulet cuite, 150 g (environ 200 g crue)
- Riz blanc cuit, 130 g
- Sauce BBQ, 40 g (environ 2 c. à soupe)
- Légumes mélangés, 120 g
- Huile d'olive, 9 ml

Étapes :
1. Chauffe le four à 200 C. Enrobe le poulet d'un peu d'huile.
2. Cuis le poulet environ 20 minutes, jusqu'à 74 C à coeur.
3. Badigeonne de sauce BBQ et remets 2 minutes au four.
4. Fais sauter les légumes dans le reste de l'huile.
5. Sers le poulet sur le riz avec les légumes.

Sécurité : Cuis la volaille jusqu'à 74 C à coeur (thermomètre). La sauce BBQ peut contenir soya ou gluten selon la marque.

Valeurs nutritives (base vs calculée) :

| Mesure | Base | Calculée | Écart |
| --- | ---: | ---: | ---: |
| Calories (kcal) | 650 | 642.9 | -1.1 % |
| Protéines (g) | 48 | 53.4 | +11.4 % |
| Glucides (g) | 62 | 68.4 | +10.3 % |
| Lipides (g) | 16 | 15.5 | -3.1 % |

Statut : dans la tolérance.

## Schéma et migration proposée (non appliquée)

`public.recipes` a bien `ingredients`, `ingredients_fr`, `steps`, `steps_fr`, `image_url` (vides pour l'instant) et les macros. Il manque deux choses pour ces recettes :

- une colonne **allergènes**, pour afficher l'avertissement du bloc G;
- une colonne **portions**, car les macros sont données par portion.

Migration additive proposée (à relire, NON appliquée) :

```sql
-- 0050_recipes_allergens_servings.sql (additive, non appliquée)
alter table public.recipes
  add column if not exists allergens text[] not null default '{}',
  add column if not exists servings smallint not null default 1;

-- Garde-fou : valeurs d'allergenes limitees aux 9 prioritaires (Sante Canada).
alter table public.recipes
  add constraint recipes_allergens_valid check (
    allergens <@ array['gluten','peanuts','tree_nuts','fish','shellfish',
                       'dairy','eggs','soy','sesame']::text[]
  );
alter table public.recipes
  add constraint recipes_servings_positive check (servings >= 1);
```

Comment l'avertissement allergènes du bloc G utilise ces données :

- Sur la page d'une recette, si `allergens` n'est pas vide, afficher un encadré (même patron que l'avertissement médical) : "Contient : " suivi des allergènes traduits, avec une ligne "Peut contenir des traces selon la marque des ingrédients."
- Les macros affichées sont multipliées par le nombre de portions voulu (`servings` sert de base de référence, 1 ici).
- `allergens text[]` se lit directement côté serveur; aucune jointure. Le `check` empêche une valeur hors liste. Rien n'autorise l'utilisateur à modifier ces colonnes (les privilèges d'écriture de 0040 restent la référence).

