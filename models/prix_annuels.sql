-- La moyenne annuelle de l'indice, avec le nombre de mois connus
SELECT poste,
       year(mois)            AS annee,
       round(avg(indice), 2) AS indice_moyen,
       count(*)              AS nb_mois,
       list_sort(list_distinct(flatten(list(lots)))) AS lots
FROM travail.prix_mensuels
GROUP BY poste, year(mois)