# ERP-070/071 — Identité juridique NEXTGEN, création des tiers et documents (28 décembre 2026)

## Statut
- **Code fusionné sur main** : [PR #98](https://github.com/Verwolfy/erp-mortier/pull/98), SHA squash `b9ad64dae3f07a3445c37e91644da46d6b477de2`.
- **Base Supabase principale modifiée et vérifiée** : projet `wenydirqtmkywbxbxfal`, migrations `sql/ERP_070_NEXTGEN_IDENTITE_TIERS_20261228.sql` et `sql/ERP_071_TIERS_OBLIGATOIRES_INSERT_20261228.sql`.
- Tests PR : audit [#52292272921](https://github.com/Verwolfy/erp-mortier/actions/runs/52292272921) + facturation [#52292272935](https://github.com/Verwolfy/erp-mortier/actions/runs/52292272935) : **PASS, 3 640 tests chacun** (28 warnings).
- **Recette réelle Streamlit authentifiée et mise en page papier non encore prouvées**. La réussite CI ne prouve pas le déploiement de Streamlit.

## Identité légale : source contractuelle exacte
- **Raison Sociale** : SARL NEXT GENRATION BUILDING SOLUTIONS
- **Adresse de Facturation** : SIDI KHALED SECT 13GP 124 OUED EL BERDI, BOUIRA
- **RC** : 10/00-0285651 B26
- **AI** : 10050066536
- **NIF** : 002610028565199
- **NIS** : 002610010013277
- **E-mail entreprise** : contact@nextgen-buildingsolutions.com

Orthographe `GENRATION` voulue ; ne pas corriger arbitrairement. Ancienne adresse `ERRICH Bt N°3...` remplacée dans les générateurs identifiés et source unique `modules/documents/legal_identity.py`.

## Changements GitHub
- `modules/documents/legal_identity.py` : sept constantes, validations des six champs des tiers, liste des pièces concernées.
- `modules/documents/branding_images.py` : pied de page PNG corporate avec sept mentions. Réutilisé dans PDF/DOCX et rapports.
- `modules/documents/party_identity.py` : six mentions légales, suppression des libellés `Contact`, `Fonction du contact`, `Téléphone mobile`, `E-mail contact` des documents.
- `modules/documents/erp_print.py` : Code Client dans facture/BL/devis et Code Fournisseur dans BC ; contrôle de complétude avant impression. Conservation de la règle A4 une page.
- `modules/documents/views.py`, `prefill.py`, `layout_nextgen.py`, `draft_io.py` : proforma ajoutée ; Code Client/Fournisseur prérempli et préservé dans JSON ; six mentions obligatoires et sorties PDF/DOCX ; pas de copie des contacts privés.
- `modules/documents/product_sheets.py`, `core/pdf_generator.py`, `core/export_formats.py` : pieds de page légaux PDF/DOCX/Excel.
- `modules/admin/service.py`, `modules/admin/views.py` : exigences pour nouveaux clients/fournisseurs, champ AI, nouvelle adresse fournisseur.
- Tests de non-régression : `tests/test_erp070_nextgen_identity.py` et jeux de tests historiques adaptés sans affaiblir les validations obligatoires.

## Supabase et vérification après application
- Migration ERP-070 : `clients.ai` et `fournisseurs.ai` existent en colonnes texte nullable ; sept paramètres `NEXTGEN_*` dans `public.parametres`.
- Migration ERP-071 : fonction trigger `public.erp_tier_legal_insert_guard` et deux triggers `erp071_clients_legal_insert`, `erp071_fournisseurs_legal_insert` ; création des tiers **incomplète interdite** même via accès SQL direct, mais les fiches anciennes restent modifiables.
- Contrôle `BEGIN/ROLLBACK` **après installation** : client sans adresse rejeté, fournisseur sans AI rejeté, client/fournisseur complets acceptés. Résultat SQL `VALIDATION_TRIGGERS_ERP071 = PASS_ROLLBACK` ; `triggers_active=2`. Aucune fiche de test persistante.
- Avant modification : 14 clients, dont 6 sans adresse, 5 sans RC/NIF/NIS ; 13 fournisseurs, dont 13 sans adresse, 7 sans RC/NIF et 8 sans NIS. **Aucun AI client/fournisseur n'était renseigné**. Ces chiffres doivent être revérifiés à date actuelle.
- Aucun numéro légal manquant n'est deviné. Les documents commerciaux d'un tiers historique incomplet sont **refusés à l'export jusqu'à régularisation de la fiche**. Aucune facture émise n'a été réécrite.
- Aucune migration RLS/GRANT ; aucune politique fiscale/taux de TVA modifié. Projet test Supabase suspendu ; ne pas prétendre l'avoir synchronisé.

## Réserves et prochaine recette
1. Confirmer le SHA réellement exécuté par Streamlit (barre latérale Version ERP) ; comparer au `main` fusionné.
2. Exporter sur l'application authentifiée un **devis, proforma, facture, BC client et fournisseur, BL, FT/FDS, facture fournisseur, rapport Excel et PDF**, avec un tiers légalement complet. Contrôler les 7 mentions du pied, les codes tiers, aucun contact privé, absence de chevauchement, QR et 1 page A4 pour les pièces opérationnelles.
3. Régulariser manuellement la base historique clients/fournisseurs ; établir un plan de collecte AI/adresses/RC/NIF/NIS avant toute émission. Ne pas recopier l'identité NEXTGEN dans les tiers.
4. Vérifier les deux pipelines CI après fusion sur `main` et post-documentation.
5. Surveiller les prochaines créations et mises à jour de tiers, les imports JSON et les synchronisations Sheets sans perdre la nouvelle colonne `AI`.

## Chantiers hors périmètre
- Correctifs fiscaux ERP-068 et Finance fournisseur ERP-061 précédemment préparés **non déployés**.
- Sauvegarde externe Cloudflare R2/B2 **gelée** jusqu'à fin des tests.
- Workflows de relances email **désactivés**, ne pas activer.
- Ne pas utiliser TinyFish.
