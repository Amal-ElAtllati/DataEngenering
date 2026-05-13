-- Script de vérification de l'intégrité du Data Warehouse Mexora (Livrable L6)

-- 1. Vérification de l'unicité de la table de faits (Doublons)
-- Si le résultat est 0 ligne, le test est validé.
SELECT id_vente, COUNT(*) 
FROM dwh_mexora.fait_ventes
GROUP BY id_vente
HAVING COUNT(*) > 1;

-- 2. Vérification des anomalies métiers : Quantités négatives ou nulles
-- Si le résultat est 0 ligne, le nettoyage (R5) a fonctionné.
SELECT id_vente, quantite_vendue 
FROM dwh_mexora.fait_ventes 
WHERE quantite_vendue <= 0;

-- 3. Validation de l'intégrité référentielle (Clé étrangère produit)
-- Vérifie qu'il n'y a aucune vente rattachée à un produit inexistant.
SELECT f.id_vente, f.id_produit
FROM dwh_mexora.fait_ventes f
LEFT JOIN dwh_mexora.dim_produit p ON f.id_produit = p.id_produit_sk
WHERE p.id_produit_sk IS NULL;

-- 4. Test équivalent pour les clients
SELECT f.id_vente, f.id_client
FROM dwh_mexora.fait_ventes f
LEFT JOIN dwh_mexora.dim_client c ON f.id_client = c.id_client_sk
WHERE c.id_client_sk IS NULL;

-- 5. Comptage général et KPI global (A comparer visuellement avec le Dashboard)
SELECT 
    COUNT(*) as total_lignes_faits,
    ROUND(SUM(montant_ttc), 2) as chiffre_d_affaires_total,
    ROUND(AVG(montant_ttc), 2) as panier_moyen_global
FROM dwh_mexora.fait_ventes;
