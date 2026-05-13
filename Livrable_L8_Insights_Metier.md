# LIVRABLE L8 : Document d'insights métier (1 page)

Ce rapport expose les principales découvertes et recommandations stratégiques issues conjointement de l'ETL et de l'analyse visuelle du Data Warehouse (Dashboard Power BI) de Mexora.

### 1. Phénomène de saisonnalité : « L'Effet Ramadan »
Conformément à la requête, l'analyse démontre mathématiquement une **surperformance nette des ventes dans la catégorie « Alimentation »** au mois de Ramadan. La bascule de la courbe isolant la période (TRUE) prouve que les tendances de consommation explosent temporairement. 
*Recommandation :* Adapter d'urgence la logistique des stocks entrepôt au moins 30 jours avant le Ramadan pour prévenir les ruptures sur le secteur alimentaire qui porte la croissance durant ce mois.

### 2. Le poids massif des clients "Gold"
L’analyse par segment met en relief une stricte loi de Pareto. Le panier moyen d'un client de rang **Gold** est extraordinairement plus élevé que la norme (frôlant les 12 000 MAD en moyenne par transaction). Ce segment cible achète massivement du matériel High Tech à forte valeur ajoutée.
*Recommandation :* Investir les budgets marketing prioritairement sur le "Nurturing", c'est-à-dire inciter par des offres ciblées les clients "Silver" à franchir le cap pour devenir "Gold", l'acquisition de nouveaux clients "Bronze" étant moins rentable sur le long terme.

### 3. Point d'alerte : Le taux de retour
L'implémentation d'un formatage conditionnel dynamique (seuil d'alerte à 5%) sur notre modèle en barres met en lumière certaines branches de l'activité en difficulté (notamment les catégories Mode et Électronique). Ces retours amputent drastiquement la marge bénéficiaire nette.
*Recommandation :* Mener un audit qualité immédiat : vérifier si les tailles proposées par le site e-commerce correspondent réellement aux standards de la "Mode", et pénaliser les fournisseurs d'Électronique responsables de matériel défaillant (DoA).

### 4. Poids Régional
L'analyse géographique via notre carte choroplèthe rappelle l'hypercentralisation inhérente du marché e-commerce marocain sur Casablanca-Settat et le hub de Tanger-Tétouan, qui éclipsent le reste des régions du Royaume en matière de Chiffre d'Affaires généré.
