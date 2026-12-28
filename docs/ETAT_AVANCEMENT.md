## 28 décembre 2026 — ERP-074 : édition AI clients/fournisseurs (FUSIONNÉ — CI main réussie)

- Capture Streamlit : colonne AI client non modifiable. Cause confirmée : champ absent de EDITABLE_FIELDS Clients, du SCHEMA_CONFIG et des deux listes _HYBRID_UPDATE_FIELDS de core/db_service.py.
- Correctif : champ AI textuel autorisé aux trois niveaux, libellé et aide dans l'éditeur, zéros initiaux préservés. Droits serveur, identifiants protégés et sauvegarde une ligne inchangés.
- Tests ciblés sur les deux types de tiers, autorisations, transmission exacte et synchronisation simulée. Aucune écriture réelle Supabase ni Sheets. En-têtes AI des feuilles historiques à vérifier avant de considérer leur sauvegarde complète ; le service signale déjà un échec de synchronisation sans masquer le succès Supabase.
- ERP-073 fusionné PR #100, SHA 3ecff241093bc6816a6f2e202584f3a6688c8e03, CI PR 3657 tests chacun, CI main deux succès. Recette des messages sur Streamlit encore nécessaire.
- PR #101 fusionnée sur main, SHA `4f9dffb8c74e229d6bfdc75d78f3929529de9c08`. CI PR : 3665 tests réussis par suite ; CI main : [facturation #52361458303](https://github.com/Verwolfy/erp-mortier/actions/runs/52361458303) et [audit #52361458311](https://github.com/Verwolfy/erp-mortier/actions/runs/52361458311), succès. Suite : recette Streamlit avec un AI réel fourni par l'utilisateur. Aucun identifiant fiscal inventé, aucun changement de droits/RLS. Pas de TinyFish. Points d'arrêt précédents inchangés.

- Décision utilisateur du 28/12/2026 : appliquer les prochains correctifs directement sur main lorsque compatibles avec les contrôles et points d’arrêt ; conserver tests, traçabilité, retour arrière et approbations critiques. Ne pas utiliser TinyFish.

---

## 28 décembre 2026 — ERP-073 : messages documentaires explicites (FUSIONNÉ — CI main réussie)

- ERP-072 fusionné par PR #99, SHA `83f604fd903a1f030cd974eb5d637a3de5e7967f`. Capture Streamlit : moteur chargé vérifié et export bloqué ; rendu positif avec tiers complet non homologué.
- ERP-073 : erreur métier structurée pour tiers incomplet, causes et actions correctives contrôlées pour consultation, impression, PDF et centre de documents. Aucun texte SQL brut affiché ; aucune mutation Supabase ni modification des contrôles d'accès.
- Vérification SQL en lecture seule : facture historique testée bloquée par AI client absent. Aucun identifiant légal inventé. Tests de régression ajoutés ; fusion conditionnée aux résultats CI.
- Points d'arrêt précédents inchangés ; pas de TinyFish. Recette Streamlit après fusion nécessaire.

---

## 28 décembre 2026 — ERP-072 : provenance documentaire (FUSIONNÉ — recette négative Streamlit confirmée)

- Trois PDF internes de FAC-2026-000001 non conformes ERP-070/071 malgré SHA Streamlit communiqué identique au main fd3d8b1. Le diagnostic Git ne vérifiait pas les moteurs documentaires en mémoire. Cause exacte de l'ancien rendu non encore prouvée.
- Correctif isolé : garde du moteur chargé, contrôle de l'identité en mémoire, cache graphique vidé après validation, traçabilité ERP-072 et nom de copie unique, tests ciblés. CI et recette Streamlit non attestées.
- Pas de mutation Supabase, pas de changement fiscal ou de permissions, pas de TinyFish ; points d'arrêt précédents maintenus. Voir `docs/ERP_072_PROVENANCE_DOCUMENTAIRE_20261228.md`.
- **Suite :** vérifier CI complète et diff avant fusion, puis recette sur Streamlit. Les informations des 27 tiers incomplets restent à obtenir.

---

## 28 décembre 2026 — ERP-070/071 : identité NEXTGEN harmonisée et règles tiers installées

- **Code fusionné :** [PR #98](https://github.com/Verwolfy/erp-mortier/pull/98), SHA `b9ad64dae3f07a3445c37e91644da46d6b477de2` ; [audits #52292272921](https://github.com/Verwolfy/erp-mortier/actions/runs/52292272921) et [facturation #52292272935](https://github.com/Verwolfy/erp-mortier/actions/runs/52292272935), **PASS 3640 tests chacun**.
- **Société :** SARL NEXT GENRATION BUILDING SOLUTIONS, Adresse de Facturation : SIDI KHALED SECT 13GP 124 OUED EL BERDI, BOUIRA, RC : 10/00-0285651 B26, AI : 10050066536, NIF : 002610028565199, NIS : 002610010013277, e-mail contact@nextgen-buildingsolutions.com. Source de vérité Python et 7 clés `NEXTGEN_*` en BDD, pieds de page PDF/DOCX/Excel harmonisés.
- **Base principale `wenydirqtmkywbxbxfal` :** ERP-070 appliqué (colonnes `clients.ai`, `fournisseurs.ai`, 7 paramètres) ; ERP-071 appliqué (2 triggers `BEFORE INSERT` : les six champs légaux requis sur les nouvelles fiches). Test SQL post-installation `BEGIN/ROLLBACK` : 2 rejets et 2 créations valides, **PASS**, triggers actifs = 2. Aucune donnée de test conservée.
- **Pièces commerciales :** Code Client pour facture/devis/proforma/BL et Code Fournisseur pour BC ; export refusé si identité tiers incomplète. Contacts nom/fonction/mobile/email privés retirés du rendu des documents, non supprimés des référentiels. Historique non réécrit.
- **À régulariser avant export d'anciens dossiers :** 0 valeur `AI` présente initialement sur 14 clients et 13 fournisseurs, plusieurs adresses/identifiants manquants. Ne jamais inventer des numéros.
- **Recette Streamlit nécessaire :** SHA déployé, pieds PDF/DOCX/Excel, marges A4, nouvelle proforma, 7 mentions, codes tiers et QR. Réussite GitHub CI ≠ preuve de rendu sur Streamlit. Vérifier CI sur `main` après documentation.
- **Dossier :** `docs/ERP_070_071_IDENTITE_NEXTGEN_20261228.md` ; sauvegarde externe R2/B2 toujours **EN PAUSE**, automations emails désactivées. TVA/finance P0 précédents indépendants et non installés.

---

## 21 décembre 2026 — ERP-067/069 : garde-fous préparés et audit FIFO fusionnés

- **GitHub main :** [PR #97](https://github.com/Verwolfy/erp-mortier/pull/97) fusionnée (SHA `ed4c8f495b1315ca557b11327c59f8b6b8103d23`). Tests PR : [audit #50772246465](https://github.com/Verwolfy/erp-mortier/actions/runs/50772246465) et [facturation #50772246403](https://github.com/Verwolfy/erp-mortier/actions/runs/50772246403) : **PASS, 3624 tests chacun, 12 warnings**. Suites main à contrôler séparément.
- **Appliqué au code :** validation CRM des probabilités 0–100 même sans UI ; audit en lecture seule des lots ACTIF vs stocks MP/PF, identification des anomalies FIFO, lots orphelins et doublons ; nouveaux tests de régression. Ne corrige jamais le stock automatiquement.
- **SQL uniquement préparé, NON INSTALLÉ :** `sql/ERP_067_CRM_RH_GARDEFOUS_20261216.sql` (CRM probabilité/FK client et dates RH), `sql/ERP_068_PREPARATION_BLOCAGE_TVA_NON_QUALIFIE_20261216.sql` (barrière DRAFT/VALIDATE TVA qualifiée) ; le correctif Finance ERP-061 préexistant est toujours non installé. Ces trois correctifs ont réussi des tests réels sur Supabase principal dans `BEGIN … ROLLBACK`, **aucun changement permanent**.
- **Blocages critiques :** 0 SKU qualifié TVA ; le déploiement ERP-068 arrêterait la facturation non qualifiée et exige une approbation fiscale. Finance fournisseur conserve l'erreur `42703 v_invoice.montant_paye` jusqu'à installation sous revue de permissions/approbation financière.
- **Opérations exclues :** aucune réactivation des workflows d'emails et d'audit (désactivés manuellement depuis octobre), aucune mutation de stocks/lots historiques, sauvegarde R2/B2 **toujours en pause**, aucune facture officielle.
- **Détails et reprise :** `docs/ERP_067_069_CORRECTIFS_E2E_20261221.md`. Prochaine étape : qualification fiscale et validation financière explicites, revue d'impact DDL et tests en environnement isolé, puis recette Streamlit.

---

## 26 novembre 2026 — ERP-066 : débordement texte de désignation PDF corrigé

- **Cause reproduite** : sur `FAC-2026-000001`, « 25kg » s'imprimait en dessous du cadre de la colonne « Désignation » ; le `multi_cell` FPDF ajoutait une troisième ligne non comptée dans la hauteur de cellule car `c_margin` était omis.
- **Correction sur main** : [PR #96](https://github.com/Verwolfy/erp-mortier/pull/96) fusionnée, SHA `4813fb81264a900fe3ff003ced373920b8e0308d`. Découpage tenant compte des marges internes et dessin ligne par ligne à hauteur contrôlée dans les moteurs `erp_print`, `layout_nextgen`, `core/pdf_generator` ; module commun `party_identity`.
- **Tests PR** : [audit #45855656883](https://github.com/Verwolfy/erp-mortier/actions/runs/45855656883) et [facturation #45855656780](https://github.com/Verwolfy/erp-mortier/actions/runs/45855656780) **success, 3 599 tests chacun (12 warnings)**, au SHA PR `447179366417`. Test de positionnement exact de « Sac 25kg » inclus.
- **Prochaine validation** : vérifier le SHA `Version ERP` dans Streamlit, régénérer `FAC-2026-000001`, contrôler **Page 1/1**, `Sac 25kg` dans la bordure, QR et montants non recouverts. La recette Streamlit n'est **pas encore attestée**.
- **Suivi** : `docs/ERP_066_DEBORDEMENT_DESIGNATION_PDF_20261126.md`. **Sauvegarde externe R2 toujours en pause** jusqu'à clôture tests et nouvel accord. Aucune modification de BDD.

---

## 26 novembre 2026 — ERP-065 : DOCUMENTS OPÉRATIONNELS UNE PAGE A4 — FUSIONNÉ

- **Exemple utilisateur** : facture `FAC-2026-000001` (PDF du 26/11, 2 pages) ; QR isolé sur une deuxième page alors que les données étaient toutes sur la première.
- **Correction** : [PR #95](https://github.com/Verwolfy/erp-mortier/pull/95) fusionnée, SHA `d040a3490035d7e04b088925f1c7922375fa91c3`. QR placé à côté des totaux, mentions dupliquées supprimées, champs/QR/signatures compactés sur **une seule page** dans les générateurs opérationnels, brouillons, copies internes et moteur historique. En cas de dépassement réel, l'export est refusé plutôt que tronqué.
- **Tests CI PR** : [audit #45849187480](https://github.com/Verwolfy/erp-mortier/actions/runs/45849187480) et [facturation #45849187493](https://github.com/Verwolfy/erp-mortier/actions/runs/45849187493) **success, 3597 tests chacun (12 avertissements)** au dernier SHA PR. Vérifier séparément les pipelines du `main` documentaire.
- **Prochaine recette obligatoire** : régénérer la facture sur Streamlit après mise à jour, contrôler Page **1/1**, QR réellement scannable, TTC en lettres, absence de débordement, puis étendre aux autres pièces. Les tests GitHub ne démontrent pas à eux seuls la version de l'application déployée.
- **Limites** : rapports volumineux et FT/FDS réglementaires non réduits artificiellement à une page ; sécurité et intégrité préservées.
- **Suivi** : `docs/ERP_065_PDF_UNE_PAGE_20261126.md` ; **sauvegarde externe R2 toujours EN PAUSE**.

---

## 26 novembre 2026 — Anomalie Streamlit : nouveau PDF toujours à l'ancienne maquette

- **STATUT : déploiement effectif NON VÉRIFIÉ, recette PDF non réussie sur l'application hébergée**.
- Facture `FAC-2026-000001` exportée une nouvelle fois le **26/11 à 14h59 UTC**. Le flux graphique et tout le texte de la page sont identiques à l'export précédent de 12h33 UTC : ancienne version du moteur (Émetteur, Nom/raison sociale, non renseigné, ancien libellé TVA, pas de QR ni TTC en lettres).
- **Code GitHub correct sur main** depuis PR #94 : les CI passent. Cette preuve **ne signifie pas que Streamlit utilise main**.
- **Action suivante : consulter `app.py` → barre latérale « Version ERP » (SHA du checkout local), comparer au merge `280f9e7…` et au main actuel, vérifier les coordonnées du déploiement Streamlit (`Verwolfy/erp-mortier / main / app.py`). Si obsolète, reboot contrôlé depuis Streamlit Cloud, puis nouvel export PDF et recette. Ne pas toucher à la BDD.
- **Diagnostic complet** : `docs/DIAGNOSTIC_DEPLOIEMENT_STREAMLIT_PDF_20261126.md`. Le chantier backup externe R2 reste **EN PAUSE**.

---

## 26 novembre 2026 — ERP-064 : harmonisation PDF/DOCX — CODE FUSIONNÉ

- **PR #94 fusionnée sur main** : commit `280f9e7087e16f0e0d8d241f03decc7f6b74fd1a`. Nom légal exact conservé : **SARL NEXT GENRATION BUILDING SOLUTIONS**.
- **Correctifs** : colonnes/références A4 sans débordement, « Raison Sociale », « Adresse de Facturation », « AI », absence de « Non renseigné »/ligne vide, suppression Émetteur/Destinataire, formats DZD, TVA/HT/TTC clarifiés, TTC en lettres sur factures, QR de repérage sans données privées. Copies et brouillons toujours NON ÉMIS.
- **Fiscalité** : taux standard **19 % uniquement en simulation éligible confirmée** ; aucun montant fiscal historique ni schéma Supabase modifié. Devis sans total persistant reste sans faux total.
- **Tests PR** : [réconciliation #45814221665](https://github.com/Verwolfy/erp-mortier/actions/runs/45814221665) et [facturation #45814221790](https://github.com/Verwolfy/erp-mortier/actions/runs/45814221790) **success, 3556 tests chacun**, sur le dernier SHA de PR. Vérifier séparément les CI de merge et de documentation.
- **Restant à homologuer** : relecture visuelle des six PDF produits sur Streamlit authentifié, vérification du déploiement, lecture physique des QR et pagination ; aucun E2E hébergé effectué dans ce lot. Le système QR n'est pas une signature ni une attestation serveur.
- **Suivi** : `docs/ERP_064_HARMONISATION_DOCUMENTS_20261126.md`. **Sauvegarde externe R2 toujours EN PAUSE** jusqu'à la fin de la phase de tests ERP et nouvel accord explicite.

---

## 26 novembre 2026 — décision de gel du chantier de sauvegarde externe

- **STATUT : EN PAUSE jusqu'à la clôture de la phase de tests ERP.** Décision explicite de l'utilisateur concernant uniquement la **nouvelle sauvegarde Supabase vers Cloudflare R2 / Backblaze B2**.
- **Interdit pendant le gel** : activation/billing R2, création de bucket, ajout de secrets, configuration de workflow, sauvegarde/export vers un nouveau service, changement de RLS/GRANT ou relance automatique du chantier.
- **Services inchangés** : Supabase principal, Streamlit, Google Sheets existant et GitHub Actions keepalive restent en service ; ne pas mettre le projet Supabase en pause.
- **Condition de reprise** : fin formellement constatée de la phase de tests ERP, puis décision explicite de réactiver le chantier. Consulter `docs/ETUDE_SAUVEGARDE_SUPABASE_R2_20261126.md` avant toute mise en œuvre.

---

## 26 novembre 2026 — étude de backup PostgreSQL externe (NON ACTIVÉ)

- **Mesure SQL principale en lecture seule** : PostgreSQL 17.6, 17 Mo (`pg_database_size` = 18 205 843 octets), 101 tables publiques, 5 vues, Supabase Storage 0 bucket/0 objet, 0 compte `auth.users` et 1 compte ERP `public.users`.
- **État actuel** : Google Sheets est une réplication partielle ; `scripts/sauvegarder_supabase_pg.ps1` permet des dumps manuels sans Docker mais aucune archive externe n'a été créée ou testée dans cette étude.
- **Recommandation** : sauvegarde quotidienne chiffrée par GitHub Actions / `pg_dump` 17 vers Cloudflare R2 **Standard privé, juridiction UE**, 10 GB-mois mensuels gratuits sous limites ; Backblaze B2 (10 Go) en alternative ; AWS S3 nouveau compte non gratuit à durée indéfinie.
- **Blocage critique** : compte Cloudflare R2 **non activé**, réponse API HTTP 403 code 10042 ; activation/facturation et nouveaux secrets SQL/R2 nécessitent validation avant mise en œuvre. Aucune modification Supabase, RLS, secrets, facture ou stockage.
- **Suivi complet** : `docs/ETUDE_SAUVEGARDE_SUPABASE_R2_20261126.md`. Prochaine étape uniquement après validation : qualifier secrets, implémenter, mesurer et tester une restauration en environnement isolé, puis planifier.

---
## 23 novembre 2026 — ERP-063 : contrôle fournisseur 3 voies et visa BC préparé

- **Ajout actif dans le code Achats → Historique & Suivi** : outils à ouverture explicite, téléchargement direct de la copie PDF de commande fournisseur (NON ÉMISE), rapprochement lecture seule **BC/BR conforme/facture**, contrôle cumulatif de toutes les factures liées, matières/quantités/prix DZD/HT/TVA/TTC et exports Excel/CSV/PDF. **Jamais de validation fiscale, paiement ni sortie stock** par ce rapport.
- **Audit Supabase réel en lecture seule** : `DEMO26_FF1` (1000 commandés, conformes, facturés à 80 DZD, HT 80 000 DZD) reste BROUILLON et TVA/TTC absents ; `SIM26_BILL` (100 × 10 DZD = 1000 DZD) également BROUILLON. Les deux factures sont **non payables**.
- **Visa interne BC, migration préparatoire NON APPLIQUÉE** `sql/ERP_063_PREPARATION_visa_bc_20261123.sql` : dépend d'ERP-062, impose DA approuvée par un tiers, BC EN_ATTENTE sans réception, préparateur DA puis second approbateur ADMIN, empreinte de l'en-tête/lignes stable, journal idempotent et ACL/RLS serveur. Visa ≠ signature ≠ transmission ; réponses `signature_effectuee=false`, `transmission_fournisseur_effectuee=false`, `paiement_autorise=false`.
- **Test SQL principal en BEGIN…ROLLBACK** : DA → approbation temporaire indépendante → BC → dossier de visa → rejeu idempotent ; auto-visa et prix modifié refusés ; visa indépendant accepté, avec 0 utilisateur, table de visa ou BC de test persisté. ERP-062 et ERP-063 ne sont toujours pas installés sur le principal.
- **Tests ajoutés** `tests/test_erp063_three_way.py` et `tests/test_erp063_po_visa.py`, corrections de chargement lazy, suites d'historique ajustées pour détecter le bouton par son nom et non sa position. Voir `docs/ERP_063_CONTROLE_TROIS_VOIES_VISA_BC_20261123.md` et [#86](https://github.com/Verwolfy/erp-mortier/issues/86).
- **Blocages** : Finance #85 non appliquée, second approbateur humain absent, pas de signature/envoi officiel BC, pas de fiscalité validée, déploiement Streamlit #78 non vérifié. Contrôle 3 voies read-only non atomique ; décision d'affectation/paiement exige une nouvelle RPC homologuée.

---

## 23 novembre 2026 — ERP-062 : demandes d'achat et approbation indépendante (NON ACTIVÉ)

- Schéma **préparé**, **non déployé** sur Supabase principal : `sql/ERP_062_PREPARATION_demandes_achats_20261123.sql`, tables DA/ligne/opération/événement et RPC transactionnelle `CREATE/SUBMIT/APPROVE/REJECT/CONVERT` ; RLS, ACL service_role seulement.
- La DA requiert un demandeur actif Achats, motivation et MP actives ; seul un approbateur **différent** peut approuver/refuser ; refus motivé. Conversion de la DA approuvée vers `erp_create_purchase_order` et lien de BC **atomiques**, fournisseurs actifs, lignes et quantités strictement identiques à la DA, clé d'opération idempotente.
- Tests SQL principaux **BEGIN…ROLLBACK** : DA 10 kg → soumission → approbation temporaire indépendante → BC 1 000 DZD → réception 10 kg, tests négatifs auto-approbation, premature, quantité augmentée, MP et fournisseur inactifs, doublon/replay et refus ; commande multi-lignes 1 300 DZD validée. **0 comptes/test, 0 tables DA, 0 BC/BR et 0 stock persistés** après rollback.
- UI : `modules/achats/requisitions.py` + `requisitions_views.py`. Le panneau est **OFF** sauf `ERP_PURCHASE_REQUESTS_ENABLED=1` ; si flag actif, les nouveaux BC directs dans la vue legacy sont bloqués. L'ancienne RPC BC reste toutefois appelable par le serveur : bascule globale à homologuer.
- Un seul ADMIN réellement actif, donc deuxième approbateur humain légitime absent. **Ne pas activer** le flag ni installer le schéma tant que cette séparation n'est pas homologuée ; aucune identité de test persistée. Finance fournisseur #85 reste à homologuer, PDF BC non émis. Suivi [#86](https://github.com/Verwolfy/erp-mortier/issues/86).
- Détails `docs/ERP_062_DEMANDES_ACHAT_APPROBATION_20261123.md`. Vérifier les workflows GitHub sur le dernier SHA du statut.

---

## 23 novembre 2026 — ERP-061 : recette transversale réelle et blocage Finance fournisseur

- **Test SQL sur Supabase principal en ROLLBACK** : commande fournisseur 10 kg × 100 DZD, idempotence BC, réception 4+6 kg, statuts PARTIELLEMENT_RECEPTIONNE puis RECEPTIONNE, deux mouvements MP et liens de lots, PMP recalculé, sur-réception refusée. 0 BC/BR/op test persistés ; stock initial restauré.
- **Document** : test de génération réelle d'un PDF de **commande fournisseur** via `render_operation_pdf` depuis un snapshot contrôlé. Document de CONSULTATION NON ÉMIS ; le parcours de bon signé/transmis au fournisseur reste à créer.
- **Finance** : RPC `ALLOCATE FactureFournisseur` plante sur `record v_invoice has no field montant_paye` (champ client) ; les factures BROUILLON passaient le filtre logique ; et 3 comptes existants ACTIF (au lieu de OUI), sans compte tiers fournisseur actif. Correctif et migration ciblée préparés sur GitHub **NON APPLIQUÉS en production**. Simulation `BEGIN...ROLLBACK` de la migration : rejet du brouillon, paiement/lettrage NON_PAYEE 1000 DZD + 2 écritures équilibrées PASS, 0 facture/règlement/compte de test persisté. Approbation financière indispensable avant migration SQL et changement de configuration réelle. [#85](https://github.com/Verwolfy/erp-mortier/issues/85).
- **Production** : OF créé, démarré, CQ clôture refus/rejet en ROLLBACK ; pas de production conforme homologuée (SKU DEMO sans emballage qualifié, emballages PROOF sans stock).
- **Ventes** : commande client créée et rejouée idempotemment ; livraison bloquée sans lot PF FIFO ACTIF ; 0 BL/op de test.
- **Autres modules** : lecture SQL CRM (5 opportunités, 4 interactions), RH (14 employés, 5 congés), Administration (5 audits), autres registres ; 6 contrôles relationnels à 0 anomalie, 5 RPC critiques non exécutables par anon/authenticated. Suite complète de tests GitHub : 3405 tests réussis sur le commit de code `e846f5fc6192`, audit réussi. Vérifier la CI sur le dernier commit documentaire.
- **Processus complet absent** : demande d'achat et approbation avant BC, émission/signature/transmission du PDF, saisie + validation facture fournisseur, rapprochement BC/BR/FF et pilotage du paiement. [#86](https://github.com/Verwolfy/erp-mortier/issues/86).
- **Limite navigateur** : aucun E2E authentifié Streamlit effectué, pas de TinyFish ; version hébergée non garantie (issue #78). Rapport `docs/ERP_061_RECETTE_TRANSVERSALE_20261123.md`.

---

## 20 novembre 2026 — ERP-059 : correctif BL, reprise sûre et disponibilité FIFO

- **Incident BL utilisateur** `DEMO26_CV1` : le BL historique `DEMO26_BL1` est déjà `LIVRE` pour **10/10 unités**, mais l'écran et la RPC ne comptaient que `EXPEDIE`. Le stock PF affichait 180 alors que le seul lot `DEMO26_LOT2` est `DISPONIBLE`, non éligible à la FIFO qui exige `ACTIF`. L'opération `SALE-UI-7b11a0b925a74262b72ddf3616083d5e` **n'est pas enregistrée** en base. Reproduction transactionnelle `ROLLBACK` : erreur `23514 Incohérence globale / somme des lots`.
- **Correctif appliqué sur Supabase principal** : la RPC `erp_sale_transaction(SHIP)` cumule `EXPEDIE/LIVRE/LIVREE/TERMINE`, bloque les BL d'état inconnu et refuse la surlivraison avant toute sortie FIFO ; migration `sql/ERP_059_bons_livraison_statuts_historiques_20261120.sql`, sans toucher ni TVA, ni timbre, ni SCF. ACL confirmé : anon/authenticated sans EXECUTE, service_role autorisé. Test SQL en `ROLLBACK` : **0 nouveau BL, 0 nouveau mouvement, stock/lot inchangés**.
- **Écran Ventes** : reste à livrer corrigé, stock réellement éligible FIFO ACTIF affiché et contrôlé, plus de nouvelle livraison si la commande est couverte par les BL historiques. Nouvelle **vérification en lecture seule du dossier `SALE-UI` incertain** avant retry/clôture ; charge et ID inchangés, confirmation SQL/BL recoupée.
- **Suivi anomalies historiques** : le BL `DEMO26_BL1` ne possède pas de sortie PF équivalente dans le journal ; aucune mutation rétroactive, aucun lot fictif ou activation arbitraire de `DISPONIBLE`. [Issue #84](https://github.com/Verwolfy/erp-mortier/issues/84). Le déploiement Streamlit doit être vérifié (issue #78), repère `SOF-ERP-20261120-BL-RECONCILIATION-01`.
- **Tests** : regressions historiques BL/FIFO et sécurisation de la reprise dans `tests/test_ventes_views_security.py`, callbacks adaptés ; vérifier la CI du dernier commit avant homologation.
- Rapport : `docs/ERP_059_DIAGNOSTIC_BL_FIABILISATION_20261120.md`.

---

## 20 novembre 2026 — ERP-057 : inventaire par lots, import Excel et écarts documentés

- **Supabase principal** : quatre migrations additives ERP-057a/b/c/d appliquées : snapshot lot atomique par campagne, saisie des quantités réelles par lot, import Excel idempotent dans une RPC (max 500 lignes), validation du rapprochement lot/article, qualification documentaire des écarts et justification exigée aussi en RPC unitaire.
- **UI Stocks** : modèle .xlsx lié à la campagne, prévisualisation stricte sans formule, import tout-ou-rien et clé de reprise après timeout ; comptages et état des lots, anomalies de traçabilité, exports Excel/CSV/PDF ; qualification `PERTE`/`CASSE`/`PERIME`/`RETOUR_CLIENT`/`ERREUR_COMPTAGE`/`AUTRE`, avec contrôles de signe et justification. **Projets de régularisation seulement NON EXÉCUTABLES**, aucune modification physique/SCF.
- **Tests SQL annulés** : campagne PF de 146 articles et 3 lots, import et rejeu idempotents, rejet de doublon, blocage de validation lorsque lots non réconciliés ; qualification MP et remise à `NON_QUALIFIE` après recomptage, refus des écarts sans motif. **0 campagne / 0 import restés en base**.
- **Anomalies conservées** : `DEMO26_MP2` = 220 unités sans lot ; `DEMO26_SKU2` = 60 unités sans lot. Aucun lot fictif. Aucun référentiel de dépôt, donc pas d'affectation géographique supposée.
- **Sécurité** : RLS sur les nouvelles tables, anon/authenticated sans SELECT ni EXECUTE sur les RPC ; service_role serveur et contrôle de l'acteur/droits Stocks en base. Aucune facture, aucun stock, lot actif ou écriture SCF modifiés. Un seul ADMIN actif ; double approbation réelle non encore praticable.
- **Suite bloquée** : mise en production E2E non confirmée (issue #78), création légitime d'un second valideur, dépôts et RPC de régularisation atomique à homologuer avant activation ([issue #83](https://github.com/Verwolfy/erp-mortier/issues/83)).
- **Documents** : `docs/ERP_057_INVENTAIRE_LOTS_IMPORT_20261120.md`, tests `tests/test_erp057_inventory_lots_import.py`. Vérifier CI et audit sur dernier SHA après publication de ce statut.

---

## 20 novembre 2026 — ERP-056 : module Inventaire physique MP/PF

- **Supabase principal migré** : tables `erp_inventaires`, `erp_inventaire_lignes`, RLS activée, aucun SELECT direct pour anon/authenticated, RPC de création, comptage, soumission et approbation réservées au `service_role` serveur + contrôle frais de l'acteur et des droits Stocks en base. Migration complémentaire pour refuser de valider des références apparues après le snapshot.
- **Nouvel écran Stocks → Inventaire & Régularisation** : photographie des quantités/PMP théoriques, saisie de quantité physique par article (zéro autorisé), écart et valorisation conditionnelle, justification, soumission complète, approbation indépendante et export PDF/CSV/Excel. Une campagne approbée avec écarts reste `ECARTS_A_QUALIFIER` et **ne modifie jamais le stock ni le SCF**.
- **Test SQL réel en transaction ROLLBACK** : 115 lignes MP comptées, création idempotente, soumission, campagne figée et auto-approbation refusée. Après rollback : **0 campagne** conservée. Aucun mouvement / ajustement / comptabilité / fiscalité.
- **Séparation des tâches bloquante en réel** : **un seul compte ERP ADMIN actif** constaté ; deuxième approbateur humain habilité nécessaire. Aucun faux utilisateur créé.
- **Tests Python** : `tests/test_erp056_inventory.py`, contrôle des 5 panneaux Stocks et de la session. La suite complète code sur commit `2906bda9` a réussi ; vérifier la CI du dernier commit de documentation.
- **Phase suivante** : comptage par dépôt/lot, upload Excel contrôlé, classification perte/retour client et RPC d'ajustement atomique fondée sur prix/lots/qualité justifiés ; aucune régularisation directe aujourd'hui.
- Documentation : `docs/ERP_056_INVENTAIRE_PHYSIQUE_MP_PF_20261120.md` ; issue [#80](https://github.com/Verwolfy/erp-mortier/issues/80).

---

## 20 novembre 2026 — ERP-055 : exports NEXTGEN Excel, CSV et PDF

- **Inventaire** de tous les téléchargements préexistants (Stocks CSV, documents PDF/DOCX/JSON, registres TVA Markdown/CSV, coûts analytiques JSON, SCF CSV) et des principaux tableaux sans exports.
- **Centre d'exports dans la navigation authentifiée**, `app.py → Centre d'exports` : **42 registres métier** à colonnes explicitement limitées, familles Référentiels/Achats/Stocks/Production/Ventes/Finance/CRM/RH ; filtre de dates inclusives et formats XLSX/CSV/PDF. Autorisation de lecture revalidée sur chaque table avec `fetch_data_strict`, sans contourner les droits ni exporter les tables de sécurité, paie ou fiscalité SCF non qualifiée.
- **Charte NEXTGEN** : PDF A4 corporate (images d'en-tête/pied), Excel bleu marine/vert avec titre, filtres et paramètres d'impression, CSV UTF-8 BOM / délimiteur point-virgule. Protections contre l'injection de formules ; refus d'export tronqué ou trop volumineux (10 000 lignes XLSX/CSV, 250 PDF).
- **Exports spécialisés** : copies d'OF/BL/BR/commandes/factures PDF+XLSX+CSV, 20 modèles brouillons et FT/FDS ajoutant Excel/CSV, état stock périodique XLSX/CSV/PDF, revues TVA SKU à vérifier, instantané de coûts analytiques VALIDE XLSX/CSV/PDF. Fonction SCF multiformat réutilisant obligatoirement les vérifications VALIDEE/équilibre/non-fictif/droit d'export ; aucun bouton d'émission officielle SCF.
- **Invariants** : Supabase principal non modifié, Supabase TEST inactif, aucune TVA SKU validée, facture légale émise ou écriture SCF créée. Les documents restent des **copies de consultation ou brouillons non signés/non émis**.
- **Tests** : `tests/test_erp055_exports.py` + adaptations navigation/Ventes. [CI code #44764381109](https://github.com/Verwolfy/erp-mortier/actions/runs/44764381109) et [audit code #44764380871](https://github.com/Verwolfy/erp-mortier/actions/runs/44764380871) **success** sur `db01bf256b1a`. Vérifier séparément la CI sur les commits de documentation.
- **Hébergement** : écran Streamlit authentifié non vérifié ; ne pas affirmer le déploiement (issue #78). Rapport `docs/ERP_055_AUDIT_EXPORTS_NEXTGEN_20261120.md`.

---

## 18 novembre 2026 — ERP-054 : remarques testeur, PMP, états stock et impressions internes

- **PMP MP/PF** : calcul moyen pondéré déjà en place dans la RPC de stock ; nouvel affichage explicite PMP DZD/unité et valeur du stock courant `quantité × PMP`, sans supposer un prix pour les stocks non valorisés. FIFO concerne le prélèvement physique des lots, pas la valeur des sorties.
- **État périodique** : quatrième vue Stocks, quantités et valorisation historique aux prix enregistrés, dates inclusives, CSV. Lecture stricte de l'intégralité des journaux (borne 10 000) et refus des données incomplètes ; stock initial reconstitué, non certifié comme inventaire. Retours clients et pertes restent non renseignés, faute de type d'opération distinct. [Issue #80](https://github.com/Verwolfy/erp-mortier/issues/80).
- **Documents** : depuis Documents administratifs, génération en lecture seule de copies PDF par référence exacte pour OF, BL, BR, commandes client/fournisseur et aperçu de facture. Documents non signés/non émis ; **facture NON VALABLE fiscalement** tant que TVA SKU et registre d'émission ne sont pas homologués. [Issue #81](https://github.com/Verwolfy/erp-mortier/issues/81), fiscal #76.
- **OF du testeur** : erreur unité BOND déjà corrigée en ERP-053 (16 produits KG, 48 SKU conformes) ; recettes BOND toujours non validées, donc pas d'OF réel. [Issue #79](https://github.com/Verwolfy/erp-mortier/issues/79).
- **Production Supabase** : audit en lecture seule uniquement ; aucune écriture SQL ERP-054. Projet TEST inactif. Tests ajoutés pour état stock et PDF, tests UI navigation adaptés. CI du dernier commit à confirmer, test navigateur hébergé non effectué.
- Rapport complet : `docs/ERP_054_RETOUR_TESTEUR_STOCKS_DOCUMENTS_20261118.md`.

---

## 18 novembre 2026 — ERP-053 : erreur OF BOND-C1T 5 kg diagnostiquée et unité KG rétablie

- **Cause confirmée sur Supabase principal** : `BOND-C1T` avait `unite_production=NULL`, malgré SKU `NG-SKU-BOND-C1T-SAC-5KG` cohérent (`SAC`, poids/facteur 5, emballage actif en U). Même défaut pour **16 produits FENEK-BOND** ; aucun n'avait de recette active.
- **Correction atomique exécutée** : `unite_production='KG'` sur les 16 produits BOND uniquement, après contrôle strict des SKU et de l'absence de recettes actives. Post-contrôle : **16 BOND KG, 0 NULL, 0 recette active, 0 OF BOND**. Les autres familles (notamment FLOW) restent non qualifiées.
- **Code `main`** : message spécifique quand l'unité de production manque ; aucune conversion KG/L implicite. Deux tests de non-régression (refus NULL et conversion BOND 5 kg sans recette fictive).
- **Suite métier non résolue** : l'écran doit ensuite afficher `Aucune recette active pour ce produit.` ; aucune formulation technique commerciale ne sera inventée. Qualification laboratoire requise avant création d'une recette et d'un OF. [Issue #79](https://github.com/Verwolfy/erp-mortier/issues/79).
- **Vérification hébergée non effectuée** : TinyFish n'a pas démarré le navigateur faute de solde ; l'écart de version Streamlit [#78](https://github.com/Verwolfy/erp-mortier/issues/78) subsiste. Ne pas confondre correction DB confirmée et validation E2E non réalisée.
- **Invariants** : 0 fiscalité SKU VALIDEE, 0 écriture comptable, aucune création OF/recette/stock ni modification TVA/SCF.
- Rapport : `docs/ERP_053_BOND_UNITES_ET_OF_20261118.md`. Vérifier le résultat de la CI lancée sur `30761a06c736695fe61441854995f712e10df6fc`.

---

## 9 novembre 2026 — ERP-052 : correctif de provenance Git, déploiement Streamlit encore non confirmé

- **Code `main` corrigé** : `core/release_provenance.py` ne mémorise plus le SHA de `git HEAD` pendant toute la durée de vie de Streamlit ; un contrôle compare désormais les trois fichiers critiques (entrée ERP, provenance, Ventes) aux blobs réels de `HEAD` sans lire de secrets.
- **Tests `main`** : 7 scénarios ajoutés dans `tests/test_release_provenance.py`. [GitHub Actions #42665420781](https://github.com/Verwolfy/erp-mortier/actions/runs/42665420781) **3295 tests réussis / zéro échec / un avertissement** et [audit #42665420769](https://github.com/Verwolfy/erp-mortier/actions/runs/42665420769) **success** sur commit `d6229abe9fb285a62c0b9d8c18e6ce6fb1c00fea`. Suivre séparément la CI des commits de documentation ultérieurs.
- **Retest navigateur réel** [TinyFish ERP-052](https://agent.tinyfish.ai/runs/ecc1ed77-503e-41d6-a737-7effbab6e0ff) : compte ERP ADMIN authentifié, SHA hébergé toujours `15a63bf9`, écran Ventes affiche `SOF-ERP-20261109-TAX-READINESS-01` et nouveau diagnostic `sources critiques` **absent**. Ne pas prétendre que le correctif est déployé.
- **Administration Streamlit Cloud inaccessible** [contrôle TinyFish](https://agent.tinyfish.ai/runs/1b5e4faf-e8c6-4380-9a64-5f02e8a07c78) : `Manage app` non visible avec le compte ERP. Le propriétaire doit examiner dépôt/branche/entrypoint dans Community Cloud puis effectuer un `Reboot` contrôlé si nécessaire ; cela interrompt l'accès, donc aucune action forcée. **Issue [#78](https://github.com/Verwolfy/erp-mortier/issues/78) encore ouverte**.
- Aucun changement de base Supabase, de règles TVA, de comptabilité SCF, de rôles ni de secret ; les tickets #76 (facturation sans qualification fiscale) et #77 (achats inactifs) demeurent ouverts.
- Rapport : `docs/ERP_052_PROVENANCE_STREAMLIT_DIAGNOSTIC_20261109.md`.

---

## 9 novembre 2026 — ERP-051 : première recette navigateur Streamlit réellement authentifiée

- **TinyFish + coffre Bitwarden connecté** : connexion réussie avec un compte ERP de test habilité `ADMIN` sur `https://nextgent-erp.streamlit.app/`; aucun secret copié dans GitHub ni les rapports.
- **9/9 modules accessibles en lecture seule**, sans erreur visuelle bloquante : Administration, Achats, Stocks, Production, Ventes, CRM, Finance, RH, Dashboards. Run [E2E](https://agent.tinyfish.ai/runs/cb122cc1-beda-404b-8f4c-86c283f28a89) et [contre-vérification](https://agent.tinyfish.ai/runs/2951214e-2ee0-4f00-81da-eb267860224c). Aucune écriture, validation fiscale, règlement, fabrication ni changement de données.
- **Incohérence confirmée des versions** : barre latérale indique checkout `15a63bf9d77968b4c4d0b9b6ad74b614f68c3984` mais Ventes indique `SOF-ERP-20261109-TAX-READINESS-01` (absent de ce commit GitHub). `main` avait déjà 195 commits de plus. Impossible de certifier le SHA réellement exécuté en l'état. Ticket [#78](https://github.com/Verwolfy/erp-mortier/issues/78).
- **Données DEMO** : vue Direction signale 33 références `DEMO/SIM` incluses dans les KPI ; les indicateurs ne sont pas homologués à des fins d'exploitation réelle.
- **Limite de couverture** : seul le profil ADMIN et la navigation en lecture ont été testés. Les sous-vues, refus des autres rôles et actions transactionnelles par le navigateur ne sont pas tous certifiés. Les protections fiscales et comptables restent inchangées. Tickets #76/#77 toujours ouverts.
- **Rapport détaillé** : `docs/ERP_051_RECETTE_E2E_STREAMLIT_AUTHENTIFIEE_20261109.md`.

---

## 9 novembre 2026 — ERP-050 : tests parcours métier/UI simulée et RPC SQL sur principale

- **CI UI / suite ERP** : ajout de 5 tests dans `tests/test_erp050_ui_demo_reference_gates.py` ; GitHub Actions [#42649338058](https://github.com/Verwolfy/erp-mortier/actions/runs/42649338058) **3 287 passés, zéro échec, 1 avertissement** et audit [#42649338137](https://github.com/Verwolfy/erp-mortier/actions/runs/42649338137) **success** sur SHA `02d7203116b8e3254a9ff9db2eac76a2c001ed31`. Suite postérieure à recontrôler après derniers commits documentation.
- **Supabase principale** : tests en `BEGIN ... ROLLBACK`, sans GRANT/RLS ni nouvelle donnée persistante. 4 parcours RPC positifs et idempotents : commandes/réceptions/stock MP ; fabrication/qualité/stock PF ; commande client/livraison ; finance/virement. 8 refus SQL confirmés + 16 RPC service_role réservées. `tests/sql/erp_050_principale_rpc_rejets_rollback.sql` exécuté : 9/9 lignes correctes, dont garde ACL 16/16. `tests/sql/erp_050_principale_parcours_lecture.sql` : 10/10 domaines validés.
- **Défauts mis en évidence** : la RPC historique `erp_sale_transaction('DRAFT')` accepte encore un SKU actif sans qualification TVA ; essai fictif annulé par ROLLBACK. **Issue #76**, bloquante avant homologation fiscale. En Achats, RPC privilégiées acceptent des références inactives, même si vue filtre déjà ; **issue #77**. Ne pas modifier des règles fiscales ni remplacer RPC sans compatibilité et preuve.
- **Intégrité après tests** : 4 factures, 4 lignes, 3 règlements, zéro écriture comptable héritée, 145 SKU actifs, 0 qualification TVA VALIDEE, 0 donnée temporaire `SIM-ERP50-` conservée. Projet TEST `ffuhbmcfyexsbjwhryvj` maintenu INACTIVE.
- **Documentation détaillée** : `docs/ERP_050_RECETTES_RPC_UI_PRINCIPALE_20261109.md`. L'interface Streamlit **réellement authentifiée** et le SHA externe déployé ne sont pas vérifiables depuis ce canal ; ne pas confondre tests Streamlit simulés et E2E navigateur.
- **Prochaine phase** : fiabiliser l'invariant achats de façon compatible, construire le moteur fiscal ERP-048 complet avec source datée et validations juridiques, puis recette sur véritable session Streamlit. Expertise comptable algérienne nécessaire avant production réglementaire.

---

## 9 novembre 2026 — ERP-049 : 42 données SIM ajoutées sur Supabase PRINCIPAL

- **Exécuté sur `erp-mortier`** (`wenydirqtmkywbxbxfal`) : script additif idempotent `seeds/ERP_049_demo_metiers_additif_20261109.sql`. Pré-test `BEGIN ... ROLLBACK` réussi, puis insertion transactionnelle réelle `COMMIT` ; 42 lignes portant l'identifiant `SIM-ERP49-` dans 29 tables liées.
- **Inventaire des 97 tables** : 78 → **81 tables remplies**, 19 → **16 volontairement vides**. Exclusions documentées pour journaux techniques, sécurité, fiscalité, SCF/paie, consentements clients web, documents comptables et mouvements physiques.
- **Contrôle SQL** `tests/sql/erp_049_demo_verification.sql` : **15/15 indicateurs vrais**, test d'idempotence sous ROLLBACK passé. Un contrôle a été adapté au type UUID de `scf_pieces.piece_id`.
- **Invariants** : 4 factures, 4 lignes historiques, 3 règlements, aucune nouvelle écriture comptable, 145 SKU actifs, **0 SKU TVA `VALIDEE`**. Les 2 nouveaux SKU et les 2 recettes sont **INACTIFS**, coûts en `SIMULATION` sans preuve SCF fictive.
- **Documentation exhaustive :** `docs/ERP_049_INVENTAIRE_PEUPlEMENT_PRINCIPALE_20261109.md`.
- **Pas de migration**, pas de changement de RLS/GRANT, Supabase TEST maintenu INACTIVE. **CI complète et déploiement Streamlit pas encore revérifiés sur ce dernier SHA.**
- **Suite prioritaire :** recettes UI authentifiées et transactions par RPC uniquement ; ne pas injecter des données synthétiques dans les pièces légales, flux physiques, journaux d'événements ou la fiscalité. ERP-048 moteur TVA encore non activé. Expertise comptable algérienne requise avant production réglementaire réelle.

---

## 9 novembre 2026 — ERP-046/047 exécutées sur PRINCIPALE, diagnostic fiscal visible dans Ventes

- **ERP-046 réellement appliquée** : migration native `20261109144637`, SQL `sql/046_lignes_facture_preuve_tva_additive.sql`. 12 champs de preuve TVA par ligne, contrainte complète et validée, **4 lignes de facture historiques sans snapshot**. Preuve de rejet d'une TVA falsifiée sur base principale au sein d'un `BEGIN ... ROLLBACK` ; aucun test persistant.
- **ERP-047 réellement appliquée** : migration native `20261109145442`, SQL `sql/047_audit_preparation_tva_sku_lecture_seule.sql`. RPC `erp_tva_sku_readiness(date)` pour `service_role` seulement, diagnostic daté et sans écriture. Base Supabase principale `erp-mortier` : **37 migrations**. **TEST reste INACTIVE**.
- **Couverture mesurée sur principale au 09/11/2026** : **145 SKU actifs ; 143 sans fiche, 2 `A_VALIDER`, 0 prêt techniquement**. Aucune validation fiscale automatique, aucune modification des taux existants.
- **Code `main`** : `modules/ventes/fiscal_repartition.py` ventile la remise globale au centime et prépare le panier pour la simulation SQL ; `modules/ventes/service.py` charge le diagnostic TVA SQL et `modules/ventes/views.py` affiche après autorisation le nombre de SKU prêts dans le panneau « TVA par SKU (contrôle) ». Marqueur de code UI `SOF-ERP-20261109-TAX-READINESS-01`. **Aucune RPC directe dans la vue** ; la CI a identifié puis permis de corriger ce garde-fou.
- **Preuves CI** : SQL ERP-046 [#42637638708](https://github.com/Verwolfy/erp-mortier/actions/runs/42637638708) et SQL ERP-047 [#42638980492](https://github.com/Verwolfy/erp-mortier/actions/runs/42638980492) réussis ; après correction UI [tests ERP #42640443996](https://github.com/Verwolfy/erp-mortier/actions/runs/42640443996) **3 282 passés**, 0 échec, 1 avertissement et [audit #42640443872](https://github.com/Verwolfy/erp-mortier/actions/runs/42640443872) réussi sur SHA `0dbc96fe`. Documentation ajoutée ensuite : vérifier sa CI au dernier commit `main`.
- **Détails :** `docs/ERP_046_047_PRINCIPALE_20261109.md`. **Facturation active non modernisée** : `erp_sale_transaction` et Python utilisent encore des constantes TVA/timbre historiques. Pas d'homologation légale ; requalification SKU, réécriture transactionnelle et preuve déploiement Streamlit restent nécessaires.

---

## 9 novembre 2026 — ERP-045 appliquée sur Supabase PRINCIPAL : TVA SKU unifiée

- **Migration exécutée** : `erp_045_tva_preview_reconciliation_registre_sku`, version native `20261109142511`, source `sql/045_tva_preview_reconciliation_registre_sku.sql`. Supabase `erp-mortier` `wenydirqtmkywbxbxfal` compte **35 migrations** ; GitHub reste à **une branche `main`**. **Supabase TEST `ffuhbmcfyexsbjwhryvj` demeure INACTIVE** conformément à la nouvelle instruction utilisateur.
- **Réconciliation des référentiels** : la RPC de simulation `erp_tax_preview_classified(jsonb,date,boolean)` consulte maintenant exclusivement la table existante `public.erp_sku_fiscalite` ; elle exige `VALIDEE`, la paire catégorie/code NORMAL ou REDUIT, les justificatifs, le validateur, les dates applicables et un taux réglementaire unique confirmé. Les `2` entrées existantes `A_VALIDER` ne sont **pas activées**. La table pilote créée par ERP-044 reste vide, est commentée comme obsolète et n'est plus accessible en écriture ni en lecture à `service_role`.
- **Preuves avant application** : [PostgreSQL 17 jetable ERP-044/045 #42633745922](https://github.com/Verwolfy/erp-mortier/actions/runs/42633745922) `success` ; [tests ERP #42633801815](https://github.com/Verwolfy/erp-mortier/actions/runs/42633801815) `success`, **3 236 passed** et 1 avertissement ; [audit #42633801706](https://github.com/Verwolfy/erp-mortier/actions/runs/42633801706) `success` en tentative 2 après un échec intermittent sur le test PDF NextGen sans rapport avec TAX-V2.
- **Preuve après application sur PRINCIPALE** : `apply_migration` retourne `success:true`. Lecture SQL confirme 35 migrations, RPC lisant exclusivement `erp_sku_fiscalite`, droits refusés à `anon`/`authenticated` et maintenus pour la RPC sous `service_role`, table pilote à 0 ligne. Un test transactionnel avec classification fictive a réussi sous `service_role`, suivi d'un `ROLLBACK`. Relecture : **2 qualifications à valider, 0 validée, 0 trace de test conservée**.
- **Limite** : `erp_sale_transaction` et `modules/ventes/service.py` utilisent toujours les constantes TVA/timbre héritées. Les factures mixtes, avoirs, remises globales et exonérations nécessitent une nouvelle transaction atomique et qualification métier ; ne pas déclarer l'ERP juridiquement homologué. Données de simulation autorisées mais validation juridique non inventée.
- **Dossier complet** : `docs/ERP_045_RECONCILIATION_TVA_PRINCIPALE_20261109.md`.

---

## 9 novembre 2026 — décision utilisateur : Supabase TEST INACTIVE, mutations sur PRINCIPALE et GitHub main

- **Exécution réelle sur production en phase essais** : SQL `sql/044_tva_sku_qualification_preview_pilote.sql` appliqué à Supabase principal `wenydirqtmkywbxbxfal` via migration native **`20261109141222` / `erp_044_tva_sku_qualification_preview_pilote`** (`success:true`). Historique passé de 33 à 34 migrations. **Projet TEST `ffuhbmcfyexsbjwhryvj` conservé INACTIVE**, sans restauration.
- **Objets présents** : `public.erp_sku_tva_qualifications` (table actuellement vide, RLS actif, `anon`/`authenticated` refusés), `public.erp_tax_preview_classified(jsonb,date,boolean)` (`service_role` autorisé, clients refusés), garde d'historique et déclencheur. Aucune altération de `erp_sale_transaction` ni de ses constantes de TVA/timbre.
- **Preuve avant livraison** : GitHub `main` SHA `3134b0e2fd0bafd030bce097901bf73a8c83f8a7`, workflows [PostgreSQL 17 éphémère #42632053570](https://github.com/Verwolfy/erp-mortier/actions/runs/42632053570), [tests #42632053592](https://github.com/Verwolfy/erp-mortier/actions/runs/42632053592) et [audit #42632053565](https://github.com/Verwolfy/erp-mortier/actions/runs/42632053565) : **tous success**. Une branche distante `main` seulement.
- **Essai sur la base principale sous `service_role`** : calcul TVA sur SKU DEMO en transaction `BEGIN ... ROLLBACK`, taux lu dans le registre réel ; aucun enregistrement de qualification test conservé (`0` ligne après rollback). Pas de facture, pas d'écriture comptable, pas de données juridiques inventées.
- **Nouvelle divergence importante identifiée** : `public.erp_sku_fiscalite` existait déjà avec 2 `A_VALIDER`, aucune `VALIDEE`. ERP-044 ajoute un **deuxième** registre fiscal (encore vide) pour l'aperçu. **À réconcilier avant usage fonctionnel**, de préférence en conservant le référentiel déjà présent et ses justificatifs, sans transformer un dossier à valider en homologation.
- **Documentation de preuve** : `docs/ERP_044_DEPLOIEMENT_PRINCIPAL_20261109.md` et `docs/FISCAL_TAX_V2_ETAPES_TEST_20261109.md`.
- **Suite** : unifier le référentiel TVA par SKU, vérifier la classification/les exemptions/les remises et adapter la facturation atomique Python/SQL avant retrait des constantes historiques. Statut global **NON TERMINÉ** ; la migration pilote, elle, est bien en base principale.

---

## 9 novembre 2026 — TAX-V2 : qualification TVA par SKU, SQL PostgreSQL isolé, adaptateur Python lecture seule

- **Dépôt** : `Verwolfy/erp-mortier`, unique branche `main`. **Production Supabase inchangée** ; projet TEST `ffuhbmcfyexsbjwhryvj` toujours inactif.
- **Candidat de migration NON EXÉCUTÉ** : `sql/supabase_pending/erp_tax_classification_preview_CANDIDAT_NON_EXECUTE.sql` définit des qualifications TVA datées par SKU, statut/source/validation, conservation immuable des versions statuées, RLS et GRANT limités à `service_role`, et la fonction SQL `erp_tax_preview_classified` (calcul sans écriture). Codes `TVA_TAUX_NORMAL/REDUIT` uniquement ; aucun taux légal saisi dans le code, aucune classification générée.
- **Exécution PostgreSQL 17 isolé (réelle)** : workflow [#42623241192](https://github.com/Verwolfy/erp-mortier/actions/runs/42623241192) `success`. Service PostgreSQL éphémère et valeurs fictives : calcul à deux taux, justification serveur, refus espèces/versions ambiguës/inactifs/faux montants, droits clients fermés et historique non modifiable. **Ce n'est pas Supabase TEST ni la RPC transactionnelle `erp_sale_transaction` réelle**.
- **Contrat statique** `tests/test_tax_preview_sql_candidate.py` : parseur PostgreSQL/PLpgSQL et contrôles de sécurité. Un test a été corrigé pour reconnaître une fonction précédée de commentaires. CI `d9cedbe` [tests #42623649404](https://github.com/Verwolfy/erp-mortier/actions/runs/42623649404) et [audit #42623649371](https://github.com/Verwolfy/erp-mortier/actions/runs/42623649371) réussis : **3 192 tests**, zéro échec, un avertissement.
- **Pont Python non branché** : `modules/ventes/fiscal_preview.py` expose `simuler_tva_sql`, refuse l'auto-classification client, appelle la RPC candidate uniquement en lecture et revalide taux, sources, montants et sommes reçus. Tests fictifs `tests/test_fiscal_preview_rpc.py` ; aucune modification du circuit facturation existant.
- **Blocages** : `erp_sale_transaction` en production et `modules/ventes/service.py` utilisent encore les constantes TVA/timbre historiques, pas de preuve TVA par SKU validée en production, `factures` garde un taux global, `lignes_facture` sans colonnes TVA par ligne, remises globales/avoirs/exonérations non migrés, bac TEST inactif. Homologation fiscale/comptable et tests E2E restent obligatoires avant suppression des constantes.
- **Dossier technique et plan de suite** : `docs/FISCAL_TAX_V2_ETAPES_TEST_20261109.md`. **Statut global non terminé.** Validation complète prouvée sur `8b639693` : [tests ERP #42624303327](https://github.com/Verwolfy/erp-mortier/actions/runs/42624303327) et [audit #42624303505](https://github.com/Verwolfy/erp-mortier/actions/runs/42624303505) **success, 3 233 tests réussis, 0 échec, 1 avertissement de dépendance**. Aucun déploiement des objets TAX-V2 dans Supabase production (présence vérifiée négative via `to_regclass`/`to_regprocedure`).

---

## 9 novembre 2026 — calcul TVA daté par ligne, hors transaction de production

- **Action GitHub `main`** : nouvelle API `core.fiscalite_facturation.calculer_tva_lignes_classees`, isolée et sans IO. Elle reçoit des lignes de SKU avec classification TVA explicite, preuve de classification, montants HT en décimaux exacts et une date. Elle sélectionne exclusivement les références datées `TVA_TAUX_NORMAL` ou `TVA_TAUX_REDUIT`, exige statut `en_vigueur` et confiance `CONFIRMEE`, refuse un registre ambigu/incomplet et calcule la TVA par ligne.
- **Blocages explicites** : espèces/timbre non pris en charge ; exonérations, avoirs et cas spéciaux non déduits. Une classification fournie par l'appelant n'est **pas une homologation**. La fonction n'est pas reliée à `create_facture_brouillon` ni à `erp_sale_transaction`, et **ne crée aucun document**. Aucun taux réel n'est ajouté dans le code : tests sur valeurs fictives uniquement.
- **Régression** : `tests/test_fiscalite_facturation.py` couvre plusieurs taux par ligne, versions fiscales datées, absence de justificatif, conflit de versions, taux invalide et refus de timbre espèces. CI de la dernière tête `main` à contrôler.
- **Suite** : qualifier chaque SKU/régime et les quittances, développer le même contrôle atomique SQL sur base TEST, supprimer ensuite les six constantes historiques Python/SQL avec migration réversible et homologation comptable. La **production Supabase reste inchangée**. Branches GitHub : `main` seule.

---

## 9 novembre 2026 — FISCAL-READINESS-01 : couverture TVA SKU et SQL candidat durci

- **Production Supabase lue, non modifiée** : diagnostic SQL reproductible `sql/audits/fiscal_sales_readiness_readonly_20261109.sql` exécuté sur `wenydirqtmkywbxbxfal`. Au 9 novembre : **145 SKU actifs, 145 sans classification `VALIDEE` applicable**, deux lignes de `erp_sku_fiscalite` en `A_VALIDER`, zéro `VALIDEE` ; deux taux généraux TVA `CONFIRMEE` ; zéro `TVA_VENTE_TAUX`, zéro RPC `erp_facture_parametre`, RPC ventes legacy contenant encore ses anciens littéraux. Ce diagnostic **ne vaut pas homologation**.
- **Moteur métier préexistant conservé** : `core/classification_fiscale.py`, `core/precontrole_panier_fiscal.py`, `core/liaison_tva_sku.py`, `core/simulation_facture_tva_lignes.py` restent la voie unique des simulations non transactionnelles. Un prototype multi-taux/redistibution de remise globale a été ajouté puis retiré dans le même lot après vérification des règles de qualification strictes existantes : **aucun second moteur concurrent conservé**.
- **Durcissement SQL uniquement dans le brouillon 013** : `sql/013_facturation_parametree.sql` refuse désormais toutes les versions réglementaires concurrentes non confirmées applicables et rejette `paiement_especes=true` au lieu de calculer un timbre sur facture. Les tests `tests/test_facturation_sql_013.py` sont actualisés. **SQL 013 non déployé : le classement fiscal par SKU n'est toujours pas relié à la RPC.**
- **Audit préventif versionné** : `tests/test_fiscal_sales_readiness_readonly.py` vérifie un unique `SelectStmt` non destructif, sans homologation automatique. Voir `docs/FISCAL_READINESS_20261109.md`.
- **Restrictions** : zéro écriture Supabase, aucune donnée DEMO/SIM supprimée, aucun taux ou statut juridique inventé, aucune branche secondaire créée (seule `main`). Le projet TEST `ffuhbmcfyexsbjwhryvj` est `INACTIVE` ; aucune recette TX/SEC/E2E n'est revendiquée.
- **Prochaine étape** : qualifier juridiquement les 145 SKU actifs via processus approuvé, puis refaire la RPC Ventes par SKU et date, aligner Python et SQL, tester sur base isolée ; faire homologuer remises, avoirs et timbre sur quittance avant déploiement.

---

## 9 novembre 2026 — SECURITY-01 : surface SQL publique et verrou réglementaire concurrent

- **Audit production en lecture seule** : SQL reproductible `sql/audits/security_public_surface_readonly_20261109.sql`, contrôlé en exécution réelle. 101 relations publiques (96 tables RLS et cinq vues `security_invoker`), zéro privilège `SELECT`, `INSERT`, `UPDATE`, `DELETE` ou `REFERENCES` des rôles `anon`/`authenticated` sur ces relations ; 11 séquences publiques, aucune en `USAGE`/`SELECT` pour ces deux rôles. 92 tables avec RLS mais sans policy explicite restent potentiellement en refus par défaut ; ne pas ouvrir les droits. 39 fonctions publiques, dont 18 `SECURITY DEFINER`, aucune exécutable par les rôles clients. Huit fonctions accessibles aux rôles clients sont toutes des fonctions de retour `trigger` et invoker, **aucune fonction non-trigger** accessible dans ce contrôle. Les 18 definers possèdent tous un `search_path` déclaré. Preuve : `docs/SECURITY_PUBLIC_SURFACE_AUDIT_20261109.md`.
- **Contrôle reproductible** : `tests/test_security_public_surface_readonly.py` vérifie un seul `SelectStmt` PostgreSQL avec pglast et la présence des mesures de surface. SQL d'audit exécuté **sans mutation**.
- **Règles fiscales datées** : `core/reglementation.chercher_parametre` refuse désormais une version **applicable mais non confirmée**, même lorsqu'une autre valeur confirmée existe : impossibilité d'ignorer tacitement un projet contradictoire. Les versions historiques échues et futures restent exclues selon la date effective. Quatre tests ajoutés à `tests/test_reglementation.py`. Aucun taux fiscal ni RPC PostgreSQL modifié.
- **Première CI confirmée** : sur le commit code `a8dfe5d68d2a7665dcb00db70f37ab684bc8f3c9`, [tests](https://github.com/Verwolfy/erp-mortier/actions/runs/42590617528) et [audit](https://github.com/Verwolfy/erp-mortier/actions/runs/42590617517) en succès : **3 143 passed, 0 failed, 1 avertissement dépendance**. Le complément de mesure des huit fonctions trigger et la présente documentation seront revérifiés sur le dernier SHA de `main`.
- **Audit étendu dans le même lot** : la requête de sécurité versionnée mesure aussi les permissions `UPDATE`, `DELETE`, `REFERENCES` et les séquences. Résultat en lecture seule : **0** privilège client dans chacune de ces catégories, **11** séquences publiques avec **0** droits `USAGE`/`SELECT` côté clients. Le test statique et le rapport SECURITY-01 ont été synchronisés. Tout nouveau commit doit être validé par sa propre CI.
- **Restrictions maintenues** : une seule branche GitHub `main`. Aucune mutation de production, aucune migration, aucun changement `GRANT`/`RLS`, aucune suppression `DEMO/SIM`. La facturation legacy codée en dur et la validation juridique des trois références CNAS `a_confirmer` restent hors homologation.
- **À poursuivre** : revue métier de la fiscalité Ventes Python/SQL/RPC, activation d'un bac TEST suivant coûts/permissions approuvés, essais intégrés TX/SEC/E2E, surveillance des privilèges `UPDATE`/`DELETE` et des autres schémas, recette authentifiée Streamlit.

---

## 8 novembre 2026 — précontrôle fiscal daté + provenance des 33 migrations Supabase

- **Code `main`** : `core/preflight_reglementaire.py` ne compare plus `TVA_TAUX_NORMAL/REDUIT` à des nombres figés. Les lignes sont recherchées dans le registre avec dates d'effet et de fin, source, unité `fraction`, niveau `CONFIRMEE` et statut `en_vigueur`. Contradiction d'une version `a_confirmer` applicable en parallèle, valeurs hors bornes, date ou source invalide : refus explicite. Les `float` des réponses JSON PostgREST sont convertis en **chaînes uniquement pour le diagnostic** ; aucun calcul financier en `float`.
- **Tests de non-régression** : le scanner fiscal ne peut plus gagner de nouvelles occurrences des six constantes historiques détectées (`modules/ventes/service.py`, `sql/005_atomic_sales.sql`). Le correctif ne supprime **pas** ces six écarts, ne change aucun taux juridique et n'active aucune fonction de facturation. Les taux `TVA_VENTE_TAUX` requis par le moteur paramétrique ne sont pas chargés en production : ne pas activer la facturation réglementée en l'état.
- **CI prouvée sur commit code `b5d8e22`** : [ERP tests 42519791879](https://github.com/Verwolfy/erp-mortier/actions/runs/42519791879) `success` (**3 128 passed, 0 failed, 1 warning de dépendance**) et [audit 42519791841](https://github.com/Verwolfy/erp-mortier/actions/runs/42519791841) `success`. Les commits documentaires ultérieurs nécessitent contrôle CI sur le SHA le plus récent.
- **Réconciliation SQL coûts (lecture seule)** : 10 fichiers `sql/034` à `sql/043` **strictement identiques caractère par caractère** aux champs `statements[1]` des 10 dernières migrations natives Supabase. Preuve dans `docs/RECONCILIATION_COUTS_MIGRATIONS_20261108.md`.
- **Réconciliation SQL site (lecture seule)** : les 2 autres migrations se trouvent dans `Verwolfy/nextgen-website` : SQL 003 strictement identique, SQL 001 identique hormis **un saut de ligne final**. Preuve dans `docs/RECONCILIATION_MIGRATIONS_SITE_20261108.md`. Les 21 migrations ERP précédentes restent couvertes par la preuve historique du 5 novembre, sans nouvelle comparaison dans ce lot. **33 versions natives avec sources SQL rapprochées**, **pas de certification de diff de schéma réel complet**.
- **Objets site vérifiés en production** : `site_produits` (18 colonnes, RLS), `site_demandes` (20 colonnes, RLS) et vue `site_products` (13 colonnes) : aucun privilège `SELECT` pour `anon` ni `authenticated`, `service_role` autorisé. Les droits de tout le schéma n'ont pas été audités exhaustivement.
- **Restrictions respectées** : pas d'écriture SQL ni de migration production ; pas de changement de RLS/GRANT, ni suppression de données ou de DEMO/SIM ; aucune branche secondaire recréée. Le bac Supabase TEST demeure `INACTIVE`. Les trois valeurs CNAS `a_confirmer` restent non activables.
- **Suite obligatoirement ouverte** : retirer les six constantes légales legacy en synchronisant Python, `erp_sale_transaction` et SQL versionné, après qualification fiscale et essais en environnement TEST ; diff des objets/permissions réels ; test des parcours TX/SEC/E2E ; preuve Streamlit authentifiée ; validation des données réglementaires par un expert-comptable algérien.

---

## 8 novembre 2026 — consolidation GitHub : 44 branches secondaires supprimées, seule `main` conservée

- **Autorisation explicite** : le propriétaire demande de supprimer toutes les branches secondaires, après vérification/fusion, et de ne garder que `main`.
- **Inventaire vérifié** : 45 branches distantes au départ, dont 44 secondaires. 40 sans commit en avance sur `main`, quatre historiques divergentes mais déjà fusionnées dans les PR #31, #32, #33, #34 (SHA des têtes vérifiés), aucune PR ouverte. Pas de refusion d'ancien code.
- **Exécution réelle** : workflow ponctuel [#42518493728](https://github.com/Verwolfy/erp-mortier/actions/runs/42518493728) en `success`. Journal : **44 suppressions**. Vérification GitHub API finale : **une seule branche, `main`**. Preuve et inventaire dans `docs/BRANCHES_CONSOLIDATION_20261108.md`.
- **Sécurité** : aucun `force-push`, aucune migration, aucun changement RLS/GRANT, aucun effacement de données, aucun tag supprimé. Les branches *locales* d'un poste externe ne sont pas inspectables.
- **État de l'ERP** : le **nettoyage des branches GitHub est terminé**, mais pas la modernisation ERP complète. À faire : fiscalité legacy hardcodée en Python/SQL/RPC de production ; essais SQL sur environnement TEST ; validation SCF, paie et compliance ; recette Streamlit authentifiée ; analyse mesurée avant création des 18 index FK candidats. Trois valeurs CNAS `a_confirmer` restent interdites de calcul/dépôt automatique. Expert-comptable algérien requis avant production réglementaire.

---

## 8 novembre 2026 — ERP-034 : complément des candidats d'index FK (proposition non exécutée)

- **Audit performance vérifié** : Supabase PRINCIPALE signale 18 clés étrangères sans index de couverture, contre 15 propositions dans le candidat ERP-034 existant.
- **Correction GitHub (sans SQL exécuté)** : ajout de trois candidats `CREATE INDEX CONCURRENTLY IF NOT EXISTS` pour `erp_cost_drivers.of_id`, `erp_cost_of_validation_snapshot.of_id`, `erp_cost_pools.nature_code`. Test statique `tests/test_fk_index_candidates_034.py` pour 18 index et aucune autre instruction ; documentation `docs/ERP_034_COMPLEMENT_INDEX_FK_20261108.md`.
- **Audit de branches** : 43 secondaires comparées à `main` ; 39 sans commit en avance ; quatre branches NextGen divergentes historiques à analyser avant décision, **aucune fusion aveugle**.
- **CI main de départ** : SHA `5598462`, [tests](https://github.com/Verwolfy/erp-mortier/actions/runs/42516360509) et [audit](https://github.com/Verwolfy/erp-mortier/actions/runs/42516360347) réussis ; CI de la présente modification à vérifier sur sa PR.
- **Sécurité et schéma** : 92 tables RLS sans policy explicite ; 18 fonctions `SECURITY DEFINER` sur `public`, aucune exécutable par `anon`/`authenticated` dans le contrôle réalisé ; aucune modification RLS/GRANT. Registre natif Supabase : 33 migrations ; `public.schema_migrations` reste vide.
- **Décision** : ne pas lancer ERP-034 sur production avant test sur base isolée et mesure de charge. Environnement `erp-mortier-test` inactif. **Optimisation SQL en production et homologation réglementaire NON TERMINÉES**.

---

## 8 novembre 2026 — contrats de workflows et provenance SHA (PR #52)

- **PR livrée** : [#52](https://github.com/Verwolfy/erp-mortier/pull/52), fusion dans `main` au commit `a9c92c1a80c69d6bca96c65db030ece0b1d30c84`.
- **GOV-01, premier lot (partiel)** : `docs/CONTRATS_WORKFLOWS_P0_20261108.md` recense les transitions réelles avec états/conditions/effets sur Achats, Réception, Stock, OF/CQ, Factures, BL et Finance. `tests/test_workflow_contracts_p0.py` contrôle la présence de gardes versionnées dans le code SQL, **sans exécuter de mutation SQL**. Ce test statique ne remplace pas les parcours RPC acceptés/refusés en base de TEST.
- **REL-01, premier lot (partiel)** : `core/release_provenance.py` observe `git rev-parse HEAD` uniquement si `.git` local existe ; compare au SHA `ERP_RELEASE_EXPECTED_SHA` s'il est configuré ; affiche après authentification dans la barre latérale de `app.py` le SHA et son statut. Une simple variable `ERP_DEPLOY_SHA` donne l'état **non vérifié**, jamais une certification. Le SHA attendu doit être renseigné par le déploiement autorisé, et la preuve authentifiée sur Streamlit reste à collecter.
- **Tests PR** : [ERP 42468103495](https://github.com/Verwolfy/erp-mortier/actions/runs/42468103495) `success`, **2812 passed, 0 failed, 1 warning dépendance** ; [audit 42468103494](https://github.com/Verwolfy/erp-mortier/actions/runs/42468103494) `success`.
- **Prochaines actions** : `ENV-01` bac Supabase TEST séparé (non disponible/activé ici), tests d'intégration réels `TX-01/SEC-01/E2E-01`, recette authentifiée `REL-01`. Ne pas présumer de l'état déployé à partir de la CI.
- **Restrictions maintenues** : pas d'écriture, migration ou suppression en production ; données `DEMO/SIM` conservées ; **unicité PostgreSQL des tiers reste gelée** sur demande.

---

## 7 novembre 2026 — anti-doublons tiers étendu aux éditions (PR #51)

- **Livraison** : [PR #51](https://github.com/Verwolfy/erp-mortier/pull/51) fusionnée dans `main`, commit `7dd23f760516006d3202de3b854f11fdce1f9393`. Extension de la prévention des doublons Client/Fournisseur des créations aux **modifications** depuis l'éditeur Administration.
- **Mécanisme** : avant changement de `nom`, `nif` ou `rc`, `sauvegarder_modifications` lit tout le référentiel via `fetch_data_paginated`, reconstitue la fiche à partir de la ligne courante de Supabase et refuse toute collision normalisée avec une **autre** fiche ; le tiers lui-même est exclu. Échec de lecture, cible introuvable ou ID incohérent => **aucune écriture**. Les éditions sans modification d'identité ne déclenchent pas cette relecture. Erreur de doublon affichée avec l'ID de fiche existante, sans exposition NIF/RC.
- **Diagnostic SQL strictement lecture seule** : `docs/SQL_AUDIT_UNICITE_TIERS_20261107.sql` exécuté sur production, **0 groupe de collision détecté** sur NIF, RC ou noms simplifiés. Données inchangées.
- **Tests PR** : [tests ERP 42417648070](https://github.com/Verwolfy/erp-mortier/actions/runs/42417648070) `success`, **2779 passed, 0 failed, 1 warning de dépendance** ; [audit 42417648088](https://github.com/Verwolfy/erp-mortier/actions/runs/42417648088) `success`.
- **Limite de garantie** : la détection reste au niveau applicatif et **non transactionnel**. Les éditions/API directes hors du service et les créations simultanées ne sont pas garanties sans contrainte SQL/Pg. Une politique d'identité NIF/RC/pays et de multi-établissements doit être approuvée avant toute migration de production. Ne pas créer de contrainte unique sur le nom seul ; homonymes légitimes possibles.
- **Aucun effet production** : aucune migration SQL, écriture, suppression `DEMO/SIM`, modification RLS/GRANT, secrets ni mouvement financier/stock. Les références `DEMO/SIM` sont conservées jusqu'à finalisation de l'ERP.
- **Suite** : vérifier CI du dernier commit documentaire `main`, puis recette utilisateur Streamlit du blocage lors de modification ; concevoir la migration SQL conditionnée par validation des cas légaux et du plan de rollback.

---

## 7 novembre 2026 — prévention des doublons Clients et Fournisseurs (PR #50)

- **Vérification production en lecture seule** : Supabase `erp-mortier` contient 10 clients et 9 fournisseurs ; aucun nom exact normalisé en casse/espaces ni NIF/RC renseigné exactement dupliqué. Les tables `clients` et `fournisseurs` possèdent uniquement une unicité de clé primaire sur `client_id` et `fournisseur_id` ; aucune unicité métier en base à cette date.
- **Correction fusionnée** : [PR #50](https://github.com/Verwolfy/erp-mortier/pull/50), commit de fusion `0cce9c3a77c5dfdbe7559c94f7110b113e8a0870`. La création Clients/Fournisseurs effectue désormais une lecture Supabase paginée et stricte (échec si indisponible ou tronquée), normalise nom / NIF / RC, bloque un doublon ou une suspicion exacte et oriente vers l'ID de la fiche existante sans divulguer les numéros légaux.
- **Tests PR** : [ERP 42416552546](https://github.com/Verwolfy/erp-mortier/actions/runs/42416552546) `success` : **2 763 passed, 0 failed, 1 warning dépendance** ; [audit 42416552539](https://github.com/Verwolfy/erp-mortier/actions/runs/42416552539) `success`.
- **Documentation technique** : `docs/ANTI_DOUBLONS_TIERS_20261107.md` et `tests/test_admin_tier_duplicates.py`. Aucune écriture dans la base de production et aucune suppression des données `DEMO/SIM`.
- **Limite connue** : la vérification applicative n'est **pas atomique** contre les soumissions concurrentes ; les modifications des identités dans le tableau d'édition ne sont pas encore couvertes. Une migration pour contraintes NIF/RC, avec exceptions de périmètre et validation métier, reste à préparer/autoriser pour une garantie en base. Ne pas créer d'index unique sur le nom seul sans traitement des homonymes.
- **Suite** : vérifier la CI du dernier commit `main`, puis qualifier la règle d'identité par pays et cas de multi-établissements avant de modifier les contraintes de production.

---

## 7 novembre 2026 — correction ergonomie Dashboard DEMO et infobulle waterfall (PR #49)

- **Fusion GitHub :** [PR #49](https://github.com/Verwolfy/erp-mortier/pull/49), commit `f37a8b70c2360d6d546d4fc9e4221ca3c641d05d`.
- **Interface :** le mode DEMO et sa bannière de provenance sont désormais créés avant les neuf onglets Streamlit ; auparavant le sélecteur se trouvait après le bloc d'onglets. Les dates par défaut des KPI passent par `get_local_now()` (fuseau ERP), pas la date système du serveur.
- **Visualisation :** dans la cascade P&L indicative, le tooltip de la dernière barre affiche le solde réel via `customdata`, plutôt que `y=0` réservé à la mesure de total Plotly. Aucun calcul financier modifié ; ce n'est pas un EBITDA légal.
- **Tests de branche :** [ERP 42415338891](https://github.com/Verwolfy/erp-mortier/actions/runs/42415338891) `success`, **2 744 passed, 0 failed, 1 warning tiers** ; [audit 42415338897](https://github.com/Verwolfy/erp-mortier/actions/runs/42415338897) `success`. Le premier passage avait révélé un test figé sur `datetime.date.today()` (1 échec sur 2 744), corrigé sans changer le P&L.
- **Validation visuelle** : la recette documentée dans `docs/KPI_DEMO_VISUAL_QA_20261107.md` demande contrôle navigateur et mobile authentifiés. L'URL candidate `https://nextgent-erp.streamlit.app/` retourne HTTP 303 vers `share.streamlit.io` en lecture anonyme ; aucune preuve de version déployée obtenue.
- **Sécurité et données** : aucune écriture Supabase, aucune suppression `DEMO/SIM`, aucune modification SQL/RLS/GRANT/secrets. Les scénarios restent exclusivement fictifs et en mémoire lorsqu'on active DEMO.
- **Prochaine étape** : vérifier les workflows du dernier commit documentaire de `main`; ensuite, vérifier le SHA et l'affichage de l'application hébergée avec une session autorisée (sans divulgation de secrets).

---

## 7 novembre 2026 — smoke test Streamlit des neuf tableaux DEMO (PR #48)

- **Périmètre utilisateur :** conserver les références `DEMO/SIM` existantes jusqu'à la finalisation de l'ERP, utiliser les scénarios fictifs en mémoire pour tester les KPI et les graphiques ; aucune suppression ni insertion dans Supabase.
- **Résultat technique :** [PR #48](https://github.com/Verwolfy/erp-mortier/pull/48) fusionnée dans `main`, commit `5e7b87939066baf792a1d7e53a112a87a4519fd5`. `tests/test_dashboard_demo_streamlit_smoke.py` utilise le vrai moteur de rendu `streamlit.testing.v1.AppTest` avec 9 onglets, au moins 20 métriques, bannière démo et zéro exception. Les deux appels de lecture vers Supabase sont remplacés par un échec explicite : aucune contamination possible en mode démonstration. Les tests de calculs et isolation restent couverts par `tests/test_dashboard_demo_mode.py`.
- **Contrôles de branche :** [tests ERP 42413494220](https://github.com/Verwolfy/erp-mortier/actions/runs/42413494220) `success`, **2742 passed, 0 failed, 1 warning de dépendance** ; [audit 42413494313](https://github.com/Verwolfy/erp-mortier/actions/runs/42413494313) `success`.
- **Observation hébergée :** workflow `.github/workflows/streamlit-shell-observe.yml` déclenché également sur `modules/dashboards/views.py`, `service.py` et `demo.py`. Un éventuel HTTP 303 ne rapporte que l'hôte de redirection, jamais son chemin ou paramètre secret. Une observation anonyme ne confirme **ni la version déployée, ni les neuf panneaux authentifiés, ni l'affichage réel sur mobile**.
- **Conservation / intégrité :** aucun changement de schéma, RLS/GRANT, paramètres secrets, droits applicatifs ou données réelles ; pas de migration ni de suppression `DEMO/SIM`.
- **Suite :** vérifier les tests et audit GitHub du dernier commit documentaire `main`, consulter l'observateur public ; contrôle visuel dans Streamlit Cloud via une session authentifiée, sans révéler de clés ni déclencher de transactions métier. Une validation pixel/ergonomie nécessite une vraie session, car AppTest est un test de rendu tête-less.

---

## 7 novembre 2026 — mode de démonstration KPI/SIM isolé (PR #47)

- **Décision utilisateur :** conserver les références `DEMO/SIM` pour les développements/tests et préparer leur retrait **uniquement à la finalisation de l'ERP**, après qualification métier et sauvegardes approuvées ; aucune suppression anticipée.
- **Livraison :** [PR #47](https://github.com/Verwolfy/erp-mortier/pull/47), commit de fusion `72bbe47912952d8953d723e60b6bc06a12b2dd3b`. Nouvel interrupteur `Mode démonstration` au sein de `Tableaux de bord & KPIs`, 9 rubriques couvertes par des données fictives explicites `DEMO-KPI/SIM-KPI` construites en mémoire dans `modules/dashboards/demo.py`.
- **Isolation forte :** les mêmes fonctions métier calculent les KPI à partir d'un contexte de données fictives `dashboard_read_scope(demo_rows=...)`; aucun accès Supabase depuis les indicateurs pendant le rendu démo, aucune écriture, aucun repli silencieux vers le réel sur source manquante. L'état réel revient à la sortie du contexte. Les droits Dashboards continuent à s'appliquer.
- **Tests** : [ERP run 42412911317](https://github.com/Verwolfy/erp-mortier/actions/runs/42412911317) **success, 2741 passed, 1 warning**, et [audit run 42412911239](https://github.com/Verwolfy/erp-mortier/actions/runs/42412911239) **success**. Couverture : neuf tableaux, totaux, dates, exclure brouillons des indicateurs validés, test aucun réseau/référence sans préfixe, anti-contamination et retour au réel.
- **Précaution métier :** les valeurs fictives (y compris prix/FX/montants) ne représentent aucun tarif, taux fiscal/social, déclaration, comptabilisation ni opération de stock. Ne jamais fusionner jeu de formation et rapports réels. Les références `DEMO/SIM` déjà présentes dans la production demeurent intactes et signalées comme non homologuées.
- **Suite** : vérifier le sélecteur et les neuf graphiques dans la session Streamlit hébergée ; vérifier la CI du commit final `main` ; envisager export de snapshots/tests visuels avant homologation. Aucun retrait de `DEMO/SIM` avant la fin du projet.

---

## 7 novembre 2026 — refonte KPI et graphiques industriels (PR #46)

- **Action accomplie** : [PR #46](https://github.com/Verwolfy/erp-mortier/pull/46) fusionnée dans `main`, commit `d628e30a58b1e65cd7628b94b6c2302586f4dd44`. 9 onglets ERP conservés avec contrôles RBAC, lecture stricte et cache par rendu inchangés.
- **KPI et graphiques** : facturation brute HT par date, top clients horizontal, flux de trésorerie validés par jour/net/non affectés, OF par date de planification/achèvement de cohorte, rejet CQ par contrôle avec dénominateur réel, stocks périmés/à échéance/sans date, prix d'achat en DZD/unité de stock (taux de commande vérifié), cascade waterfall du P&L de gestion, ratios N/D en l'absence de dénominateur, et aucun seuil de CQ de 5 % inventé.
- **Provenance critique mesurée sur Supabase PRODUCTION (SQL en lecture seule)** : identifiants commençant par `DEMO` ou `SIM` : factures **3/4**, règlements **3/3**, OF **3/4**, commandes d'achat **3/4**, CRM **4/4**, RH **12/12**. Ces préfixes sont des indices, non une preuve individuelle de fiction. L'écran signale dynamiquement les références suspects via un diagnostic agrégé non destructif. Aucune ligne exclue, corrigée ni supprimée automatiquement.
- **Limites** : P&L non SCF officiel (coûts actuels et nets enregistrés), OEE/TRS et OTIF non calculables sans données de machine/livraison, pas de seuils cibles fabriqués. Cf. `docs/AUDIT_DASHBOARDS_KPI_INDUSTRIE_20261107.md`.
- **Vérifications PR** : [tests ERP 42410357719](https://github.com/Verwolfy/erp-mortier/actions/runs/42410357719) `success` : **2730 passed, 0 failed, 1 warning tiers**, [audit 42410357793](https://github.com/Verwolfy/erp-mortier/actions/runs/42410357793) `success`. Contrôles du commit final documentaire `main` encore à vérifier séparément.
- **Sécurité** : aucune modification des données SQL, schémas, autorisations RLS/GRANT, clés, écritures, lots ni factures. Nouveaux scénarios de tests locaux non connectés. L'interface Streamlit hébergée authentifiée reste à contrôler ; la CI ne prouve pas son déploiement.
- **Suites conditionnelles** : qualification métier des données `DEMO/SIM` et convention de suivi réel/formation avant de s'appuyer sur le reporting ; puis objectifs KPI validés, comparaison à périodes cohérentes, chargement paresseux des onglets et nouvelles collectes de temps machines/pertes/livraisons seulement après validation du schéma.

---

## 7 novembre 2026 — aides contextuelles clic et survol dans les modules ERP

- **Demande** : ajouter des infobulles expliquant notion, exécution et précautions dans les rubriques ERP. Capture de référence : Production → Consommations et contrôles → Historique Production.
- **Implémentation** : PR [#45](https://github.com/Verwolfy/erp-mortier/pull/45) fusionnée dans `main` via `3f9379b70b833a3e2250662507a9f8684f0a3241`. Catalogue central `modules/help/contextual.py` avec **68 rubriques**, `show_context_help` (popover au clic et explication au survol), `topic_help` (survol du sous-titre) et `field_help` (infobulle des champs/actions), couvrant plus de 300 contrôles statiques.
- **Modules** : Navigation, authentification, Administration/Sécurité, Achats, Stocks, Production/OF/CQ/Coûts, Ventes, CRM, Finance/SCF, RH, Tableaux de bord, Documents et Guide. Titres, onglets et rôles d'origine conservés. Les aides d'onglets sont dans leur contenu, car `st.tabs` 1.38 ne prend pas de bouton dans son libellé.
- **Tests** : [suite ERP PR 42405752388](https://github.com/Verwolfy/erp-mortier/actions/runs/42405752388) **success, 2711 passed, 0 failed, 1 warning** ; [audit PR 42405752425](https://github.com/Verwolfy/erp-mortier/actions/runs/42405752425) **success** ; [CRM lecture seule PR 42405752383](https://github.com/Verwolfy/erp-mortier/actions/runs/42405752383) **success**. Un premier run échoué sur des doublures Streamlit non adaptées à `popover` et `help`, puis corrigé et revérifié sans retirer les contrôles métier.
- **Documentation** : `docs/guide/aide_contextuelle_erp.md`, rubrique « ⓘ Aide contextuelle » ajoutée au Guide. Aucune requête ni écriture dans les popovers ; confidentialité, lecture seule et sauvegarde des résultats incertains rappelées.
- **Inchangés** : aucune modification SQL, RLS/GRANT, secrets, traitements métier, flux financiers ou permissions. Le déploiement visuel Streamlit et les tooltips sur mobile sont à vérifier en session authentifiée ; une CI verte ne le prouve pas.
- **Prochaine action** : vérifier les CI du dernier commit documentaire sur `main` ; contrôler dans Streamlit le clic, le survol et l'accessibilité du bouton d'aide, sans créer de transaction de test.

---

## 7 novembre 2026 — observation publique Streamlit (résultat réel)

- **PR #44 fusionnée** : [observer Streamlit](https://github.com/Verwolfy/erp-mortier/pull/44), commit `32d312767b8e799d8ac78fd51d6e4881af5c4a84`. Le workflow GitHub surveille les changements du module Production/Coûts et permet un lancement manuel. Aucune donnée métier ni migration Supabase modifiée.
- **Observation publique exécutée** : [run 42371278259](https://github.com/Verwolfy/erp-mortier/actions/runs/42371278259) `success` au sens exécution du script, mais son journal indique textuellement `Observation : Non confirmé. HTTP 303 (sans authentification)`. L'URL `https://nextgent-erp.streamlit.app/` est une cible configurée, pas une preuve de déploiement.
- **CI sur le commit de fusion** : [tests ERP 42371278112](https://github.com/Verwolfy/erp-mortier/actions/runs/42371278112) `success` ; [audit 42371278032](https://github.com/Verwolfy/erp-mortier/actions/runs/42371278032) `success`. Ceci valide le code testé, pas l'interface hébergée authentifiée.
- **Supabase production en lecture seule** : toujours 2 périodes `BROUILLON`, 0 charges, 0 assiettes, 0 pièce SCF validée, 0 OF terminé en novembre. Aucune opération ou validation créée.
- **Limite** : version Streamlit effectivement servie et rattachement `main`/`app.py` non vérifiables sans consultation authentifiée de l'hébergeur et de l'écran `SOF-ERP-COUTS-20261107-PRECHECK-02`. Pas de demande de secrets dans les journaux publics ; aucune rotation de clé.
- **Décision** : fermer le lot logiciel de précontrôle, laisser la clôture métier bloquée jusqu'aux justificatifs réels et à la vérification de l'application hébergée ; expert-comptable algérien nécessaire avant usage réglementaire.

---

## 7 novembre 2026 — repère de déploiement et nettoyage des CI (publication)

- **PR #42 fusionnée sur `main`** : [repère Streamlit et diagnostic des tests ignorés](https://github.com/Verwolfy/erp-mortier/pull/42), commit de fusion `3f40bec84db3ff95075f355bd8c9e70cc085b90d`. La page Production → Coûts industriels affiche désormais `SOF-ERP-COUTS-20261107-PRECHECK-02`, même en cas d'erreur du backend, sans exposer d'URL privée ni de secret. Deux tests UI ajoutés.
- **7 tests ignorés résolus** : le journal de la CI `42366629106` a identifié l'absence de `pglast`. Les workflows tests et audit utilisent désormais `pglast==7.22` comme dépendance de tests, sans modifier l'application de production. CI PR [tests `42366790365`](https://github.com/Verwolfy/erp-mortier/actions/runs/42366790365) et [audit `42366790332`](https://github.com/Verwolfy/erp-mortier/actions/runs/42366790332) : `success`, **2690 passed, 0 skipped, 133 warnings, 0 failed**. CI post-fusion PR42 sur `main` : tests `42366947601` et audit `42366947597`, tous deux `success`.
- **PR #43 fusionnée sur `main`** : [suppression d'appels fpdf2 dépréciés](https://github.com/Verwolfy/erp-mortier/pull/43), commit de fusion `3f63b24840a91164b531bc2f55e3a4ab2cc89bff`. Le changement `ln=True` → `new_x=XPos.LMARGIN, new_y=YPos.NEXT` et `pdf.output(dest="S")` → `pdf.output()` garde le comportement de mise en page. Test de non-régression sur facture et bon de livraison. CI PR [tests `42367072047`](https://github.com/Verwolfy/erp-mortier/actions/runs/42367072047) et [audit `42367072034`](https://github.com/Verwolfy/erp-mortier/actions/runs/42367072034) : `success`, **2691 passed, 0 skipped, 1 warning, 0 failed**. L'unique warning restant vient de `gotrue`, dépendance de `supabase==2.5.0` ; migration de dépendance non engagée.
- **Supabase production inchangée** : contrôle lecture seule réalisé, 2 périodes analytiques, 0 pool, 0 assiette, 0 pièce SCF validée, 1 SCF brouillon, 0 OF terminé en novembre et 2 OF terminés en octobre. Les périodes existantes ne sont pas validables ; aucune pièce, coût, clé ou date fictive créée.
- **Déploiement Streamlit NON VÉRIFIÉ** : l'URL exacte et les journaux d'hébergement n'ont pas été trouvés. Une CI verte et un repère intégré au code ne prouvent pas l'affichage effectif dans le navigateur. Le protocole est dans `docs/CAMPAGNE_DEPLOIEMENT_STREAMLIT_COUTS_20261107.md`. Les vérifications CI sur le commit final de `main` restent à constater.
- **Prochaine action** : contrôler les workflows post-publication sur `main`, puis confirmer le repère dans l'application hébergée et rapprocher les données comptables réelles uniquement lorsqu'elles existent. L'expert-comptable algérien doit valider toute utilisation réglementaire.

---

## 7 novembre 2026 — fermeture technique des garde-fous analytiques

- **Développement fusionné** : PR [#41](https://github.com/Verwolfy/erp-mortier/pull/41), fusion `68d8b1ac28a68158357110273507b21a8b4e446d`. Précontrôle analytique complété : total des charges et total réparti strictement positifs, montant individuel de charge strictement positif, assiette par OF strictement positive, refus explicite des totaux manquants, non finis ou non numériques. Aucun raccourci par équilibre 0 DZD = 0 DZD.
- **Tests de branche** : GitHub Actions [tests ERP 42361616168](https://github.com/Verwolfy/erp-mortier/actions/runs/42361616168) `success`, [audit 42361616136](https://github.com/Verwolfy/erp-mortier/actions/runs/42361616136) `success`. Les contrôles post-fusion sont distincts et doivent être consignés après exécution.
- **Schéma et données** : aucune migration SQL, aucun changement RLS/GRANT, aucune modification de secrets ou de données métier ; le précontrôle demeure non transactionnel, `erp_cost_validate_period` reste l'autorité finale.
- **État de production en lecture seule** : 2 périodes `BROUILLON`, 0 charges, 0 assiettes, 0 périodes validées, 1 pièce SCF `BROUILLON`, 0 pièce SCF `VALIDEE`, 0 OF terminé en novembre sur la fenêtre contrôlée. La clôture comptable n'est pas autorisée dans ces conditions.
- **Suite** : vérifier les workflows sur `main`, contrôler le déploiement hébergé Streamlit, puis attendre des justificatifs SCF réels validés, des coûts réels et des OF éligibles. Ne pas inventer d'écritures ni réaffecter artificiellement les dates. La validation réglementaire finale doit être conduite par un expert-comptable algérien.

---

## 6 novembre 2026 — fiabilisation du précontrôle des coûts industriels (fusionnée sur main)

- **Périmètre :** ajout au service `modules/production/cost_service.py` d'un précontrôle explicite des périodes (`get_validation_preflight`) avec lecture des charges, assiettes, rapprochement SCF, OF terminés de la période et audit. La RPC transactionnelle SQL demeure l'autorité finale.
- **Sécurité des écritures :** confirmation stricte des retours `INSERT/UPSERT` dans `create_period`, `add_pool`, `set_driver`, `create_nature`. En cas de confirmation absente, retour incertain et instruction de consulter Supabase avant nouvel essai.
- **Interface :** bouton manuel de précontrôle (lecture seule), détails des blocages, revérification avant appel de la validation irréversible ; guide utilisateur enrichi.
- **Tests et publication :** PR [#40](https://github.com/Verwolfy/erp-mortier/pull/40) fusionnée dans `main` par `a13727799db42f8f372b1d877082b6cc5d6a53f5`. Tests PR : [`42261358418`](https://github.com/Verwolfy/erp-mortier/actions/runs/42261358418) `success`, **2 666 passed, 7 skipped, 133 warnings, 0 failed** ; audit [`42261358416`](https://github.com/Verwolfy/erp-mortier/actions/runs/42261358416) `success`. Tests post-fusion [`42261592376`](https://github.com/Verwolfy/erp-mortier/actions/runs/42261592376) `success` ; audit post-fusion [`42261592288`](https://github.com/Verwolfy/erp-mortier/actions/runs/42261592288) `success`. Un test de doublure a été adapté pour simuler correctement la réponse d'insertion sans atténuer les contrôles.
- **Données production :** aucune modification ni validation effectuée. Deux brouillons de novembre sans charge ; OF terminés en octobre ; zéro pièce SCF validée. Aucune réécriture de dates, aucune génération de montant.
- **Documentation :** `docs/CAMPAGNE_PREVALIDATION_COUTS_INDUSTRIELS_20261106.md`.
- **Contrôle final Supabase principal (SQL lecture seule) :** 2 périodes BROUILLON, 0 VALIDE, 0 charges, 0 assiette, 0 preuve SCF, 0 pièce SCF VALIDE, 0 OF terminé éligible en novembre. Aucun montant inventé ni validation forcée.
- **Prochaine action :** vérifier la version réellement servie par Streamlit et obtenir les pièces SCF réelles validées, montants réels et mesures d'OF dans les périodes ; tant que ces prérequis n'existent pas, aucune clôture de période n'est acceptable. Les 7 tests ignorés et 133 avertissements existants restent à examiner.

---

## 6 novembre 2026 — audit réel des périodes analytiques et correction d'affichage (fusionnée sur main)

- **Cible** : GitHub `Verwolfy/erp-mortier`, PR [#39](https://github.com/Verwolfy/erp-mortier/pull/39) fusionnée avec commit `eac759848110d7acc97e2b1c2d6f7b4768be31c8`, Supabase principal `erp-mortier` (`wenydirqtmkywbxbxfal`).
- **Diagnostic SQL réel en lecture seule** : deux périodes libellées `Sofiane`, l'une 06/11/2026, l'autre 01–06/11/2026, statut `BROUILLON`, 0 charge, 0 assiette, 0 imputation. Six natures actives ; zéro pièce `scf_pieces` validée. OF terminés existants `SIM26_OF` (18/10/2026) et `OF-0001` (24/10/2026), tous deux hors de ces périodes.
- **Défaut vérifié** : `public.erp_cost_period_audit(period_id)` retourne `audit_ok=true` et `total_pools_dzd=0`, `total_impute_dzd=0` pour les deux périodes vides. Ce champ certifie uniquement l'équilibre arithmétique ; `public.erp_cost_validate_period(text)` impose séparément l'existence de charges et d'assiettes, ainsi que des preuves SCF documentées et validées : la validation de ces brouillons n'est pas autorisée.
- **Correction fusionnée** : `modules/production/cost_views.py` indique désormais « ÉQUILIBRÉ (ne vaut pas validation) » et avertit explicitement sur l'équilibre à zéro ; alerte pour une section de charges vide ; affiche les dates pour distinguer les périodes homonymes. Quatre tests UI de non-régression ajoutés dans `tests/test_industrial_cost_views_flows.py`. Consigne ajoutée à `modules/help/views.py`.
- **Sécurité et frontières** : aucun changement RLS, GRANT, clé, SQL ni donnée métier en production ; aucune pièce/comptabilisation inventée. La clé `service_role` doit rester exclusivement serveur. Le scan GitHub des secrets et la vérification des accès d'hébergement restent des contrôles distincts.
- **Preuves CI** : PR [run 42258973345](https://github.com/Verwolfy/erp-mortier/actions/runs/42258973345) `success` avec **2 643 passed, 7 skipped, 133 warnings, 0 failed** ; sur le commit de fusion `eac7598`, [tests ERP 42259251029](https://github.com/Verwolfy/erp-mortier/actions/runs/42259251029) `success` et [audit de réconciliation 42259250871](https://github.com/Verwolfy/erp-mortier/actions/runs/42259250871) `success`. Les 7 tests ignorés et 133 avertissements restent à examiner ; ne pas les présenter comme absents. Aucun test exécuté localement faute de dépendances Streamlit.
- **Prochaine action** : confirmer la version effectivement redéployée dans Streamlit sans exposer de secrets. Reprendre les coûts sur une période correspondant à des OF réels uniquement après disponibilité de charges, mesures et pièces SCF validées ; sinon laisser les périodes en brouillon. Aucun enregistrement réel créé. Les contrôles de ce commit documentaire doivent eux aussi être vérifiés.

---

## 4 novembre 2026 — refonte graphique documentaire selon le modèle approuvé

- **Implémentation sur `main`** : `modules/documents/layout_nextgen.py` (gabarit PDF A4 aux couleurs bleu marine/vert, bloc tiers, signatures par métier, QR vectoriel et tableaux à colonnes adaptées) et `modules/documents/views.py` (édition/Word adaptés aux familles documentaires).
- **20 modèles** couverts : tableaux financiers uniquement pour les types financiers ; BL/BR avec quantité livrée et réserves ; stock avec quantité sortie, observations et visa ; production avec lot/OF ; RH avec période/activité.
- **CI** : workflow « ERP - tests lot C facturation » du commit `54c92ea312999d0cb8a911f83a3092f69558179a` **success** (run `41808587362`). Audit de réconciliation distinct encore en cours lors du contrôle.
- **Limites** : brouillons non émis uniquement ; pas de calcul fiscal automatique, pas de suivi QR public ou registre Supabase, pas de confirmation visuelle du redéploiement Streamlit. Aucune modification de données métier ni de permissions Supabase.
- **À vérifier** : nouveaux PDF/Word réels pour devis, facture, BL, bon de consommation, cas multipage ; les libellés et champs doivent être affinés avant émission officielle.

---

## 3 novembre 2026 — Modèles de fiches techniques et FDS NEXTGEN (référence facture)

- Demande : reprendre la charte graphique de la facture fournie (logo, bleu marine, vert, encarts gris, identité société, QR) pour les fiches techniques (FT) et les fiches de données de sécurité (FDS).
- Code publié dans main : modules/documents/product_sheets.py (FT 10 rubriques, FDS 16 rubriques, PDF/Word/JSON, brouillons non validés), modules/documents/views.py (accès Documents > Fiches produits), tests/test_product_sheets_nextgen.py, modules/help/views.py et docs/guide/documents_ft_fds.md.
- Aucune caractéristique chimique, danger, performance ou référence normative spécifique n'est inventée. Le QR n'est qu'un identifiant interne, sans suivi public. Aucune écriture SQL/Supabase ni émission officielle.
- Preuve CI sur 948be60a : workflow facturation 41681524067 réussi (2 333 tests réussis, 7 ignorés, 6 avertissements) et audit 41681524495 réussi. Les tests ignorés préexistants restent à qualifier ; les avertissements des modèles FT/FDS ont été réduits ensuite.
- Correctif ultérieur 2a7967b : suppression d'un appel PDF déprécié, normalisation typographique minimale et réinitialisation des champs lors du changement de modèle. La validation CI de ce correctif est encore à confirmer.
- Reste à faire : contrôle visuel des PDF/Word depuis l'application hébergée, vérification du logo et des QR, et procédures de qualification/approbation technique et réglementaire avant toute publication.

---

## 3 novembre 2026 — bibliothèque documentaire NEXTGEN intégrée à main

- **Accès ERP :** Administration → « 📄 Documents NEXTGEN » (onglet soumis aux habilitations historiques d'Administration). Aucun nouveau rôle, GRANT ou RLS.
- **20 modèles** : Ventes (5), Achats (4), Stocks (4), Production (3), Finance (2), RH (2). Édition manuelle, table de lignes, exports PDF A4, Word DOCX modifiable et JSON.
- **Identité :** logo officiel fourni stocké dans `assets/nextgen_logo.jpg` ; dénomination SARL NEXT GENRATION BUILDING SOLUTIONS, adresse de facturation à Bouira, RC, NIF et email dans les exports.
- **QR :** identifiant `NG-<UUID aléatoire>` par brouillon ; payload autonome (émetteur/type/numéro/date/ID). **Il n'existe pas encore de suivi centralisé en base ni de page de validation en ligne.**
- **Garde-fous :** tous les exports portent « BROUILLON - NON VALABLE / NON EMIS » ; aucun calcul de taxe supposé, aucune création de facture, commande, mouvement ou écriture dans Supabase. Les montants sont des champs fournis.
- **Code :** `modules/documents/views.py`, `modules/admin/views.py`, `tests/test_documents_nextgen.py`, `requirements.txt`, `modules/help/views.py`. Aucun SQL de production exécuté.
- **CI :** à la publication du commit `66dea001f4af754ddfee8d679d299cc10b695bae`, workflow « ERP - tests lot C facturation » déclaré **success** ; audit de réconciliation encore en cours à ce moment. L'affichage hébergé Streamlit et les exports en navigateur restent à vérifier.
- **Suites :** tester le déploiement hébergé et les 20 exports ; raccorder progressivement chaque document aux données métier et permissions spécifiques ; concevoir registre QR/endpoint sécurisé avant de parler de vérification publique ; homologuer le fiscal avant émission de factures ou avoirs.

---

## 3 novembre 2026 — Diagnostic de connexion Achats

Le diagnostic distingue la configuration manquante, la clé vide, l’URL invalide, le refus de la cible et l’échec de création du client. Seuls des messages prédéfinis sont affichés. La suite locale comprend 2 337 tests réussis. Après reconnexion ADMIN, une nouvelle tentative avec le fournisseur et la matière fictifs a confirmé le message « Paramètre absent dans Streamlit Secrets : supabase.stock_service_key. » Aucun enregistrement pour l’opération ACH-UI-8d013999552040fa99eb295434207228 lors du contrôle SQL. Une commande fictive existante, stock 0,003 KG. Le correctif 00918d5 identifie le nom manquant par un contrôle de présence. Le rétablissement nécessite la saisie confidentielle du paramètre dans la section [supabase] du déploiement. La bibliothèque épinglée supabase 2.5.0 vérifie un format JWT. Après configuration, utiliser le dossier de la nouvelle tentative du 3 novembre si la session est conservée et rapprocher le résultat en base.

## 2 novembre 2026 — Achats : essais fictifs autorisés en production

- Autorisation utilisateur : créer des enregistrements fictifs pour les audits dans chaque module, à supprimer en fin d’audit. Fournisseur SIM-AUD-FOU-001 et matière SIM-AUD-MP-001 créés avec noms [FICTIF AUDIT], sans identité fiscale ou contact inventé. Registre de nettoyage : ces références, leurs documents, lignes, opérations/outbox, lots, mouvements et stock exclusivement liés aux essais devront être rapprochés avant suppression.
- Commande fictive CMA-0001 : 0,003 KG à 10 DZD/KG, total 0,03 DZD ; opération ACH-UI-f69847663ade494fb506c9279fcb0c2f. Tentative Streamlit non confirmée et absence en base vérifiée ; la RPC Supabase appelée directement avec le même identifiant a ensuite réussi. Il ne s’agit pas d’une validation du chemin d’écriture Streamlit.
- Formulaire hébergé : péremption vide, quantité 0,003 visible ; soumission NON_CONFORME refusée. Diagnostic déployé puis reprise testée : création du client serveur dédié indisponible avant envoi. Configuration Supabase/clé dédiée du déploiement à vérifier, aucune modification de secret. Les dossiers de reprise sont conservés.
- RPC directes : première réception 0,001 puis solde 0,002, statut partiel puis RECEPTIONNE. Répétition de la première opération sans doublon ; contrôle SQL final : deux réceptions, deux mouvements, deux lots sans péremption, stock 0,003 KG à CMP 10 DZD. Identifiants et nettoyage documentés dans docs/AUDIT_DONNEES_FICTIVES.md ; les données fictives peuvent affecter les agrégats jusqu’au nettoyage.
- Amélioration du diagnostic Achats : distinguer la création du client avant envoi des erreurs RPC ; ne présenter que des messages fixes et des codes serveur autorisés, jamais le détail d’exception potentiellement sensible. Dossier de reprise préservé.
- 2 333 tests finaux réussis ; les deux Actions du correctif bd29437 sont vertes : audit 41527883868 et tests 41527883877. Guide complété sur le diagnostic. Aucun changement de schéma, de permission ou de contrôle de sécurité ; projet TEST non sollicité.

---

## 2 novembre 2026 — Achats : réception partielle et péremption

- Relecture de la réception partielle : le solde est calculé par matière, la valorisation utilise le prix moyen pondéré et le taux historique de la commande, et la RPC SQL contrôle à nouveau les quantités sous verrou. Les réceptions avec réserve ou non conformes restent bloquées.
- Correction : la date de péremption est facultative et ne prend plus automatiquement la date du jour ; si elle est omise, aucune date n’est transmise. La quantité restante est affichée avec suffisamment de décimales pour les petits soldes. Guide Achats actualisé.
- Tests : 138 ciblés et 2 331 sur la suite complète réussis ; date absente ou explicitement choisie, soldes 0,001 et 0,0001, scénarios de réception et contrôles existants ; aucune commande, réception ni entrée stock créée. Aucun changement de schéma ou de données Supabase ; TEST non sollicité.
- Vérification hébergée limitée : le registre ne contient pas de commande réceptionnable, donc le formulaire de réception ne peut pas être ouvert sur des données réelles sans création métier. Commit 9761880 : [tests GitHub](https://github.com/Verwolfy/erp-mortier/actions/runs/41524620239) et [audit GitHub](https://github.com/Verwolfy/erp-mortier/actions/runs/41524620350) réussis ; guide actualisé visible dans l’ERP hébergé.

---

## 2 novembre 2026 — Achats : lectures et parcours sécurisés

- Atelier paie mis en pause à la demande ; reprise du module Achats. Les trois onglets hébergés ont été consultés en ADMIN sans validation : fournisseur et article visibles, interface indiquant aucune commande ni réception ; aucune transaction créée.
- Correction : lectures paginées contrôlées des fournisseurs, matières, commandes, lignes et réceptions, filtrage serveur paginé par document, contrôles de permission maintenus. Une erreur ou un volume supérieur à 10 000 lignes bloque la rubrique au lieu de simuler un registre vide ; les sections et référentiels sont isolés. Les lectures paginées ne forment pas un instantané transactionnel.
- Quantité de commande affichée à trois décimales, correspondant au minimum 0,001 ; Guide Achats complété sur réception partielle, conformité, taux historique et erreur de lecture. Aucun schéma ni donnée Supabase modifié ; TEST non sollicité.
- Tests hors réseau : 172 ciblés et 2 327 sur la suite complète réussis. Commit c24c93c : [tests GitHub](https://github.com/Verwolfy/erp-mortier/actions/runs/41523831919) et [audit GitHub](https://github.com/Verwolfy/erp-mortier/actions/runs/41523831898) réussis. Déploiement hébergé confirmé : quantité 0,001 et les trois onglets visibles. Parcours de réception réelle non exécuté faute de commande de test autorisée.

---

## 2 novembre 2026 — vérification hébergée de l’atelier DGI fictif

- Authentification sécurisée réussie dans Streamlit ; module RH et ses 10 fiches SIM-RH visibles. La sélection de l’atelier présente huit options.
- Onglet « Atelier paie fictive » : comparaison DGI 2022 disponible et testée en lecture pour SIM-RH-001 (brut 41 000, assiette 37 310, IRG 2 481,30, net 34 828,70 DA) et SIM-RH-008 (brut 48 000, assiette 43 680, IRG 4 093,60, net 39 586,40 DA). Aucun bulletin ou paiement créé.
- Les 12 cas de test locaux couvrent les huit lignes et les identifiants refusés ; suite complète 2 321 tests. CI du commit c178f3cb71ffc912519bd44773d028203cb4c601 : [audit](https://github.com/Verwolfy/erp-mortier/actions/runs/41520135849) et [tests](https://github.com/Verwolfy/erp-mortier/actions/runs/41520135917) réussis.
- Les références réglementaires CNAS et IRG ne sont pas activées : les exemples fixes sont documentaires, sans qualification de paie réelle. Aucune écriture Supabase pendant cette intervention ; TEST non sollicité.

---

## 2 novembre 2026 — comparaison DGI 2022 dans l'atelier RH

- À la demande de l’utilisateur, ajout dans RH/Atelier paie fictive d’un bouton distinct de l’exemple arbitraire affichant les huit comparaisons DGI 2022 déjà documentées : brut fictif, cotisation salariale hypothétique à 9 %, assiette, IRG extrait de la table, net arithmétique et quote-part employeur hypothétique 25 %.
- Sélection strictement limitée aux huit identifiants SIM-RH actifs avec marqueur [FICTIF] ; autorisation Paie/lecture revérifiée au clic ; données fixes en mémoire, aucune écriture ni bulletin. Hypothèses et liens DGI/JO visibles : aucun calcul pour d’autres assiettes, aucune prime ou autre retenue simulée.
- 12 tests des huit lignes et des identifiants interdits ; AppTest vérifie les écrans, l’exclusion d’un salarié réel et les montants du premier cas, sans aucune écriture.
- Les trois références CNAS/IRG ne sont pas activées : date/version, assiettes, coût employeur complet et ordre d’arrondi restent à établir. Ne pas présenter cette comparaison comme une paie homologuée. Guide GUIDE-11 et dossier de simulation complétés.
- 2 321 tests locaux réussis, dont l’AppTest de la comparaison et des 13 rubriques du guide. Aucune modification Supabase, de permission ou transaction métier ; TEST non sollicité. CI et déploiement Streamlit à vérifier après publication.

---

## 2 novembre 2026 — comparaison paie fictive avec table DGI 2022

- Demande utilisateur : appliquer le barème DGI 2022, activer les paramètres CNAS/IRG et simuler des fiches sur l'ERP. Relecture production : les trois références sont absentes et huit profils SIM-RH actifs existent.
- Réalisé : simulation documentaire de huit salaires fictifs de 41 000 à 48 000 DA, retenue salariale hypothétique 9 %, quote-part patronale hypothétique 25 %, IRG relevé sur huit lignes de la table DGI 2022. Hypothèses et résultats dans `docs/RH_SIMULATIONS.md`, aucune prime ni autre retenue supposée. Ce n’est pas un coût employeur complet ni une paie légale validée.
- Non réalisé : aucune activation de référence et aucune simulation DGI 2022 dans l’ERP, car le moteur et l’ordre d’arrondi diffèrent de la table pour certains montants et l’applicabilité aux assiettes/primes n’est pas établie. Les simulations de l’atelier utilisent toujours des valeurs fictives distinctes. Aucun bulletin ou paiement réel ; aucune écriture Supabase ; TEST non sollicité.
- Environnement local indisponible : tests automatisés et affichage Streamlit non exécutés pendant cette intervention. Vérification en lecture seule des sources officielles, du registre et de l’arithmétique.
- Suite : établir arrondis et assiettes, corriger et tester le moteur, préparer l'activation traçable des trois références, vérifier l’ERP connecté avec ces mêmes fiches fictives.

---

## 2 novembre 2026 — IRG : contre-exemple de double arrondi

- Les deux Actions de l'atelier fictif `2707b964ade09dc3e4d5079a1b3e464f4ea9b194` sont vertes : audit 41517413157 et tests 41517413066.
- Table DGI 2022 : parmi 12 lignes de bases fictives, l'essai de double arrondi reproduit 11 valeurs mais donne 957,90 DA à 32 000 DA alors que la DGI indique 957,80 DA. Le calcul non arrondi de la formule aboutit à environ 957,845588 DA ; arrondi direct au dixième = 957,80, après arrondi préalable au centime = 957,90.
- Ajout d'un test expérimental reproductible et du raisonnement dans le dossier de qualification. Ce constat ne prouve pas l'ordre légal des arrondis ni l'application aux bases non multiples de 10. Code fiscal consolidé 2026 toujours à consulter.
- 2 309 tests locaux réussis ; AppTest du guide réussi. CI et déploiement hébergé à contrôler après publication.
- Aucune modification du moteur de paie, aucune règle active ou écriture Supabase ; employés et congés fictifs conservés, TEST non sollicité. Prochaine étape : vérifier les sources applicables et comparer les seuils/assiettes avant qualification et déploiement réglementaire.

---

## 2 novembre 2026 — atelier de paie fictive dans RH

- Demande utilisateur : activer CNAS/IRG et simuler des salaires fictifs sur l'ERP. Contrôle SQL PRODUCTION : les trois codes de références sont absents ; huit employés SIM-RH actifs existent.
- Les sources/arrondis et le coût employeur complet ne sont pas suffisamment établis pour marquer les règles réglementaires confirmées. Aucune référence n'a été activée, aucune règle juridique inventée et les garde-fous existants sont conservés.
- Ajout d'un onglet RH « Atelier paie fictive » sous la permission existante Paie/lecture, revérifiée au clic. Choix limité à SIM-RH-001..008 actifs et nom [FICTIF], calcul local en mémoire. Taux 5 %/10 % et retenue 1 000 DA explicitement arbitraires, ni CNAS ni IRG ; aucun bulletin ou paiement, aucune écriture.
- Tests AppTest avec un salarié réel et un faux marqueur : seule la fiche admissible est proposée, résultat arithmétique vérifié, aucun service d'écriture appelé. Guide intégré et dossier de simulation complétés, repère GUIDE-09.
- 2 308 tests locaux réussis, dont AppTest de l’atelier et du guide. Aucune modification Supabase, permission, RLS ou paie réelle ; TEST non sollicité. CI et déploiement hébergé à vérifier après publication.
- Suite : vérifier les Actions et l'onglet connecté ; confirmer les sources consolidées, assiettes, taux et arrondis réglementaires pour permettre l'activation demandée sans présenter des valeurs fictives comme des règles valides.

---

## 2 novembre 2026 — recherche sur l'arrondi IRG

- Recherche en sources primaires : le JO n°57/1990 article 324 énonce une règle générale sous réserve de dispositions spéciales. Son application exacte aux retenues salariales et sa version consolidée 2026 restent à établir ; la page DGI annonçant le code 2026 a été trouvée mais son téléchargement n'a pas abouti.
- Essai hors ligne : un arrondi expérimental final au dixième reproduit les quatre exemples DGI 2022 précédemment comparés. Ce petit échantillon ne constitue ni une qualification, ni une preuve des étapes ou de la portée juridique. Test reproductible `tests/test_irg_recherche_arrondi.py`, dossier paie complété.
- Aucun changement du moteur, taux ou référence de production, aucune écriture Supabase ni modification de droit. Projet TEST non sollicité. Les bulletins officiels restent bloqués.
- Validation : 23 tests ciblés et 2 307 tests locaux réussis ; CI à contrôler après publication.
- Suite : consulter le code consolidé et les éventuelles dispositions spéciales, élargir les cas de comparaison aux seuils et aux assiettes non multiples de 10, puis qualifier les trois références avant déploiement.

---

## 2 novembre 2026 — Guide & Aide : règles de paie et références

- Ajout de la rubrique « Paie : règles et références » : périmètre régime général, choix utilisateur sur base/rendement/panier et charges, limites de qualification, CNAS, IRG, formation et apprentissage. Chaque sujet réglementaire est relié aux sources DGI ou Journal officiel et distingue source publiée, application à vérifier et choix de produit.
- Explication du diagnostic « Non »/erreur/« Oui » et lien vers le dossier détaillé. Les références CNAS/IRG restent non qualifiées ; aucun paramètre, paiement, bulletin ou changement Supabase ou de permission. TEST non sollicité.
- Repère SOF-ERP-20261102-GUIDE-08. 2 306 tests locaux réussis ; AppTest vérifie les 13 rubriques, les liens et limites du guide. CI à contrôler après publication ; déploiement dans une session autorisée à confirmer.

---

## 2 novembre 2026 — précisions métier pour la paie

- Réponses utilisateur : moins de 20 employés réels, hors jeu fictif ; premier modèle salaire de base + primes mensuelles de rendement et de panier ; clé de répartition à définir par charge collective.
- Recherche : l’article 56 LF 2022 crée une exonération de taxe de formation professionnelle pour les employeurs de moins de 20 employés ; la LF 2026 modifie d’autres éléments du dispositif. Vérification du texte consolidé, du décompte et de l’application à l’entreprise encore requise. Ne pas étendre automatiquement ce traitement à l’apprentissage.
- Matrice des postes, hypothèses, sources et éléments non qualifiés consignée dans `docs/PAIE_QUALIFICATION_20261102.md`. Les taux CNAS et barème IRG ne sont pas activés ; aucun changement Supabase ou permission. TEST non sollicité.
- Suite : établir le traitement fiscal et social des deux primes avec leurs conditions ; vérifier les règles d’arrondi IRG ; qualifier chaque contribution et sa clé de répartition avec sources et dates.

---

## 2 novembre 2026 — périmètre paie confirmé

- Choix de l’utilisateur : salariés du régime général d’abord ; coût employeur aussi complet que possible, avec détail ; objectif à terme de bulletins utilisables après vérification complète.
- Loi de finances 2026, articles 18–20 : formation professionnelle et apprentissage à examiner distinctement sur la masse salariale semestrielle et selon les dépenses réalisées ; aucune application automatique de taux fixes par bulletin. Sources et limites dans `docs/PAIE_QUALIFICATION_20261102.md`.
- Les écarts IRG et la définition complète des contributions ne sont pas encore résolus. Aucun paramètre actif ou règle juridique ajouté, aucune écriture Supabase, aucun droit modifié ; projet TEST non sollicité.
- Suite : recouper les textes officiels et arrondis, définir les postes collectifs/non calculables, tester les valeurs de référence avant toute qualification.

---

## 2 novembre 2026 — qualification IRG/CNAS : éléments et écarts

- Analyse demandée des trois références, documentée dans `docs/PAIE_QUALIFICATION_20261102.md`. Journal officiel n°49/2015 p.7 : tableau 25 % employeur, 9 % salarié, 0,5 % fonds des œuvres sociales, total 34,5 %. Vérification requise de la version applicable, des autres contributions et de la signification du champ coût employeur avant paramétrage.
- Rapprochement de quatre montants fictifs du moteur avec la table DGI 2022 : concordance à 50 000 DA mais écarts de -0,05 DA à 33 000, -0,04 DA à 35 000 et -0,02 DA à 35 010. Règles d’arrondi et application 2026 à établir ; pas de correction d’arrondi déduite de quelques exemples.
- Aucun paramètre inséré ou qualifié, aucun bulletin réel, aucune modification de schéma/droit. TEST non sollicité. Le diagnostic reste incomplet ; ne pas affirmer que les trois indicateurs sont activés ou que la paie est homologuée.
- Références et critères de finalisation inscrits au dossier. Aucun calcul légal n’a été inventé ; la fixture d’essai n’est pas une règle de production.

---

## 2 novembre 2026 — diagnostic écran IRG/CNAS

- Capture utilisateur : les trois indicateurs affichent « Non » au 02/11/2026.
- Contrôle SQL en lecture seule sur PRODUCTION : aucune ligne sous les codes `CNAS_SALARIE_TAUX`, `CNAS_EMPLOYEUR_TAUX`, `IRG_SALAIRES_MENSUEL` dans les registres respectifs. Le résultat correspond au comportement de `core/preflight_paie.py` ; la capture seule ne prouve pas la version hébergée.
- La [DGI présente les règles de traitement des salaires](https://www.mfdgi.gov.dz/fr/particuliers/irg-traitements-et-salaires) et diffuse une [table IRG 2022](https://www.mfdgi.gov.dz/images/bareme_irg/TABLE_IRG_2022.pdf). Ces sources sont des pistes documentaires ; leur applicabilité complète à la date et les paramètres CNAS doivent être vérifiés avant toute qualification.
- Aucun taux ou statut juridique ajouté ou modifié. La paie demeure non homologuée. Les simulations locales précédentes utilisent des valeurs explicitement fictives et ne valident pas ces paramètres.
- Le correctif précédent `ecbc174096c000d4bb28b59183f34bebdf6ed060` a réussi ses deux CI : [tests](https://github.com/Verwolfy/erp-mortier/actions/runs/41457688163), [audit](https://github.com/Verwolfy/erp-mortier/actions/runs/41457688076). Aucune écriture Supabase lors de ce diagnostic ; TEST non sollicité.
- Suite : constituer et recouper les sources officielles, dates d’effet, unités et règles de calcul, puis procéder aux tests et à la qualification réglementaire sans activer prématurément la paie réelle.

---

## 2 novembre 2026 — RH : retour incertain et congés fictifs visibles

- Les Actions du scénario `41058c1b03f1b91e4d58e8bc1dda400842b18213` sont réussies : [audit](https://github.com/Verwolfy/erp-mortier/actions/runs/41456800413), [tests](https://github.com/Verwolfy/erp-mortier/actions/runs/41456800460).
- Le registre signale désormais les demandes fictives `SIM-CNG-` qui figurent dans les compteurs.
- Les formulaires d’employé et de congé présentent un message de résultat non confirmé lors d’une erreur d’écriture et invitent à vérifier le registre avant une nouvelle tentative ; aucune exception technique n’est exposée. Il ne s’agit pas d’une reprise idempotente transactionnelle.
- Test AppTest avec écriture simulée incertaine : aucune exception à l’écran, aucun faux succès, avertissement visible, sans accès réseau ou écriture métier.
- Pas de modification Supabase, pas de changement des fiches/congés fictifs, aucun paiement ni permission modifiée ; TEST reste en pause. Le cycle d’approbation des congés et la paie homologuée restent à développer séparément.
- CI de ce changement à vérifier après publication.

---

## 2 novembre 2026 — scénario RH congés et paie simulée

- À la demande de l’utilisateur, trois demandes fictives `SIM-CNG-001` à `003` créées en PRODUCTION sur les employés SIM-RH-004, 006 et 008, marque `[SIMULATION]`, statut EN_ATTENTE ; insertion unique sans écrasement et relecture SQL. Aucune approbation, suppression ou modification des droits.
- Huit bulletins fictifs calculés hors ligne avec `preparer_bulletin_paie` ; taux et retenue arbitraires clairement étiquetés TEST_FICTIF, sans valeur fiscale, aucune preuve juridique prétendue. Aucun bulletin ni paiement enregistré en base. Scénarios et limites détaillés dans `docs/RH_SIMULATIONS.md`.
- Les trois congés apparaissent dans les compteurs de production. Les 10 employés fictifs et le projet TEST en pause sont conservés.
- Le cycle complet ne peut être revendiqué : approbation/annulation des congés et émission de bulletin homologuée restent à implémenter et auditer. Ne pas inventer de règle juridique.
- Tests ciblés : 28 réussis ; suite complète : 2 304 tests réussis. CI à vérifier après publication. Aucune transaction financière ni déclaration.

---

## 2 novembre 2026 — RH : lectures et validation des congés

- Lectures des employés et congés paginées et contrôlées ; panne ou refus affiché explicitement au lieu d’un registre faussement vide. Les formulaires restent bloqués si les lectures nécessaires échouent.
- Avant une demande, le service vérifie dates ISO, ordre des dates et employé existant actif, avec nouvelle lecture. Aucune règle de droit aux congés inventée. Cette vérification applicative n’est pas atomique : une modification concurrente reste possible avant insertion.
- Erreur de saisie ou de lecture : demande non confirmée, registre à vérifier avant nouvelle tentative. L’écriture hybride et sa reprise restent à auditer séparément.
- Tests isolés sur données fictives : employés inexistants/inactifs, dates invalides/inversées, panne et cas valide sans écriture réelle. Suite complète : **2 303 tests réussis**, dont un test regroupant six scénarios isolés. `git diff --check` réussi.
- Aucune écriture Supabase, aucun congé créé, aucun changement de permission ; les 10 employés fictifs existants sont conservés. TEST non sollicité.
- Suite : vérifier la CI et le rendu hébergé, puis sécuriser les écritures et la reprise incertaine ; la finalisation RH n’est pas encore acquise.

---

## 2 novembre 2026 — priorité RH et employés fictifs en production

### Autorisation et réalisation
- L’utilisateur demande explicitement de commencer par RH et d’ajouter des employés fictifs dans la base principale pour toutes les simulations du module. Cette autorisation porte sur ces fiches fictives, pas sur des transactions réelles, paiements, déclarations ou changements de droits.
- Schéma `public.employes` contrôlé : 8 colonnes texte, clé primaire employe_id, pas de trigger applicatif ; références entrantes demandes_conges et paie_bulletins_v2. Registre vide avant intervention.
- **10 employés fictifs insérés et relus en PRODUCTION** `wenydirqtmkywbxbxfal` : `SIM-RH-001` à `SIM-RH-010`, noms `[FICTIF]`, 8 actifs et 2 inactifs, six services, hiérarchie de managers valide. Une seule insertion, aucun écrasement de ligne existante.
- 0 congé et 0 bulletin v2 liés au jeu après insertion. Aucun compte utilisateur, salaire, transaction financière ou pièce juridique créé. Pas de synchronisation Sheets.
- PROD ACTIVE_HEALTHY ; TEST INACTIVE, non réveillé. RLS employes active après insertion ; aucun schéma ou droit changé.
- Fixture durable `tests/fixtures/rh_simulation_employes.json` et dossier `docs/RH_SIMULATIONS.md` : ID, scénarios, limites et priorités de finalisation. Le Dashboard inclut les 8 actifs fictifs ; avertissement ajouté au registre et guide complété.
- Correction RH : quand tous les employés sont inactifs, le formulaire de congé vide est remplacé par un message explicite ; aucun envoi possible depuis cette vue sans employé actif.

### Preuves
- **2 302 tests locaux réussis**. Tests du jeu : 10 identifiants uniques, 8 actifs, six services, managers valides, séquence réelle EMP inchangée.
- Streamlit AppTest réel : affichage de l’avertissement, seulement 8 employés sélectionnables, 009/010 exclus, zéro sélecteur/bouton de congé lorsque tous sont inactifs ; écritures interdites par doubles de test.
- Compilation et `git diff --check` réussis. Commit `7e35d902af43b96d304cb9029c79175909a93528` : [audit GitHub réussi](https://github.com/Verwolfy/erp-mortier/actions/runs/41454872814), [tests facturation et suite complète réussis](https://github.com/Verwolfy/erp-mortier/actions/runs/41454872781). Les 12 rubriques du guide rendent sans exception.
- Vérification SQL réelle limitée aux dix fiches et aux compteurs associés. Rendu hébergé toujours non attesté faute de session ERP connectée.

### Suite centrée sur RH
1. Lectures RH fiables et messages de panne ; contrôles des dates, employés actifs et références manager côté service.
2. Cycle complet des congés, reprises et permissions, avec ces mêmes identifiants de simulation.
3. Préparation paie uniquement sur paramètres vérifiés : aucune règle fiscale/sociale inventée ni paiement réel.
4. Ne pas annoncer le module finalisé avant ces contrôles ; ne pas supprimer/réinitialiser le jeu sans autorisation explicite.

---

## 2 novembre 2026 — Stocks, CRM et effectif RH (KPI-05)

### Réalisé
- Base `81fabbf1029d02acfbb363ebd27856904bfabe97`, historique et lot migrations préservés.
- Stocks : coûts requis pour les quantités positives ; coût/seuil/quantité invalide ou négatif = indisponibilité, jamais remplacement silencieux par zéro. Une quantité nulle reste valorisée à zéro sans inventer de coût. Seuils contrôlés par jointure conservant les lignes de stock ; référence absente ou ambiguë détectée. Même contrôle de seuils en Direction.
- Péremption : les lots déjà périmés et ceux expirant aujourd’hui restent visibles, quantité restante utilisée exclusivement. Lots détenus sans date signalés « risque non évalué » ; suppression du message global « Aucun risque ». Une date renseignée mais invalide bloque le calcul.
- CRM : les statuts réellement écrits par le formulaire (Nouveau, Contacté, En Négociation, Gagné, Perdu) sont reconnus, ainsi que les codes historiques du Dashboard. Probabilités hors 0–100 et valeurs invalides refusées. Une seule lecture du pipeline pour agrégats globaux et période.
- Le filtre CRM porte sur la date de création et le statut actuel : libellés explicités, « CA généré » remplacé par « valeur estimée des opportunités gagnées ». Pas de date de clôture inventée. Opportunités gagnées sans commercial conservées dans « Non attribué ».
- RH : utilisation du vrai champ `actif` (OUI/NON), au lieu de compter tous les employés faute de colonne `statut`. Services non renseignés visibles ; indicateur actif inconnu = indisponibilité.
- Guide intégré/Markdown actualisés ; repères `SOF-ERP-20261102-KPI-05` et `SOF-ERP-20261102-GUIDE-07`.

### Preuves
- **2 300 tests locaux réussis**, dont 29 nouveaux cas : statuts du formulaire/anciens codes, coût manquant, seuil inconnu, bornes de péremption, employé inactif, service manquant. Un avertissement gotrue préexistant.
- AppTest réel non vide Stocks/CRM/RH : effectif actif, pipeline pondéré et avertissement de date absente conformes aux données fictives locales ; aucune exception. Tests de panne/jeu vide existants réussis.
- Compilation et `git diff --check` réussis. Aucune donnée de production utilisée comme fixture.
- Commit `ab07bcac3d11a6430824df5bb16ec67b061c00ca` : [audit GitHub réussi](https://github.com/Verwolfy/erp-mortier/actions/runs/41452893530), [tests facturation et suite complète réussis](https://github.com/Verwolfy/erp-mortier/actions/runs/41452893360). Les 12 rubriques du guide rendent sans exception sous AppTest.
- Déploiement hébergé interne toujours non attesté faute de session connectée.
- Aucune transaction métier, migration, écriture Supabase, suppression ni modification de permissions. TEST non sollicité et conservé en pause.

### Limites et suite
1. Les seuils portent sur les lignes de stock présentes ; une référence sans ligne de stock n’est pas automatiquement assimilée à zéro. Une date de péremption absente n’est pas une preuve d’absence de péremption.
2. Vérifier les Actions et le repère KPI-05 dans une session autorisée.
3. Auditer le taux de rejet Production (retour anticipé sur période sans OF) puis les lectures historiques des modules métier, sans créer de transaction test réelle.
4. Poursuivre le rapprochement des migrations sur preuves, sans rejouer les candidats.

---

## 1 novembre 2026 — trésorerie indicative et retards Achats (KPI-04)

### Réalisé
- Reprise sur `237cc9a7cb0d4bad7df3341d12d8026b66459a43`, incluant le lot 13 migrations ; travaux concurrents conservés.
- Achats : suppression du retour anticipé qui ramenait tous les retards à zéro quand la période sélectionnée ne contenait aucune commande. Retards globaux sur EN_ATTENTE/PARTIELLEMENT_RECEPTIONNE, échéance strictement antérieure au jour courant ; réceptions complètes et annulations exclues. Date manquante ou statut inconnu = rubrique indisponible. Graphiques vides gérés sans jointure sur colonnes absentes.
- Finance/Direction : même calcul de trésorerie **indicative**, limité à Banque/Caisse : solde initial + encaissements VALIDE − décaissements VALIDE jusqu’au jour courant. Comptes tiers et règlements futurs exclus de ce solde ; aucun mouvement généré.
- Finance : flux et taux de lettrage restent filtrés par la période choisie, sur les règlements validés. Montants absents, allocations négatives/supérieures au total, dates invalides et comptes de règlement inconnus provoquent une indisponibilité. Les soldes restent globaux même si la période des flux est vide.
- Graphique identifié par ID + nom du compte pour distinguer les homonymes. Guide et légendes explicitent les limites : soldes initiaux non datés, autres écritures non prises en compte, pas de rapprochement bancaire ni de solde comptable historique.
- Repères : `SOF-ERP-20261101-KPI-04`, `SOF-ERP-20261101-GUIDE-06`.

### Preuves
- **2 271 tests locaux réussis**, dont 19 nouveaux cas ciblés ; un avertissement gotrue préexistant. Aucun accès serveur depuis ces tests.
- Streamlit AppTest : Dashboards vides et pannes isolées, 12 rubriques du guide sans exception. Compilation et `git diff --check` réussis.
- Références métier : création/réception des commandes dans SQL 004 ; comptes Banque/Caisse et flux validés dans SQL 006. Aucun barème ou traitement fiscal inventé.
- Commit `a88d3643642db4215bc82b23ff6bf5f2ccd2a450` : [audit GitHub réussi](https://github.com/Verwolfy/erp-mortier/actions/runs/41327161225) et [tests facturation/suite complète réussis](https://github.com/Verwolfy/erp-mortier/actions/runs/41327161202).
- AppTest supplémentaire avec jeu non vide fictif : trésorerie Direction et rendu Finance sans exception, solde attendu vérifié.
- Déploiement Streamlit interne non attesté : dernière observation sur l’écran de connexion.
- Aucune écriture Supabase, migration, suppression, transaction métier ou modification de permissions. TEST non sollicité, conservé en pause.

### Suite
1. Contrôler les Actions puis les repères dans une session ERP autorisée.
2. Auditer les valeurs de stock manquantes et les agrégats CRM/RH ; étendre les lectures contrôlées aux modules historiques.
3. Poursuivre le rapprochement des migrations sur preuves, sans réexécuter les candidats ni modifier les habilitations.

---

## 1 novembre 2026 — Lot 13 : dossier de rapprochement des migrations Supabase (sans mutation)

### Réalisé
- PR [#38](https://github.com/Verwolfy/erp-mortier/pull/38) fusionnée dans `main` au commit `2f35e243fc410e49bcd8ca4c99d278c871b1b73d`. Les deux CI de PR réussies : [audit complet](https://github.com/Verwolfy/erp-mortier/actions/runs/41326198104), [facturation](https://github.com/Verwolfy/erp-mortier/actions/runs/41326198126). Les CI du merge ont été déclenchées et sont à confirmer séparément.
- Nouveau `docs/migration_evidence_20261101.json` : 23 versions natives observées (21 ERP et 2 NextGen) et leurs sources locales **possibles** ; classement archives déclarées / candidats non vérifiés / brouillons thématiques / propositions non exécutées.
- Nouveau `scripts/auditer_preuves_migrations.py` : vérification hors ligne des fichiers candidats et calcul de leurs SHA-256 **locaux uniquement**, sans client réseau ni accès SQL ; rejet des chemins dangereux et des métadonnées invalides.
- Tests `tests/test_auditer_preuves_migrations.py` ; note d'exploitation `docs/LOT13_AUDIT_PREUVES_MIGRATIONS.md`.

### Supabase production, lecture seule
- `supabase_migrations.schema_migrations` : **23** versions ; `public.schema_migrations` : **0** entrée. Ne pas combler ce registre avec les empreintes de scripts seulement *candidats*.
- Conseil sécurité Supabase : **86 alertes INFO `rls_enabled_no_policy`**, aucune autre famille dans la réponse reçue. RLS activée et droits SELECT refusés aux rôles `anon`/`authenticated` sur `produits`, `erp_sku_fiscalite`, `site_produits`, `site_demandes`. Pas de changement de permission.
- Archives SQL du 27/10 historiquement déclarées appliquées, sans preuve de correspondance du SHA-256 aux instructions réellement transmises ; les versions 016–032 n'ont que des candidats documentaires, les deux SQL site sont des **propositions non exécutées**.
- **Aucune modification SQL**, aucune clé copiée, aucun script rejoué, aucune activation web ou collecte.

### Suite
1. Confirmer les CI du commit de fusion puis la version effectivement déployée sur Streamlit via un compte autorisé (vérification anonyme impossible depuis cette session réseau).
2. Pour chaque version native, demander une preuve indépendamment vérifiable du contenu SQL réellement exécuté / des objets ; ne jamais conclure sur une similitude de nom.
3. Sécuriser et réunir les pièces techniques, prix et dossiers fiscaux NextGen avant toute qualification, sans valeurs fictives.
4. Conserver le lancement Cloudflare et la collecte au statut NO-GO jusqu'aux validations d'accès et juridiques.

---

## 1 novembre 2026 — périodes de paie et décaissements OPEX (KPI-03)

### Correction réalisée
- Base `5778fbe8773b316156c8f843a51a54f1cf9dc839`, suites NextGen et KPI-02 conservées.
- Le P&L additionnait les fiches de paie de toutes les périodes : filtrage désormais par `mois` ET `annee`. Des fiches dans une sélection de mois partiels rendent la rubrique indisponible ; aucun prorata journalier n'est déduit de données mensuelles.
- Le montant reste explicitement un **net enregistré, tous statuts de paiement**, pas un coût employeur, une preuve de validation ni un paiement confirmé. Aucune règle fiscale, sociale ou de validation de paie ajoutée.
- OPEX : seuls les décaissements `VALIDE` classés via la catégorie fournisseur contenant OPEX sont retenus (convention existante). Brouillons/annulations exclus. La jointure ne masque plus un fournisseur absent ; catégorie vide, référence ambiguë, montant invalide/négatif et statut inconnu sont signalés comme indisponibles.
- Guide et cascade de coûts précisent que le solde mélange facturation et décaissements. Les limites des coûts historiques, avoirs, cotisations employeur et validation de paie restent ouvertes.
- Repères visibles : `SOF-ERP-20261101-KPI-03`, `SOF-ERP-20261101-GUIDE-05`.

### Preuves
- **2 237 tests locaux réussis**, dont 29 nouveaux cas : changement d'année, février bissextile, périodes partielles, montants absents, fournisseur inconnu/doublonné, paiements annulés, intégration au P&L. Un avertissement gotrue préexistant.
- Rendu Streamlit AppTest du Dashboard vide et des pannes de lecture réussi ; compilation et `git diff --check` réussis.
- Tests exclusivement locaux, aucun accès de test à Supabase. Aucune transaction métier, migration, suppression ou modification des droits. TEST non sollicité, reste en pause.
- Commit `6461fe7679c4406bf5ce76d05e8cba02c4fbf103` : [audit GitHub réussi](https://github.com/Verwolfy/erp-mortier/actions/runs/41326237528). [Workflow facturation](https://github.com/Verwolfy/erp-mortier/actions/runs/41326237661) marqué cancelled après une mise à jour concurrente de main, mais toutes ses étapes (socle fiscal, suite complète, compilation et post-traitements) sont success. Les relances suivantes ont aussi été annulées par des mises à jour concurrentes : ne pas présenter ces runs comme verts.
- AppTest supplémentaire : mois partiel = P&L indisponible sans bloquer RH ; mois complet = calcul attendu. Les 12 rubriques du guide rendent sans exception.
- Dernier constat hébergé : écran de connexion ; version interne non attestée.

### Prochaines actions
1. Contrôler les Actions et vérifier KPI-03 après authentification dans l'ERP.
2. Auditer les soldes par compte dans Finance (le graphique actuel ne montre que les soldes initiaux) et les retards Achats sur période vide.
3. Poursuivre l'inventaire des migrations en lecture seule ; aucune régularisation automatique sans preuve de correspondance.

---

## 1 novembre 2026 — indicateurs de facturation et créances (KPI-02)

### Réalisé
- Reprise sur `2fce4e1407fe97b872347b81f1c043421b827b4f` ; lots NextGen 10–12 et leur documentation conservés.
- Direction, Ventes et P&L : facturation brute des seules `FactureClient` au statut `VALIDE`. Brouillons/annulations exclus ; avoirs validés suivis séparément. Les libellés disent explicitement « facturation brute », sans prétendre calculer un CA net comptable.
- Balance âgée globale conservée quand la période de vente est vide. Paiements partiels déduits ; factures soldées exclues. Retards calculés en jours calendaires (bornes 30/31 et 60/61 testées).
- Statuts inconnus, montants invalides/non finis et échéances manquantes des créances ouvertes provoquent une indisponibilité, jamais un faux zéro. Règles documentaires fondées sur les RPC Ventes/Finance existantes, sans nouvelle règle fiscale.
- P&L : mêmes factures pour revenus et lignes de coûts ; coût manquant/ambigu et facture sans lignes refusés. Le solde est renommé « solde de gestion estimatif » et les limites sont affichées : coûts actuels non historiques, salaires non filtrés par période. OPEX et paie restent à auditer.
- Guide intégré et guide Markdown complétés ; correction de l'ancienne FAQ PARTIELLE : le lettrage conserve `VALIDE`, le solde distingue paiement partiel/complet.
- Repères : `SOF-ERP-20261101-KPI-02` et `SOF-ERP-20261101-GUIDE-04`.

### Preuves
- **2 208 tests locaux réussis**, dont 29 nouveaux cas de calcul/rendu ; un avertissement de dépréciation gotrue préexistant.
- Tests Streamlit AppTest réels en processus isolés : panne de lecture sans faux chiffre et jeu vide sans exception. Données fictives exclusivement locales ; aucun accès serveur pendant les tests.
- `pip check`, compilation des modules modifiés et `git diff --check` réussis.
- Commit publié : `9914b0dcf78da302ebe1f11f090b12c950ef46df`. Actions réussies : [tests facturation et suite ERP](https://github.com/Verwolfy/erp-mortier/actions/runs/41325741166), [audit de réconciliation et suite ERP](https://github.com/Verwolfy/erp-mortier/actions/runs/41325741288).
- Les 12 rubriques du guide rendent sans exception sous Streamlit AppTest. Nouvelle ouverture du site hébergé : écran de connexion ERP, déploiement des écrans internes non attesté.
- Aucune écriture Supabase, transaction métier, migration, suppression ou modification de permissions. Projet TEST non sollicité, conservé en pause.

### Suite
1. Vérifier les Actions du commit puis le repère KPI-02 dans une session ERP authentifiée.
2. Auditer séparément les périodes de paie, les OPEX, les avoirs/compensations et les coûts historiques avant toute interprétation comptable du P&L.
3. Étendre les lectures contrôlées aux modules historiques et poursuivre l'inventaire des migrations sans rejeu automatique.

---

## 1 novembre 2026 — Lot 12 : inventaire NextGen paginé sans faux complet

### Résultat
- **Défaut réel corrigé** : le diagnostic des SKU reposait sur une seule requête PostgREST `range(0,limite)` et pouvait accepter une réponse plafonnée par l'API comme inventaire complet.
- PR [#37](https://github.com/Verwolfy/erp-mortier/pull/37) fusionnée sur `main` : commit `6dfbf7005bb2f4196f9ccfe20950706a587eb6f6`.
- `modules/admin/nextgen_readiness_service.py` : pages ordonnées de 100 lignes demandées, `count=exact`, offsets progressifs sur les lignes effectivement reçues, comparaison des totaux entre pages, contrôle des doublons et limites des quatre tables, révérification `SECURITY_MANAGER` avant toute page.
- Clés SQL respectées : `pf_id`, `sku_id`, `mp_id` et, pour `erp_sku_fiscalite`, la clé **composée `sku_id, date_effet`**.
- `tests/test_nextgen_readiness.py` : nouvelles vérifications des plafonds API (142 SKU, pages limitées à 17), compte exact absent ou variable, page intermédiaire vide, dates fiscales distinctes, doublons, révocation de permission. Documentation `docs/LOT12_NEXTGEN_LECTURES_EXHAUSTIVES.md` et guide actualisés.
- GitHub CI vérifiées **sur la PR et sur `main` fusionné** : [audit complet réussi](https://github.com/Verwolfy/erp-mortier/actions/runs/41325282927), [tests lot C réussis](https://github.com/Verwolfy/erp-mortier/actions/runs/41325283076). Aucun échec sur ces deux runs.

### Lecture Supabase PRODUCTION
- Contrôles inoffensifs du 01/11/2026 : 50 produits actifs, 142 SKU actifs, 119 matières premières, zéro dossier `erp_sku_fiscalite` ; clés primaires vérifiées dans `pg_constraint`.
- Aucun SQL de modification, aucun RLS/GRANT, aucune création de données, aucun déploiement Cloudflare.
- Les volumes inférieurs aux limites du service ne garantissent pas la disponibilité du réseau ni un snapshot transactionnel intertables.

### Suite
1. Vérifier après authentification que l'ERP Streamlit hébergé utilise bien un commit contenant ce correctif ; sans accès à la session, la CI ne prouve pas le déploiement.
2. Recueillir les preuves réelles (tarifs, documents fiscaux, densités, compositions de kits) pour les SKU NextGen ; ne jamais convertir `NON_VERIFIE` en homologation automatique.
3. Continuer l'audit de correspondance des 23 migrations natives Supabase, sans rejeu ni modification des ACL.
4. Préproduction du site toujours NO-GO sans protection Cloudflare Access et validation juridique.

---

## 1 novembre 2026 — Lot 11 : export contrôlé du suivi NextGen et audit migrations

### Réalisé
- PR [#36](https://github.com/Verwolfy/erp-mortier/pull/36) fusionnée sur `main` par merge non destructif ; commit `81a0ebc68ebb220ed75b45635381d28919cfce68`.
- Ajout du générateur CSV `exporter_registre_nextgen_csv` et du bouton réservé au `SECURITY_MANAGER`. Le service revalide l'habilitation ; liste à cinq champs métier, deux colonnes de suivi sans preuve préremplie et statut `NON_VERIFIE`. Rejet des lignes invalides, des autorisations implicites et des formules de tableur.
- Tests NextGen étendus et `docs/LOT11_NEXTGEN_EXPORT_SUIVI.md` + `docs/guide_utilisateur.md` actualisés. Aucun CSV privé ni tarif n'a été committé.
- GitHub Actions **sur la branche PR** : [suite complète + réconciliation réussies](https://github.com/Verwolfy/erp-mortier/pull/36). Les deux vérifications du merge `81a0ebc` restent à contrôler séparément au moment de cette entrée.

### Audit Supabase en lecture seule
- PRODUCTION : 23 versions dans `supabase_migrations.schema_migrations` (**21 ERP + 2 site**), tandis que `public.schema_migrations` contient 0 ligne. L'historique SQL natif n'est pas vide.
- Racine `sql/` de l'ERP : 48 entrées dont scripts de préflight, rollback, brouillons et répertoires. `sql/supabase_applied/` contient des sources historiques ; il faut prouver correspondances de contenu et empreintes avant toute régularisation.
- Catalogue privé site : 50 produits ; vue publiable : zéro ; demandes : zéro. Qualification NextGen : 142 SKU actifs, 142 sans tarif et dossier fiscal, 7 kits, 48 liquides sans conversion, `PROOF-PU-SEAL` sans SKU.
- **Aucune DDL ou écriture de données**, aucune RLS/GRANT modifiée, aucun secret, aucune publication de produit ou collecte activée. Projet TEST inactif.

### Suite
1. Confirmer les CI du merge puis observer le commit réellement déployé dans Streamlit après connexion.
2. Qualifier les SKU sur pièces source dans le circuit interne ; le CSV ne donne aucun droit de fabriquer/facturer/publier.
3. Reconstituer le catalogue de migrations par preuve de contenu et comportement, sans rejouer les brouillons.
4. Site Cloudflare : aucune activation avant protection Access et revue juridique distinctes.

---

## 1 novembre 2026 — lectures fiables CRM/Dashboards et rendu graphique

### Problème corrigé
Les lectures historiques retournaient une liste vide sur panne Supabase et
pouvaient être tronquées par la limite de l'API. CRM affichait alors un registre
vide ; les Dashboards pouvaient calculer un zéro ou un agrégat partiel.

### Intervention
- Nouveau `core/strict_reads.py` : SELECT uniquement, tri par clé, pagination,
  total exact vérifié à chaque page, contrôle des doublons et des pages incomplètes.
  Une limite API inférieure aux 500 lignes demandées ne coupe plus la lecture.
  Borne de consultation par défaut : 10 000 lignes ; dépassement = indisponibilité,
  jamais un total partiel. Les filtres de dates sont conservés sur chaque page.
- Contrôle des permissions serveur à chaque page et projections privées inchangés.
  Aucun cache partagé, aucun élargissement de droits, aucune donnée serveur brute
  dans les messages d'erreur. La pagination ne garantit pas un snapshot atomique
  de toutes les tables : les modifications concurrentes à cardinalité constante
  restent une limite connue.
- CRM : pipeline, historique, clients et liste de types d'interactions utilisent
  les lectures contrôlées. La boîte NextGen ajoutée dans les commits intervenus
  depuis le 31/10 est préservée, avec ses drapeaux et restrictions.
- Dashboards : les neuf rubriques isolent les erreurs de lecture ; une rubrique
  indisponible ne coupe plus les suivantes. Les calculs métier ne sont pas changés.
  Repère visible CRM/Dashboards : `SOF-ERP-20261101-READ-01`.
- Guide complété sur indisponibilité, limites et pagination ; repère
  `SOF-ERP-20261101-GUIDE-03`.
- Installation neuve : panne de rendu reproduite avec PyArrow 26.0.0 et
  NumPy 1.26.4 imposé par pandas 2.2.0. `requirements.txt` fixe désormais
  PyArrow 25.0.1 ; import et conversion DataFrame → Arrow vérifiés.
  Aucun changement de version de pandas, Supabase ou NumPy dans le dépôt.

### Preuves
- Base de travail : `bed365faea612c773d134b3e20b422fef363b44d`, changements
  distants conservés. Aucun fichier du poste Windows modifié.
- **2 143 tests locaux réussis**, dont 36 nouveaux cas : 1 203 lignes avec une
  limite API de 200, erreur sur deuxième page, total variable/absent, clés
  dupliquées, permission retirée entre pages, projections privées et dates.
- Deux tests de rendu avec le vrai moteur Streamlit AppTest : panne Ventes =
  trois rubriques indisponibles sans faux CA à zéro ; RH/Stocks restent rendus.
  Pannes CRM = messages explicites, aucun faux succès ni registre vide annoncé.
  Aucun accès Supabase ou Sheets dans ces tests.
- `pip check`, compilation et `git diff --check` réussis. Python 3.12 local ;
  Python 3.11 de la CI reste à contrôler après publication.
- Lecture SQL production : pipeline 0, interactions 0, factures 1 avec une clé
  unique. PROD ACTIVE_HEALTHY ; TEST INACTIVE, non interrogé et non réactivé.
- Navigateur : l'ERP affiche son écran de connexion ; la session du 31/10 n'est
  plus disponible. Le nouveau code n'est pas encore attesté dans l'hébergement.

### Suite et limites
1. Vérifier les CI du commit puis le repère READ-01 dans une session ERP connectée.
2. Étendre progressivement ces lectures aux autres modules ; les fonctions
   historiques de db_service restent inchangées pour éviter une rupture globale.
3. Auditer les statuts de factures, les coûts manquants et les agrégats P&L :
   la fiabilité du transport ne constitue pas une validation comptable/fiscale.
4. Les lectures bornées peuvent refuser un référentiel >10 000 lignes ; prévoir
   des agrégats SQL autorisés ou des filtres supplémentaires si le volume l'exige.

**Aucune écriture métier, migration SQL, suppression ou modification de permissions.
TEST reste en pause.**

---

## 31 octobre 2026 — parcours hébergé après connexion sécurisée

Cette entrée complète l'audit ci-dessous : le blocage de connexion a été levé
pendant la même intervention. Compte affiché ADMIN, sans modification des droits.
Les identifiants ont été saisis via le formulaire sécurisé, sans exposition.

| Module | Consultation effectivement vérifiée |
|---|---|
| Administration | Écran Clients et tableau des 7 clients existants |
| Achats | Nouvelle Commande puis Historique & Suivi ; aucune commande/réception |
| Stocks | État des Stocks, onglet matières premières en vrac et tableau rendu |
| Production | Production et CQ ; aucun OF actif (SQL : 1 OF TERMINE) |
| Ventes | Brouillon affiché sans soumission, avertissement fiscal présent ; Suivi factures : 1 facture existante |
| Finance | Tableau de bord : aucun règlement ; navigation des onglets visible |
| RH | Registre des Employés : aucun employé ; onglets conditionnels affichés |
| CRM | Pipeline sans opportunité et Historique des échanges vide |
| Dashboards | Les 9 onglets ouverts : Direction, P&L, Ventes, Achats, Stocks, Production, CRM, RH et Finance |

- Aucune erreur applicative visible dans ce parcours. Il s'agit d'un contrôle
  de consultation ADMIN, pas d'un test exhaustif des formulaires, des autres
  profils ni des transactions de bout en bout.
- Recoupement SQL en lecture seule : clients 7, factures 1, commandes achats 0,
  réceptions 0, employés 0, règlements 0, opportunités 0, interactions 0,
  OF 1 (TERMINE), lignes de stock MP 3.
- Le CA HT affiché dans Direction et Ventes correspond au montant de la facture
  consultée. Les autres calculs de marge, valorisation et fiscalité ne sont pas
  certifiés par ce constat.
- **Écart de déploiement :** le guide hébergé affiche encore les 9 anciennes
  rubriques et le texte « Sauvegarde automatique », sans repère
  SOF-ERP-20261031-GUIDE-02. Le nouveau guide n'est donc pas attesté dans cette
  session. La page Ventes affiche SOF-ERP-20261030-EXO-HIST-02.
  Ne pas annoncer les corrections comme déployées sur Streamlit.
- Correctif publié sur main : `35ea5e16556efeaf5d7ee779b75efdceb9969a01`.
  **Deux CI completed/success** : audit
  https://github.com/Verwolfy/erp-mortier/actions/runs/41224305921
  et lot C https://github.com/Verwolfy/erp-mortier/actions/runs/41224305908.
- **Prochaine action :** vérifier la source/branche et la mise à jour du
  déploiement Streamlit, puis contrôler le nouveau repère ; traiter ensuite
  les lectures historiques non paginées et les erreurs converties en listes
  vides avec tests de non-régression. TEST reste en pause.
- Aucun bouton de validation métier utilisé ; aucune écriture SQL ou changement
  de permissions. Les opérations normales d'authentification restent distinctes
  des transactions métier interdites pour les tests.

---

## 31 octobre 2026 — audit autonome, aide et activité Dashboards

**Consigne prioritaire : TEST doit rester en pause et ne doit pas être supprimé.**
Cette instruction remplace toutes les anciennes propositions de suppression ou
réactivation de TEST présentes dans l'historique ci-dessous.

### Actions réalisées
- Lecture initiale de ce journal sur `main` (`b199f7507f66ef95b108838b0360bbd134c88c5a`).
- Application `https://nextgent-erp.streamlit.app/` ouverte : écran Connexion ERP
  rendu, champs login/mot de passe et bouton Se connecter. Aucune session connectée.
  Les neuf écrans internes **ne sont pas validés sur l'hébergement** ; connexion
  utilisateur nécessaire, sans récupération de secrets en base ni contournement.
- Correction des 12 filtres de dates et du curseur de péremption Dashboards :
  signal d'activité envoyé au contrôleur existant. Aucun renouvellement direct
  de `last_activity`, aucune modification des droits ou de la durée de session.
- Guide & Aide réécrit à partir des écrans du dépôt : 12 rubriques, ajout RH,
  Dashboards et incidents/reprise ; correction du parcours Ventes, de Finance,
  des entrées de stocks (positives, MP/emballages) et de la confusion entre
  enregistrement et sauvegarde. Repère `SOF-ERP-20261031-GUIDE-02`.

### Preuves et limites
- Suite locale avant correctif Dashboards : **2 074 tests réussis** ; test ajouté
  couvrant les 13 filtres. **Suite finale : 2 075 tests réussis**, compilation et
  `git diff --check` réussis. Navigation locale Streamlit AppTest des **12 rubriques**
  du guide : aucune exception. Ce test local ne prouve pas le déploiement hébergé.
- CI de départ : audit `41223175642` et lot C `41223175689`, tous deux success.
- Supabase : PROD `wenydirqtmkywbxbxfal` ACTIVE_HEALTHY ; TEST
  `ffuhbmcfyexsbjwhryvj` INACTIVE. Aucune requête adressée à la base TEST.
- Schéma PROD : **88 tables public, 88 avec RLS active**. Les colonnes déclarées
  pour **54 tables de SCHEMA_CONFIG** existent toutes. Cela ne valide pas les
  types, les projections de tous les appels ni les droits de chaque utilisateur.
- Historique Supabase : **21 migrations enregistrées**, dont 031 et 032.
  Trigger `erp_factures_garde_exonerations` présent et actif (`tgenabled=O`).
  La numérotation historique Supabase 012–018 ne correspond pas nécessairement
  aux fichiers SQL du même numéro : ne pas rejouer sur la seule base du numéro.
- Conseiller sécurité : 84 avis INFO RLS sans politique ; aucun WARN/ERROR remonté.
  Ces tables privées ne doivent pas recevoir de politiques permissives pour
  effacer l'avis. Voir https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy
- Performance : 15 clés étrangères sans index couvrant et 8 index non utilisés
  signalés INFO. Aucune suppression d'index ni DDL automatique. Voir
  https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys
- Logs : inventaire sur la fenêtre par défaut de 24 h (232 edge, 13 postgres,
  1 pgbouncer). Les champs level/status_code interrogés sont vides : **aucune
  conclusion d'absence d'erreurs** ne peut être tirée de cet inventaire.

### Anomalies et travaux restant ouverts
1. Tester Administration, Achats, Stocks, Production, Ventes, Finance, RH, CRM,
   Dashboards avec une session utilisateur autorisée, en consultation uniquement.
2. `core/db_service.fetch_data`, `fetch_data_filtered` et
   `fetch_data_by_date_range` renvoient `[]` sur erreur et ne paginent pas.
   Les Dashboards/CRM utilisent encore ces chemins : risque de faux zéros ou
   d'agrégats tronqués. Préparer une migration ciblée vers lectures strictes,
   avec tests de panne, volumétrie et affichage indisponible avant généralisation.
3. Les KPI Direction incluent des brouillons dans les impayés et n'excluent pas
   explicitement tous les statuts non comptabilisés du CA : définir et tester
   les statuts métier admissibles avant correction du calcul.
4. Homologation TVA/exonérations, SCF et paie encore incomplète ; aucune donnée,
   pièce justificative, classification ou habilitation fiscale inventée.
5. Contrôler la CI du nouveau commit puis le repère du guide en ligne.

**Aucune transaction métier, migration, suppression, modification de permissions
ou de contrôles de sécurité exécutée.**

---

## 31 octobre 2026 — qualification documentaire des SKU, sans taux fictifs

- **Contrôle PRODUCTION en lecture seule** : `public.sku_conditionnement` contient 7 SKU actifs (SKU-001 à SKU-007), `public.erp_sku_fiscalite` est vide (0 classification). Les formats et unités réels ont été transcrits dans `docs/QUALIFICATION_SKU_PRODUCTION_20261031.md`.
- Nouveau service privé `modules/admin/qualification_sku_service.py` : deux lectures Supabase, garde `require_security_manager()`, contrôle de pagination et d'intégrité des données, inventaire par SKU. Aucune qualification, taux ou validation attribué automatiquement.
- Onglet Administration `📋 Qualification TVA SKU` : affiche les références actives, le nombre de dossiers documentaires et permet d'exporter un registre Markdown lorsque le tableau fiscal est vide. Repère visuel `SOF-ERP-20261031-SKU-REVUE-01`. **L'hébergement Streamlit n'est toujours pas vérifié.**
- Les tests `tests/test_qualification_sku_service.py` couvrent refus d'accès, catalogue incohérent, panne réseau et absence d'activation fiscale ; ajoutés à la CI du lot C.
- **Aucune migration SQL ni écriture dans Supabase**, car le besoin est une revue du catalogue, pas une modification du droit fiscal. Les migrations 031/032 restent en production et la facturation 0 % non activée. Ne pas créer de pièces, taux ou validateurs fictifs.
- Exploitation : GitHub `main` uniquement et Supabase PRODUCTION `wenydirqtmkywbxbxfal` uniquement. L'ancienne base TEST est inactivée mais non supprimée physiquement.

---

## ⚠️ Politique opérationnelle prioritaire — 30 octobre 2026

**État vérifié :** `Verwolfy/erp-mortier` ne conserve que la branche `main` après suppression de **31 branches secondaires**. Le nettoyage GitHub a réussi via un workflow ponctuel, immédiatement retiré du dépôt après exécution.

**PRODUCTION unique :** Supabase `erp-mortier`, projet `wenydirqtmkywbxbxfal`, reste actif. L'ancien projet `erp-mortier-test`, `ffuhbmcfyexsbjwhryvj`, a été **mis en pause et constaté INACTIVE**, mais **n'est pas encore supprimé définitivement** : l'outil Supabase connecté ne dispose pas de la commande de suppression de projet. Consigne remplacée le 31/10/2026 : conserver TEST en pause, sans suppression ni réactivation.

**Consignes pour les prochains tours :** travailler directement sur `main` et la BDD de production, sans nouvelle branche ni passage par la base de test. Vérifier les CI, le SQL, l'identité du projet et les permissions avant et après chaque opération. Ne pas inventer de justificatifs fiscaux ni activer les transactions 0 % sans homologation. La documentation détaillée est `docs/EXPLOITATION_UNIQUE_MAIN_PRODUCTION.md`.

---

## 30 octobre 2026 — migration 031 appliquée directement sur PRODUCTION (état actuel, prioritaire)

**Décision de l'exploitant :** pour les prochaines migrations sûres, travailler directement sur les scripts GitHub `main` et sur **Supabase PRODUCTION** (`wenydirqtmkywbxbxfal`), sans faire de la base TEST une étape obligatoire. Appliquer les contrôles de prévol, CI, permissions et validation post-déploiement directement sur PRODUCTION, sans données d'essai fictives ni contournement des gardes de sécurité. Demander une validation préalable uniquement pour les opérations critiques/destructrices. L'exploitant ne demande pas de sauvegarde PostgreSQL.

**Migration 031 effectivement installée :** `sql/031_precontrole_exoneration_vente.sql`, historique Supabase PROD `20261030155229 / erp_031_precontrole_exoneration_vente`. Le refus antérieur sur TEST était un état historique, **pas** l'état actuel de PRODUCTION.

Vérifications en lecture seule sur PRODUCTION :
- Fonction `public.erp_exoneration_tva_precontrole_vente(text,text[],date)` **présente**.
- `has_function_privilege` : `anon=false`, `authenticated=false`, `service_role=true` pour EXECUTE.
- Client actif `CLI-0007`, SKU actif `SKU-001` : renvoie `statut=AUCUN_DOSSIER`, `motif=AUCUNE_PREUVE_ENREGISTREE`, `autorise_facturation=false`. Les identifiants sont uniquement une lecture de référentiels existants, sans modification.
- Entrée comportant un SKU dupliqué : refus SQL attendu (`22023`), sans écriture.
- Registre : **0 attestation**, **0 validateur fiscal actif**. Migration 031 ne délivre aucune exonération, ne modifie ni `erp_sale_transaction` ni le calcul de TVA transactionnel. Elle sert seulement à la vérification préalable.
- Conseiller Supabase sécurité : uniquement avis `rls_enabled_no_policy` INFO (84 éléments préexistants/privés), aucune alerte nouvelle propre à la fonction 031 remontée. Vérifier la configuration RLS à chaque modification ultérieure.

**Statut** : code `main` et migration SQL PRODUCTION alignés. **Aucun déploiement hébergé Streamlit vérifié.** La fonction 031 n'est pas encore raccordée à la transaction fiscale réelle ni une permission d'émettre à 0 %. Règle métier inchangée : ventes à 19 % ou 0 % seulement si exonération client validée, jamais 9 % pour ce business.

---

# ERP Mortier — ETAT D'AVANCEMENT (28 octobre 2026)

## Phase en cours
**Phase 0 et réconciliation — audit complémentaire, sans migration.**
Ce fichier reprend les contrôles factuels. Ne pas annoncer la réconciliation terminée.

## GitHub
- Branche principale observée : `main` à `ec98ad5792c981e80b3956fa7cd0a2de905d03a7`.
- Inventaire : 10 branches distantes, 0 PR ouverte avant la branche d'audit.
- `correctif-db-service`, `preparation-sync-bdd-20261027` et sept autres branches historiques : aucun contenu manquant de `main` dans les fichiers comparés ; `feat/reglementation-lot-c-socle-20261028` possède un commit divergent, mais le fichier SQL 012 a le même blob SHA sur les deux branches.
- **Non vérifié** : états du poste Windows, `git status`, `git stash list`, commits locaux non poussés, tags et branche de déploiement Streamlit.
- Les changements locaux historiques connus (`README.md`, `modules/help/views.py`, `scripts/sauvegarder_google_sheets.py`) doivent être préservés ; ne pas appliquer un `git reset` ni une fusion locale non revue.

## Supabase
- TEST `ffuhbmcfyexsbjwhryvj`, PRODUCTION `wenydirqtmkywbxbxfal`.
- Les 2 projets contiennent 81 relations public (tables/vues), 549 colonnes, 178 contraintes, 95 index, 23 fonctions, 6 triggers, 4 politiques, 5 extensions. Empreintes de ces catégories identiques, sauf les permissions des relations.
- **66 différences de droits ACL** entre TEST et PRODUCTION. Ne pas uniformiser sans une décision explicite sur chaque famille de permissions.
- La table `public.schema_migrations` contient **0 ligne** dans chaque projet. Historique interne Supabase : 4 migrations sur TEST et 8 sur PRODUCTION, dont les quatre migrations historiques absentes de l'historique TEST.
- Comptages : 7 clients, 1 facture, 0 employé sur chaque projet ; impossible d'affirmer qu'il n'y a aucune donnée réelle.
- Les migrations additives 016 à 019 ont déjà été enregistrées dans les deux bases ; ne pas les rejouer à l'aveugle.
- Les paramètres réglementaires et règles sont toujours à 0 ; aucune activation de calcul fiscal n'est possible sans valeur juridiquement validée.

## Audit du code
- Les taux fiscaux sont encore codés dans `modules/ventes/service.py` et l'historique `sql/005_atomic_sales.sql` : `TAUX_TVA`, `TAUX_TIMBRE`, `MAX_TIMBRE`, calculs littéraux.
- `sql/013_facturation_parametree.sql` est une **proposition non appliquée** ; l'activer sans données validées bloquerait la facturation.
- Nouveau contrôle : `scripts/auditer_parametres_reglementaires.py` et tests de détection. `--strict` retourne un code d'échec sur les écarts. Scanner volontairement incomplet (à élargir au référentiel total), jamais une certification fiscale.

## Points d'arrêt (non levés)
1. Décision du 28/10/2026 : l'utilisateur ne souhaite pas de sauvegarde PostgreSQL. Cette étape est facultative et ne doit pas être proposée comme prérequis ; aucune sauvegarde ne sera lancée automatiquement.
2. Changement de RLS/GRANT/permissions non autorisé au cas par cas, avec 66 écarts. Ne pas répliquer automatiquement les permissions PRODUCTION plus larges vers TEST.
3. Chargement de taux, seuils, barèmes, échéances non autorisé avant vérification primaire et validation.
4. Synchronisation locale Git, revue de tous les secrets de l'historique, rejouabilité complète sur une base vierge, tests de bout en bout sur `main`/PRODUCTION non démontrés.
5. L'ensemble des lots C-H, y compris les déclarations fiscales officielles et le Guide & Aide complet, reste partiellement développé.

## Décision et prochaine action
**CONTINUER** les tests, diagnostics, guides et corrections de code sans écriture métier risquée.
**ARRÊT POUR VALIDATION** avant toute migration supplémentaire en base, toute homogénéisation des droits, et toute activation des calculs réglementaires.

La validation par un expert-comptable algérien est nécessaire avant toute production réglementaire.


## Lot Finance / Quittances — branche de travail

Nouveau moteur pur `core/quittances_rapprochement.py` : rapprochement des
encaissements, lettrages et factures, y compris paiements partiels et un
règlement affecté à plusieurs documents. L'interface Finance charge une
synthèse non fiscale seulement à la demande, avec contrôle des droits.
Tests de refus si le registre est incomplet ou incohérent.

Aucun reçu fiscal officiel et aucune écriture SQL ne sont émis par ce
module. Les 6 taux fiscaux fixes détectés par l'audit ne sont pas encore
remplacés : maintien du circuit actuel pour éviter une rupture de facturation.

---

## Point d'exécution du 29 octobre 2026 — PR 15, 16 et 17

**Branche principale GitHub fusionnée : `d3a083d688d79fde15740b093f564f78cf739f46`.**
Tous les workflows de la PR 17 sont verts, **1 547 tests ERP réussis**.
Aucune migration ou écriture Supabase effectuée pendant ces trois PR.

### Réalisé

1. **PR #15 — correctif Finance** : enregistrement de
   `erp_recus_internes` dans `core.db_service.SCHEMA_CONFIG` ; lecture
   autorisée aux profils Finance habilités, sans `operation_id` exposé
   dans la projection et sans insertion/mise à jour hybride.
2. **PR #16 — pré-audit Finance → SCF** : contrôle en lecture seule des
   écritures associées aux règlements `REGF-` : présence de deux lignes,
   débits/crédits équilibrés, types de comptes, dates, sommes exactes,
   écritures orphelines ou anciennes. Les règlements historiques non RPC
   sont exclus de la certification et dénombrés.
3. **PR #17 — calcul fiscal dormant** : interdiction d'appliquer l'ancien
   timbre de facture à 1 % plafonné à 2 500 DA dans le simulateur
   `core/fiscalite_facturation.py`. Rejet avant lecture réglementaire.
   **Le circuit de facturation effectif reste inchangé** et conserve
   encore les calculs historiques.

### État réel des registres Supabase, constaté le 29 octobre

Sur TEST et PRODUCTION : **zéro** plan de comptes SCF, exercice SCF,
journal SCF, règle réglementaire, paramètre réglementaire, règlement et
accusé d'encaissement. Les nouvelles tables sont installées, mais ne
contiennent aucune configuration métier permettant un usage réglementaire.

### Priorités restantes — selon la décision technique recommandée

| Priorité | Chantier | Condition pour terminer |
|---|---|---|
| P1 | Remplacement de la facturation et du timbre historique | Classifier chaque SKU (normal, réduit, exonéré), régime fiscal de l'entreprise, faits générateurs, avoirs, règlement réel et règles datées ; tester RPC de vente en transaction sur TEST |
| P1 | Comptabilité SCF réelle | Valider et charger un plan de comptes adapté, journaux, exercice, schémas d'écritures, idempotence de chaque source ; importer uniquement après contrôles |
| P1 | Paie et déclarations IRG/CNAS | Barèmes et assiettes officiels, cas salariés, preuves datées, tests de retenues et déclarations ; revue réglementaire |
| P2 | Test bout en bout transversal | Ventes → facture → règlement → accusé → écriture → SCF, achats → stock, paie → SCF, rapprochements des avoirs et annulations |
| P2 | Permissions TEST vs PRODUCTION | 66 écarts ACL sur tables historiques ; garder la restriction de TEST tant qu'un besoin concret ne démontre pas une permission manquante |
| P2 | Déploiement Streamlit | Branche réellement déployée et commit exécuté inconnus : la fusion GitHub ne garantit pas la mise à jour de l'application |
| P3 | Guide & Aide | Compléter la documentation des traitements officiels réellement activés et des procédures d'incident |

**Décision de sécurité conservée :** la sauvegarde PostgreSQL est facultative
à la demande du propriétaire ; aucun `pg_dump` automatique.

**Limite majeure :** ne pas interpréter les 1 547 tests comme une conformité
fiscale algérienne complète. La DGI publie des taux généraux de TVA de 19 %
et 9 %, mais l'application de ces taux dépend du régime fiscal et de la
classification des opérations. Le Code du timbre consolidé 2026 est publié,
mais le parcours fiscal réel d'encaissement et de quittance n'est pas activé.

Sources :
- https://www.mfdgi.gov.dz/fr/professionnels/services-pro/regime-reel/la-taxe-sur-la-valeur-ajoutee
- https://www.mfdgi.gov.dz/fr/a-propos/actu-fr/codes-fiscaux-fr
- https://www.mf.gov.dz/images/pdf/loidefinance/Loi_de_finance_2025_FR.pdf

**Prochaine étape réalisable sans hypothèse fiscale :** poursuivre les
interfaces de configuration et l'audit des taux/écritures en lecture seule.
Les paramètres métier et les homologations ne peuvent pas être inventés
pour accélérer la mise en production.


## Référentiels officiels 2026 — migration 021 installée

En date du 29 octobre 2026, le lot 021 est présent sur TEST et
PRODUCTION : deux taux de référence TVA DGI (19 % normal, 9 % réduit),
une règle G50 du régime réel et 25 comptes issus de la nomenclature SCF.
**0 compte actif ou mouvementable**, 0 exercice et 0 journal : aucun
mouvement SCF n'est initié automatiquement. Le code TVA universelle
`TVA_VENTE_TAUX` reste inexistant ; la facturation active n'est pas modifiée.

Dossier des sources, limites et preuves :
`docs/REFERENTIELS_OFFICIELS_2026.md`.
La classification des SKU, le régime fiscal effectif de l'entreprise,
les règles de timbre, les barèmes IRG/CNAS et les imputations SCF
demeurent à qualifier : **aucune valeur métier fictive** n'est utilisée.


---

## Actualisation vérifiée — 29 octobre 2026 (reprise autonome)

### Résultat de l'action précédente
- Dossier de reprise publié sur `main` : `docs/SOFIANE_ERP_DOSSIER_PROJET_2026-10-29.md`, commit `e07eeb501ea9894a97c64464c442e6f4d9a39b2f` ; contenu relu après publication.
- Dernier correctif RH constaté avant cette publication : `0ffe8c078d879222b6b12860adb675c204eace54`, dont le message revendique **1 720 tests**. Aucune exécution de pytest indépendante pendant cette reprise.
- Aucune PR ouverte au moment de l'interrogation GitHub.

### Contrôles SQL exécutés en lecture seule
Pour PRODUCTION `wenydirqtmkywbxbxfal` **et** TEST `ffuhbmcfyexsbjwhryvj`, requête `SELECT COUNT(*)` sur les cinq tables ci-dessous :

| Table | PRODUCTION | TEST |
|---|---:|---:|
| `public.parametres_reglementaires` | 5 | 5 |
| `public.regles_reglementaires` | 1 | 1 |
| `public.scf_plan_comptes` | 25 | 25 |
| `public.erp_sku_fiscalite` | 0 | 0 |
| `public.schema_migrations` | 0 | 0 |

Les historiques internes Supabase listent les migrations **016 à 024 sur les deux bases** ; la production liste aussi 012 à 015. La présence des tables et les comptages **ne démontrent pas** la validité juridique, les droits précis ni l'égalité exhaustive des schémas.

### Décisions de contrôle
- Aucune migration supplémentaire appliquée dans cette reprise.
- Aucune écriture réglementaire, RLS/GRANT, suppression ni sauvegarde PostgreSQL.
- Ne pas activer automatiquement la facturation fiscale, les écritures SCF ou la paie réglementaire sur les seuls nombres observés.
- Les anciennes affirmations d'absence de toutes les références fiscales ou SCF sont **historiques** et remplacées par les comptages ci-dessus ; les modules demeurent non certifiés.

### Prochaines étapes
1. Inventaire exhaustif des branches/commits et des migrations du dépôt, comparaison avec les historiques et schémas des deux bases.
2. Lire les 5 paramètres et la règle (code, statut, dates et provenance), sans en déduire un taux applicable par défaut.
3. Contrôler les ACL et politiques RLS sans les modifier.
4. Vérifier les tests CI ou exécuter pytest dans un environnement autorisé, puis contrôler le déploiement Streamlit effectivement servi.
5. Compléter les tests de bout en bout, l'administration des paramètres et les règles SCF/fiscales avec sources officielles et validation requise.

**État global : EN COURS.** Réconciliation et conformité réglementaire non démontrées.

### Vérification complémentaire des statuts du registre (29/10/2026)
La lecture SQL des cinq codes montre un état identique sur TEST et PRODUCTION : `TVA_TAUX_NORMAL` et `TVA_TAUX_REDUIT` sont `en_vigueur` depuis le 01/01/2026, sans date de fin ; `CNAS_REG_GENERAL_EMPLOYEUR_REF`, `CNAS_REG_GENERAL_SALARIE_REF` et `CNAS_REG_GENERAL_FONDS_OEUVRES_REF` sont `a_confirmer` sur la période 01/01/2026–31/12/2026. **Ne pas déclencher de calcul CNAS automatique sur ces trois références documentaires.** Le statut TVA seul ne prouve pas l'assujettissement d'une opération ou d'un SKU. Contrôle des sources, valeurs et fonctions de calcul encore nécessaire.


## Consolidation des branches — 29/10/2026
- Branche cible exclusivement : `main`.
- 31 branches secondaires comparées à `main` via GitHub compare_commits.
- 30 branches : `ahead_by=0` ; leur historique est inclus dans `main`.
- Exception : `feat/reglementation-lot-c-socle-20261028`, `ahead_by=1`. Son fichier divergent `sql/012_reglementation_registre.sql` a exactement le même blob SHA `bc742ac1d964347a55e02324ad34137434a848da` sur la branche et sur `main` : le contenu utile de ce fichier est déjà repris. Le commit en tant que tel n'est pas dans l'ascendance de `main`.
- Aucune suppression de branche GitHub ou de projet Supabase n'a été réalisée : les outils disponibles ne fournissent pas actuellement l'action de suppression. Ne pas présenter le nettoyage comme terminé.
- La base de TEST `ffuhbmcfyexsbjwhryvj` existe encore ; PRODUCTION `wenydirqtmkywbxbxfal` reste la cible de travail.
- La copie locale Windows `C:\LH\Perso\ERP_PYT\erp-mortier` n'est pas accessible depuis les connecteurs. Préserver les modifications non commitées avant synchronisation.
- Prochain objectif : nettoyage distant via un accès GitHub permettant de supprimer les références, fermeture de TEST via les contrôles Supabase, puis synchronisation locale contrôlée.


## Lot fiscalité — tests datés du 29 octobre 2026
- Ajout sur `main` de `tests/test_fiscalite_facturation_dates_2026.py`, commit `bdf12a50529c2913c5d07e7c70f77c98ced09214`.
- Couverture : changement de date d'effet, rétroactivité, arrondis Decimal, statuts non confirmés, chevauchement, absence, montants invalides, source absente et refus du timbre sur facture.
- Tests publiés, **non exécutés dans cette session**. Vérification de lecture du fichier GitHub réalisée. Les outils GitHub interrogés n'ont fourni aucun statut CI ou workflow PR pour ce commit. Ne pas conclure « tests verts ».
- Aucune migration SQL ni écriture de donnée métier effectuée. La facturation historique sur `main` n'est pas encore remplacée.


## Reprise technique — 29 octobre 2026
- Vérification de lecture du moteur fiscal et des nouveaux tests datés sur `main` : fichiers présents.
- Essai de récupération du dépôt depuis l'environnement Python : échec DNS `Could not resolve host: github.com`. Les tests du dépôt exact ne sont donc pas exécutés dans cet environnement.
- Aucun statut GitHub CI disponible lors du contrôle précédent pour le commit des tests `bdf12a5` ; aucune validation pytest annoncée.
- La modification des taux opérationnels ou le remplacement de la RPC fiscale reste conditionné à la qualification des SKU et à des tests de bout en bout.
- Dossier Markdown local de reprise actualisé avec cette limite. Aucune modification de la base principale.


## Vérification Python ciblée — 29 octobre 2026
- Deux fichiers récupérés par GitHub connecté : `core/fiscalite_facturation.py` (blob `001c45209ac34c3e898d1397ed0719a78389adeb`) et `tests/test_fiscalite_facturation_dates_2026.py` (blob `3afdefcb31cf2cd4e9929327edd10db123d55629`).
- Copies textuelles de ces fichiers exécutées dans un répertoire temporaire isolé, sans connexion SQL.
- Commande : `python -m pytest -q tests/test_fiscalite_facturation_dates_2026.py`.
- Sortie observée : `15 passed in 0.07s` ; **15 tests ciblés réussis**.
- Limite : ce contrôle ne certifie pas la suite complète ERP, le comportement de la RPC en production ni le déploiement Streamlit. Aucun changement de base effectué.
- Prochaine étape : sécuriser la transition du service historique de ventes (taux/timbre) en conservant la concordance RPC et la qualification juridique des SKU avant activation.


## CI fiscalité automatique sur main — 29 octobre 2026
- Workflow `.github/workflows/lot_c_tests.yml` étendu aux pushes sur `main` et au fichier `tests/test_fiscalite_facturation_dates_2026.py`.
- Commit de configuration : `9899d2fa4931c608df253020f7eed48a86999469`.
- GitHub Actions run https://github.com/Verwolfy/erp-mortier/actions/runs/40902978928 : **status completed, conclusion success** (consultation de l'API GitHub).
- Ce workflow inclut la suite complète `python -m pytest -q` dans son script. La conclusion `success` témoigne du succès du workflow, mais les nombres précis de tests ne sont pas extraits dans cette reprise.
- La publication du présent suivi peut déclencher une nouvelle exécution CI ; distinguer chaque run et son SHA.
- Aucune écriture Supabase ni activation fiscale dans cette étape.


## Tests fiscaux complémentaires — 29 octobre 2026
- Commit `46e80a89e9a00bd067ab96437228cd7f47713ed8` : 4 contrôles ajoutés aux tests fiscaux datés (unité incompatible, date illégale, montant booléen, variation du taux sans modification du code).
- Workflow déclenché sur `main` : https://github.com/Verwolfy/erp-mortier/actions/runs/40903575162. Statut observé durant cette étape : `in_progress`, conclusion non connue au moment de cette note.
- Le lot C précédent `a2f82368ab2a1a5d911182d3fe8cd8f1c7da9159` dispose d'un workflow `success` : https://github.com/Verwolfy/erp-mortier/actions/runs/40903121197.
- Aucune activation fiscale ni migration de la base principale ; l'ancien calcul de ventes reste présent en production et doit être remplacé seulement avec concordance SQL/Python et classification fiscale juridiquement validée.


## Validation CI confirmée — 29 octobre 2026
- Les exécutions du commit `46e80a89e9a00bd067ab96437228cd7f47713ed8` ont été **annulées** par la concurrence des workflows, et non déclarées réussies.
- Sur le commit suivant `baeeb3073868e435ded4381c3372fd0cbf15b9cc`, les workflows GitHub Actions `40903656833` et `40903656894` sont `completed / success`.
- Le job `tests` de l'exécution `40903656833` confirme deux étapes vertes : « Tests du socle fiscal » et « Tous les tests ERP (sans secrets et sans acces production) ».
- Preuve : https://github.com/Verwolfy/erp-mortier/actions/runs/40903656833 ; https://github.com/Verwolfy/erp-mortier/actions/runs/40903656894.
- Ce résultat valide la CI du code, pas la conformité juridique ni les fonctions SQL réellement déployées sur Supabase. Aucune migration appliquée à cette occasion.


## Concordance RPC en production — contrôle lecture seule du 29 octobre 2026
- Interrogation de `pg_proc` sur PRODUCTION `wenydirqtmkywbxbxfal` : une fonction `public.erp_sale_transaction(p_action text, p_operation_id text, p_payload jsonb)` existe.
- Aucune fonction `public.erp_facture_parametre` ni `public.get_param` trouvée sous ces noms dans le schéma `public` par cette requête.
- Conséquence : **le moteur fiscal SQL paramétrable n'est pas encore démontré installé**. Le fichier `sql/013_facturation_parametree.sql` reste un brouillon non appliqué. Ne pas remplacer le calcul Python isolément, car la RPC doit contrôler les mêmes règles et dates.
- Ce contrôle ne modifie ni données ni permissions.


## Contrôles fiscaux historiques — CI validée le 29 octobre 2026
- Commit `50d5560eec7eaea39d6adf80527d61f8b0339be2` : nouveau fichier `tests/test_facturation_ecart_historique.py` recensant explicitement les conventions fiscales historiques et vérifiant le projet SQL 013.
- Commit `883fb5b88b29b259610b9289aed3fd0c75677ee0` : test inclus dans le workflow lot C exécuté automatiquement sur `main`.
- Deux exécutions GitHub Actions sur ce SHA : `40906074056` et `40906074014` = `completed / success`.
- Les runs du commit précédent ont été annulés par concurrence, ils ne doivent pas être comptabilisés comme des échecs.
- Ce résultat CI **n'approuve pas juridiquement les taux historiques** et n'autorise pas l'activation de SQL 013 sans classification fiscale, tests SQL et concordance Python/SQL.


## Couverture TVA du catalogue — constat vérifié du 29 octobre 2026

- Production `wenydirqtmkywbxbxfal`, lecture seule : **7 SKU actifs** dans `public.sku_conditionnement` (`actif='OUI'`) et **0 classification** dans `public.erp_sku_fiscalite`.
- Le module `core/classification_fiscale.py` a été corrigé pour sélectionner la bonne version à date : une version future ou expirée ne bloque plus une version historique applicable ; des versions chevauchantes validées restent refusées. Commit `7478cbd5` et tests `89d81b17` ; assertion précisée en `d4514a76`.
- Nouveau module pur `core/audit_couverture_tva_sku.py` : détail par SKU préqualifié ou bloqué, sans requête ni mutation SQL et **sans jamais autoriser l'activation** de la facturation. Commits `0684caf1`, `da7e6472`, tests `f1ad31b9` ; workflow mis à jour par `c5f8542e`.
- CI GitHub Actions du SHA `c5f8542ed43742d39e46ef7e775c23f48d142297` : [40933174395](https://github.com/Verwolfy/erp-mortier/actions/runs/40933174395) et [40933174208](https://github.com/Verwolfy/erp-mortier/actions/runs/40933174208), **completed / success**. Le job du premier run confirme le succès des étapes « Tests du socle fiscal » et « Tous les tests ERP ».
- **Bloquant métier inchangé** : aucune affectation arbitraire de TVA aux 7 SKU. La RPC historique conserve des taux codés en dur ; le brouillon SQL 013 reste non activable. Les nouveaux modules sont des précontrôles, non un déploiement de conformité réglementaire.



## Registre opérationnel TVA des SKU — 29 octobre 2026

- Lecture seule Supabase PROD `wenydirqtmkywbxbxfal` : `public.sku_conditionnement` contient **7 SKU actifs** ; `public.erp_sku_fiscalite` reste à **0 classification**. La requête d'audit renvoie `QUALIFICATION_MANQUANTE` pour les 7 SKU.
- Générateur de registre de qualification **sans affectation automatique** : `core/registre_qualification_sku.py`, `scripts/generer_registre_qualification_sku.py`, tests `tests/test_registre_qualification_sku.py`. Commit CI `e0b66ea4b539d643487b4d3037995a2a3f888b7d` : deux workflows GitHub Actions `completed / success`.
- Nouveau script SQL de diagnostic **SELECT uniquement** `sql/audit_qualification_tva_sku_lecture_seule.sql`, commit `c7672f7f75700dfaf729fd4f83a6dea7cc8c019c`, exécuté en lecture seule sur production : 7 statuts `QUALIFICATION_MANQUANTE`. Deux workflows de ce commit : [40934496662](https://github.com/Verwolfy/erp-mortier/actions/runs/40934496662) et [40934496894](https://github.com/Verwolfy/erp-mortier/actions/runs/40934496894), `completed / success`.
- Le registre éditable des 7 SKU (identifiants, produits, formats et unités lus depuis la production, champs fiscaux vides) a été fourni en Markdown dans la conversation du projet ; il n'est pas enregistré dans le dépôt public.
- **Blocage maintenu :** les catégories TVA par SKU et le régime fiscal de l'entreprise doivent être validés sur preuves juridiques datées. Les règles de timbre et la concordance transactionnelle Python/SQL restent incomplètes ; ne pas activer la migration 013 ni inventer de taux.
- Aucun changement de schéma, de privilèges ou de données métier Supabase durant cette livraison.




## Migration 025 : attestations d'exonération TVA clients (29 octobre 2026)

- **Règle métier** : TVA normale **19 %** pour les ventes ; **0 %** uniquement en présence d'une attestation client applicable et documentée. Aucun taux réduit 9 % n'est proposé aux ventes. La règle métier est consignée dans `docs/REGLE_METIER_TVA_VENTES_19_OU_EXO_CLIENT.md`.
- Migration `sql/025_attestations_exoneration_client.sql` appliquée **sur TEST et sur PRODUCTION** via Supabase sous le nom `erp_025_attestations_exoneration_client`. Les deux historiques de migrations la confirment (TEST `20261029200111`, PROD `20261029200156`).
- Deux nouvelles tables vides en production : `public.erp_exonerations_tva_clients` et `public.erp_exonerations_tva_skus`. FKs vers `clients` et `sku_conditionnement`, contraintes de dates, de preuve et d'unicité ; aucune attribution d'attestation ou d'exonération.
- RLS activée pour les deux tables. Contrôle réel PROD : `anon` et `authenticated` sans droit SELECT ; `service_role` avec **SELECT uniquement**, sans INSERT/UPDATE/DELETE. Aucun accès de gestion UI ni aucune politique RLS permissive ne sont créés. L'avis Supabase `rls_enabled_no_policy` est intentionnel : les tables restent inaccessibles aux clients API ordinaires. Documentation : https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy
- Composant purement mémoire `core/lecture_exonerations_tva_clients.py` : reconstitue une attestation unique et sa portée SKU à partir de lignes lues par un futur service autorisé, refuse les doublons, certificats concurrents et statuts non validés. `core/exoneration_tva_client.py` conserve désormais les références du dossier et de la pièce interne dans les justificatifs de simulation.
- Tests ajoutés : `tests/test_exoneration_sql_025.py`, `tests/test_lecture_exonerations_tva_clients.py` ; intégrés au workflow `.github/workflows/lot_c_tests.yml`. Exécution SQL réelle et vérification ACL effectuées sur les deux projets, distinctes des tests CI.
- **Limites** : registres vides, 7 SKU actifs mais aucun dossier de classification TVA SKU ; aucune attestation client réelle validée ; pas d'interface administrative d'enregistrement ou validation ; pas de modification de `public.erp_sale_transaction` ; migration 013 toujours bloquée. Les pièces justificatives ne sont pas stockées : seule une référence interne est prévue. Ne pas activer la facturation à 0 % depuis la RPC historique.


## Migration 027 : circuit d'administration des exonérations — TEST et PRODUCTION (29 octobre 2026)

- La migration `sql/027_circuit_admin_exonerations.sql` est **appliquée sur Supabase TEST et PRODUCTION** ; migration enregistrée PROD sous `20261029202954 / erp_027_circuit_admin_exonerations`.
- Nouvelle RPC `public.erp_exoneration_tva_action` : `CREER_BROUILLON`, `VALIDER`, `REVOQUER`. L'opération reçoit un UUID de reprise et ne peut pas être rejouée avec un autre contenu. `SECURITY DEFINER` mais EXECUTE **révoqué** à `PUBLIC`, `anon`, `authenticated` ; uniquement le `service_role` serveur est autorisé. Le gestionnaire doit être vérifié dans `erp_security_authorities` + `users` actifs.
- Séparation des rôles : validation/révocation exigent **en plus** une présence active dans `erp_exonerations_tva_validateurs`, un validateur différent de `cree_par`, une vérification documentaire explicitement attestée et une référence d'avis. **Zéro validateur fiscal attribué en TEST ou en PROD : aucune validation n'est possible actuellement.** Ne pas peupler automatiquement cette table, l'identité du responsable fiscal et la preuve de son habilitation restent à établir.
- La table `erp_exonerations_tva_operations` journalise l'acteur métier, la requête, le type d'action et la référence du dossier ; aucune lecture ou écriture directe par les rôles API. Les tables `erp_exonerations_tva_operations` et `erp_exonerations_tva_validateurs` ont RLS activée et aucune politique permissive. Avis Info `rls_enabled_no_policy` attendu : https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy
- UI Administration : `modules/admin/views.py` expose, après contrôle `SECURITY_MANAGER`, un formulaire **de brouillon** de certificat ; il stocke l'UUID et le contenu de l'opération en session en cas de réponse réseau incertaine afin de permettre `Reprendre` avec la même opération. Aucune validation/révocation n'est activée dans l'interface.
- Service serveur : `modules/admin/exonerations_service.py` valide les champs et droits, appelle exclusivement l'action `CREER_BROUILLON` puis exige une réponse transactionnelle cohérente.
- TEST : transaction `BEGIN/ROLLBACK` avec création de brouillon fictif, rejeu idempotent, refus d'identité non autorisée et refus de validation sans valideur fiscal. **Aucune donnée fictive conservée.** Script réutilisable : `sql/027_smoke_test_rollback.sql`.
- PROD vérifiée par SELECT : 0 dossiers, 0 portées, 0 opérations, 0 validateurs ; exécution de RPC impossible pour `anon` et `authenticated`. Les 7 SKU actifs restent à qualifier ; la facturation SQL et la migration 013 demeurent inchangées et non homologuées.
- CI du commit `d1564eaf6fdb216a7d73145a088d840ca87226f8` : **deux workflows réussis** (`40949365562` et `40949365629`). Le déploiement Streamlit de cette version n'est toujours pas attesté ; Github `main` ne prouve pas la présence de l'écran hébergé.

**Suite recommandée :** identifier la vraie URL hébergée, valider les exigences juridiques réelles des exonérations, définir et habiliter le validateur fiscal séparé (action sensible), constituer les justificatifs de vrais clients, puis tester validation/révocation avec double contrôle avant d'ouvrir ce circuit dans l'interface. N'activer ni taux 0 % réel ni `erp_sale_transaction` tant que ces conditions ne sont pas réunies.


## Circuit de validation/révocation fiscale : test de bout en bout et migration 028 (29 octobre 2026)

- **TEST transactionnel contrôlé** sur Supabase `ffuhbmcfyexsbjwhryvj` : deux comptes actifs distincts ont simulé une préparation, validation et révocation d'attestation au moyen de la RPC 027. L'habilitation de manager et la désignation de contrôleur fiscal temporaires ont été ajoutées **à l'intérieur de `BEGIN ... ROLLBACK`**, avec des références documentaires explicitement fictives. Vérification après `ROLLBACK` : **0 attestation, 0 portée, 0 opération, 0 événement, 0 contrôleur fiscal**, et **1 manager initial** conservé. Aucun utilisateur réel n'a conservé de nouveaux droits.
- **Migration 028** : `sql/028_statut_habilitation_fiscale.sql` ajoute une RPC de lecture `erp_exoneration_tva_is_validator` qui exige à la fois compte actif, autorité `SECURITY_MANAGER` et habilitation fiscale active. `anon` et `authenticated` sans EXECUTE, `service_role` uniquement. Appliquée et contrôlée sur TEST d'abord. **Ne crée aucun validateur ni dossier**.
- **Service Administration** : `modules/admin/exonerations_service.py` exige une autorisation serveur fraîche avant toute validation/révocation, filtre les données de justification et vérifie la réponse de l'action SQL. Aucun droit de modification directe aux tables privées.
- **Interface Administration** : les actions `VALIDER` et `REVOQUER` ne sont visibles qu'après confirmation de la seconde habilitation fiscale ; elles présentent la référence du dossier, l'avis de vérification et la motivation. L'UUID d'opération est conservé dans la session pour une reprise idempotente après panne réseau. Le créateur de l'attestation ne peut pas valider son propre dossier (garde SQL).
- **Séparation juridique** : le métier n'autorise que 19 % normal ou 0 % sur attestation client validée. Aucun validateur fiscal n'est nommé automatiquement en production, aucun certificat fictif n'y est inséré, et la RPC de facturation historique est inchangée. La désignation réelle du contrôleur fiscal exige des preuves et une décision autorisée, non déductibles des rôles ERP.
- **Tests** : `tests/test_admin_exonerations_lecture.py` étendu (permissions et opérations), `tests/test_exoneration_sql_028.py` ajouté, workflow fiscal mis à jour.


## Migration 028 — contrôle fiscal double habilitation déployé en PRODUCTION (29 octobre 2026)

- Après validation des deux CI sur le commit `d2d99fccc4e389958ac39a628aace8f148156847` (runs `40951033928` et `40951033866` **completed/success**), `sql/028_statut_habilitation_fiscale.sql` a été appliquée sur **Supabase PRODUCTION** sous `erp_028_statut_habilitation_fiscale`, version `20261029204104`.
- Contrôle SQL production : `anon` **false**, `authenticated` **false**, `service_role` **true** pour EXECUTE de `erp_exoneration_tva_is_validator`. Toujours **0 validateur actif, 0 attestation, 0 portée, 0 opération et 0 événement**. Les 7 SKU restent actifs et 0 qualification fiscale est enregistrée.
- Tests sur TEST : cycle complet de préparation, double validation par second manager temporairement habilité, révocation, audit et rejouabilité idempotente ; **tout annulé par ROLLBACK**. Aucune habilitation ni donnée fictive persistante.
- Interface publiée sur `main` : `modules/admin/views.py`, onglet Administration → Exonérations TVA, affiche validation/révocation seulement si un second droit fiscal actif est confirmé par SQL ; l'écran exige vérification documentaire et justification, refuse la décision sur un dossier créé par le même utilisateur, et maintient l'UUID de reprise en cas de réponse réseau incertaine. Un repère visuel de version est affiché seulement aux managers autorisés : `SOF-ERP-20261029-EXO-028`.
- Cette interface n'est **pas confirmée déployée sur l'hébergement Streamlit**. Ne pas confondre GitHub `main`, succès CI et présence d'un écran dans l'application réellement consultée.
- **Aucune attribution automatique** d'habilitation fiscale : l'identité et la responsabilité du vrai valideur doivent être constatées avant de toucher au registre `erp_exonerations_tva_validateurs`. La facturation SQL historique reste à 19 % et ne traite pas encore le mécanisme client à 0 %.


## Migrations 029 et 030 — validation d'exonération renforcée et audit métier (29 octobre 2026)

- Migration `sql/029_recontrole_client_skus_validation.sql` appliquée sur **TEST et PRODUCTION** (`erp_029_recontrole_client_skus_validation`, PROD `20261029210253`). Au moment de `VALIDER`, la RPC `erp_exoneration_tva_action` refuse désormais un client devenu inactif ou une attestation dont au moins un SKU est devenu inactif. Les contrôles originels SECURITY_MANAGER, validateur fiscal distinct, impossibilité d'auto-validation et idempotence demeurent.
- Migration `sql/030_journal_acteur_metier_exoneration.sql` appliquée sur **TEST et PRODUCTION** (`erp_030_journal_acteur_metier_exoneration`, PROD `20261029210305`). Le journal privé `erp_exonerations_tva_evenements` ajoute `acteur_metier` et `operation_id` pour rattacher les actions au compte métier vérifié et à l'opération SQL, en plus de `acteur_sql`. Les contextes sont passés par paramètres locaux à la transaction. L'historique préalable, s'il existait, aurait conservé des valeurs métier nulles ; ici aucune ligne préexistante.
- Contrôles de TEST : transactions fictives `BEGIN/ROLLBACK` vérifiant le refus du client et du SKU désactivés, puis la validation, la révocation et trois événements liés au bon acteur et à la bonne opération. **0 donnée fictive conservée**.
- Contrôles de PRODUCTION par SELECT : deux colonnes d'audit présentes, journal RLS activé et inaccessible aux rôles navigateur et `service_role` en lecture directe ; exécution de l'action réservée au seul `service_role`, `anon` et `authenticated` interdits. **0 attestation, 0 portée, 0 validateur fiscal actif, 0 opération, 0 événement**.
- Code, scripts et tests : `sql/029_smoke_test_rollback.sql`, `sql/030_smoke_test_rollback.sql`, `tests/test_exoneration_sql_029.py`, `tests/test_exoneration_sql_030.py`. Les deux workflows GitHub de `d205502d85a8b4262383f0b818d6bd7d7f80c6b4`, runs `40954118969` et `40954118565`, sont **completed/success**.
- Protocole : `docs/CONTROLE_EXONERATION_VALIDATION_029_030.md`.
- **Limites maintenues** : aucun validateur fiscal réel n'a été attribué, 7 SKU actifs attendent leur classification documentée, aucun certificat d'exonération réel n'est enregistré. La RPC `erp_sale_transaction` reste historique et les contrôles de ce circuit ne l'homologuent pas. Déploiement Streamlit hébergé non confirmé.


## Précontrôle des exonérations à la vente — proposition 031 (30 octobre 2026)

- **Code publié, migration NON appliquée** : `sql/031_precontrole_exoneration_vente.sql` définit `public.erp_exoneration_tva_precontrole_vente(client_id, sku_ids, date_facture)`, exclusivement en lecture. Contrôles : client et SKU actifs, date non future, présence d'une attestation client unique et validée au plus tard à la date, attestation non révoquée, portée complète des SKU du panier. Statuts : `AUCUN_DOSSIER`, `A_BLOQUER`, `PRECONTROLE_OK`.
- **Aucun de ces statuts n'autorise une facture.** Le résultat contient toujours `autorise_facturation=false`. Une vérification atomique au sein de la future RPC transactionnelle reste obligatoire, ainsi qu'une homologation documentaire/juridique de l'exonération et de la TVA 19 % / 0 % par ligne.
- Le script prévoit une fonction `SECURITY DEFINER` avec privilège EXECUTE accordé au **seul** `service_role` (et révoqué à `PUBLIC`, `anon`, `authenticated`). Sa sécurité et son comportement doivent encore être confirmés sur TEST.
- Fichiers liés : `sql/031_smoke_test_rollback.sql` (essais fictifs uniquement sur TEST et intégralement annulés), `core/precontrole_exoneration_vente.py` (appel serveur fail-closed, non raccordé à l'UI ni à la RPC de vente), `tests/test_exoneration_sql_031.py`, `tests/test_precontrole_exoneration_vente.py`. Les tests sont ajoutés au workflow fiscal CI.
- **Blocage de déploiement** : l'appel d'application de migration 031 sur TEST a été **bloqué par les contrôles de sécurité de l'outil**. Vérification SQL en lecture seule : fonction `erp_exoneration_tva_precontrole_vente(text,text[],date)` absente de **TEST ET PRODUCTION** (`to_regprocedure(...) IS NULL`). Ne pas prétendre que la migration est appliquée, ne pas l'activer dans l'interface et ne pas entreprendre de contournement du contrôle. Les bases restent intactes.
- Prochaines actions : terminer les deux CI de `main`, faire revoir le déploiement SQL par le canal autorisé, confirmer sur TEST avec le smoke-test sous rollback, auditer les ACL, puis seulement envisager une migration en production. Préserver les dossiers vides et la facturation historique inchangée.


## Garde-fous de facturation historique avant migration 031 — 30 octobre 2026

- **Mission réalisée côté GitHub `main` uniquement** : `modules/ventes/views.py` relit les **dossiers client d'exonération** directement depuis `public.erp_exonerations_tva_clients` (table privée existante depuis migration 025). Un dossier `VALIDEE` ou `A_VALIDER` applicable aujourd'hui bloque le brouillon historique ; un dossier `REVOQUEE` ne donne aucune présomption d'exonération. Un résultat inconnu, une lecture réseau défaillante ou une liste incohérente bloque également le brouillon.
- Même vérification juste avant `valider_facture` et lors de **chaque reprise d'une validation** : le service relit le `client_id` depuis la facture réelle `public.factures`. Les anciennes factures au stade `BROUILLON` ne contournent pas le signalement d'un dossier fiscal ultérieur.
- Repère UI Ventes porté à `SOF-ERP-20261030-EXO-GARDE-01`. Cette présence **n'est pas vérifiée sur un Streamlit hébergé** : GitHub `main` + CI ne garantissent pas le déploiement.
- `core/precontrole_exoneration_vente.py` a été durci : appels RPC indisponibles/absents refusés proprement, nombres SKU booléens ou réponses non textuelles rejetés, preuves contradictoires rejetées, identifiants contrôlés. Aucune autorisation d'émettre une facture n'est renvoyée.
- Tests ajoutés dans `tests/test_precontrole_exoneration_vente.py` et `tests/test_ventes_views_security.py` : erreur réseau, dossier existant, client d'ancienne facture, reprise après apparition d'une exonération.
- **Limites importantes** : le filtrage Ventes est une prévention au niveau de l'interface uniquement, **non atomique** avec la facturation. Les appels directs à `public.erp_sale_transaction`, d'autres clients/API, ou un changement de statut concomitant doivent être sécurisés par la future RPC fiscale homologuée. Une attestation peut comporter des restrictions non encore modélisées. Ne pas prétendre que la facturation à 0 % est activée.
- **Migration 031 inchangée et toujours absente de TEST/PROD** : application SQL précédemment bloquée par contrôle de sécurité d'outil. Ce nouveau garde-fou utilise uniquement les tables 025 existantes et ne contourne pas cette interdiction. Aucune donnée fiscale ou permission BDD modifiée lors de cette livraison.


## Reprise du 30 octobre 2026 — garde fiscale sur tout historique client, y compris en reprise

- **Corrigé sur `main` :** `modules/ventes/views.py` ne limite plus le contrôle des attestations aux dossiers applicables à la date système. Toute trace de dossier d'exonération client (`A_VALIDER`, `VALIDEE` ou `REVOQUEE`) entraîne une revue fiscale avant de tenter la facturation historique à 19 %. Cette mesure volontairement conservatrice tient compte des factures d'origine/historiques et des pièces expirées ; elle peut retenir un client dont l'exonération a pris fin jusqu'à clarification documentaire.
- Le contrôle est répété dans `_execute_operation` **avant toute création de brouillon**, également lors d'une reprise après erreur réseau. La validation d'un brouillon existant est pareillement recontrôlée après lecture fraîche de `factures.client_id`. Si une exonération bloque l'opération, le statut demeure `uncertain` et l'`operation_id` d'origine est conservé : pas de nouveau brouillon ni perte d'identifiant après un éventuel COMMIT antérieur.
- Tests ajoutés : dossiers révoqués exigeant revue ; lecture sans filtre de date ; blocage avant création et lors de la reprise ; conservation d'UUID si nouveau dossier apparaît après timeout. Tests historiques de création/validation adaptés pour injecter un résultat de garde explicite.
- **Repère de l'interface Ventes : `SOF-ERP-20261030-EXO-HIST-02`**. La version hébergée de Streamlit n'a **pas** été identifiée ou vérifiée ; `main` n'est pas synonyme de déploiement effectif.
- **Aucune migration Supabase dans cette reprise.** La migration 031 est toujours absente de TEST/PRODUCTION et son application précédemment bloquée n'a pas été contournée. L'interface se base exclusivement sur la lecture de la table privée existante `erp_exonerations_tva_clients` via le serveur.
- **Limite majeure inchangée :** garde applicative non atomique ; la RPC SQL réelle `erp_sale_transaction` n'est pas raccordée aux attestations, et les appels directs ou concurrents ne sont pas couverts. La mise en production réelle d'un calcul à 0 % reste interdite sans homologation et contrôle transactionnel. Aucune attestation client ni personne habilitée ne doit être inventée.
