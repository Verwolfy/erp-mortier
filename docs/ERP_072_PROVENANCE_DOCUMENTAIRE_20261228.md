# ERP-072 — Recette des copies internes et provenance documentaire (28/12/2026)

## Constat
- Base main avant intervention : fd3d8b140a6245ac59af7f19fa797fd59a3725cd ; même SHA communiqué depuis Streamlit.
- Trois copies internes de FAC-2026-000001 présentent l'ancienne adresse, l'absence de code client et d'AI/NIS NEXTGEN, et des contacts privés. Pagination A4, désignation, totaux et présence QR corrects. QR non décodé.
- Métadonnée du troisième PDF vérifiée par pdfinfo : 28/12/2026 00:00:07 UTC, antérieure au commit documentaire. Cause exacte de cet horodatage et provenance des octets non prouvées ; ne pas considérer le redémarrage comme prouvé.
- main comporte les correctifs ERP-070/071, mais le contrôle de version ne vérifiait que app.py, core/release_provenance.py et modules/ventes/views.py. Les modules documentaires en mémoire n'étaient pas contrôlés.

## Correctif proposé sur branche isolée
- Étendre les sources critiques du diagnostic à la chaîne documentaire.
- Vérifier le code chargé des fonctions principales par comparaison au code compilé des sources locales, identité et contrôle AI par sondes synthétiques ; vider le cache graphique seulement après validation.
- Appliquer cette garde aux copies d'opérations via actions de ligne et centre de documents ; garder les documents internes distincts.
- Marqueur ERP-072 dans métadonnées du PDF et titre de téléchargement unique UTC.
- Ajouter tests ciblés. Pas de migration, pas de changement de permissions, pas d'émission fiscale, aucune donnée réelle incluse dans le dépôt.

## Points d'arrêt
- Ne pas fusionner avant succès réel des suites et revue du diff. La garde contrôle les fonctions sélectionnées, pas l'intégralité du processus Python.
- Recette Streamlit authentifiée à refaire après fusion et confirmation du SHA, avec observation du message ERP-072 et du fichier marqué, ou refus de génération pour dossier incomplet.
- Les 27 tiers historiques sans AI restent à régulariser sans invention. Pas d'édition rétroactive des pièces.
- ERP-061/068, deuxième approbateur, R2/B2 et e-mails : points d'arrêt inchangés. Pas de TinyFish.
