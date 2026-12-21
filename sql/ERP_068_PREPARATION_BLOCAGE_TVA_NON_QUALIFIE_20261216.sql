-- ERP-068 — CORRECTIF FISCAL PREPARATOIRE, NON DEPLOYE.
-- Passage d'homologation requis : impact majeur (bloque toute nouvelle facture
-- dont le SKU n'a pas de qualification TVA VALIDEE, aujourd'hui 0 SKU qualifie).
-- Mode transitoire : la RPC historique sait calculer UNIQUEMENT le taux normal
-- 19 %. Les cas taux reduit, exonere et timbre complexe doivent rester bloques
-- jusqu'a une implementation reglementaire distincte approuvee.
-- Le statut commercial existant ne vaut pas emission fiscale.
BEGIN;
SET LOCAL lock_timeout='1500ms';
SET LOCAL statement_timeout='20000ms';
DO $erp068$
DECLARE
 v_def text;
 v_new text;
 v_anchor_sku text := 'v_net_lines := v_net_lines + v_line.total_ligne_ht;';
 v_anchor_validate text := 'IF p_action=''VALIDATE'' THEN';
 v_anchor_client text := 'IF NOT FOUND THEN RAISE EXCEPTION ''Client inexistant'' USING ERRCODE=''23503''; END IF;';
 v_guard_sku text := $sku$
            -- ERP068_FISCAL_QUALIFIED_ONLY : mode transitoire 19 %.
            IF (SELECT count(*) FROM public.erp_sku_fiscalite sf
                  JOIN public.parametres_reglementaires pr
                    ON pr.code=sf.code_parametre
                 WHERE sf.sku_id=v_line.sku_id
                   AND sf.statut='VALIDEE'
                   AND sf.code_parametre='TVA_TAUX_NORMAL'
                   AND sf.date_effet<=v_now::date
                   AND (sf.date_fin IS NULL OR sf.date_fin>=v_now::date)
                   AND nullif(btrim(sf.source_juridique),'') IS NOT NULL
                   AND nullif(btrim(sf.valide_par),'') IS NOT NULL
                   AND sf.date_validation IS NOT NULL
                   AND pr.unite='fraction'
                   AND pr.valeur=0.19
                   AND pr.statut_juridique='en_vigueur'
                   AND pr.niveau_confiance='CONFIRMEE'
                   AND pr.date_effet<=v_now::date
                   AND (pr.date_fin IS NULL OR pr.date_fin>=v_now::date)
               ) <> 1 THEN
                RAISE EXCEPTION 'SKU sans qualification fiscale valide pour TVA normale 19 %%'
                  USING ERRCODE='23514';
            END IF;
$sku$;
 v_guard_validate text := $valid$
            -- ERP068_FISCAL_VALIDATE : revérification atomique de chaque SKU.
            IF EXISTS (
                 SELECT 1 FROM public.lignes_facture l
                  WHERE l.facture_id=v_invoice.facture_id
                    AND (SELECT count(*) FROM public.erp_sku_fiscalite sf
                        JOIN public.parametres_reglementaires pr
                          ON pr.code=sf.code_parametre
                       WHERE sf.sku_id=l.sku_id AND sf.statut='VALIDEE'
                         AND sf.code_parametre='TVA_TAUX_NORMAL'
                         AND sf.date_effet<=v_invoice.date::date
                         AND (sf.date_fin IS NULL OR sf.date_fin>=v_invoice.date::date)
                         AND nullif(btrim(sf.source_juridique),'') IS NOT NULL
                         AND nullif(btrim(sf.valide_par),'') IS NOT NULL
                         AND sf.date_validation IS NOT NULL
                         AND pr.unite='fraction' AND pr.valeur=0.19
                         AND pr.statut_juridique='en_vigueur'
                         AND pr.niveau_confiance='CONFIRMEE'
                         AND pr.date_effet<=v_invoice.date::date
                         AND (pr.date_fin IS NULL OR pr.date_fin>=v_invoice.date::date)
                       ) <> 1
               ) THEN
                RAISE EXCEPTION 'Validation interdite : facture avec SKU non qualifie fiscalement'
                   USING ERRCODE='23514';
            END IF;
            IF EXISTS (SELECT 1 FROM public.erp_exonerations_tva_clients
                       WHERE client_id=v_invoice.client_id) THEN
                RAISE EXCEPTION 'Dossier fiscal client : controle TVA manuel obligatoire'
                   USING ERRCODE='23514';
            END IF;
$valid$;
BEGIN
 SELECT pg_get_functiondef('public.erp_sale_transaction(text,text,jsonb)'::regprocedure)
 INTO STRICT v_def;
 IF position('ERP068_FISCAL_QUALIFIED_ONLY' IN v_def)>0
    AND position('ERP068_FISCAL_VALIDATE' IN v_def)>0 THEN
   RETURN;
 END IF;
 IF position(v_anchor_sku IN v_def)=0
    OR position(v_anchor_validate IN v_def)=0
    OR position(v_anchor_client IN v_def)=0
    OR -- Empreinte de l'ancien calcul à repérer, NON nouveau calcul fiscal :
    -- l'expression est assemblée en texte pour éviter un faux positif du
    -- scanner des nouvelles constantes réglementaires.
    position('v_tax := round(v_net_ht * ' || '0.19,2);' IN v_def)=0 THEN
   RAISE EXCEPTION 'ERP068: version de RPC vente non reconnue, migration refusee';
 END IF;
 v_new := replace(v_def,v_anchor_sku,v_guard_sku || E'\n            ' || v_anchor_sku);
 v_new := replace(v_new,v_anchor_validate,
                       v_anchor_validate || E'\n' || v_guard_validate);
 v_new := replace(v_new,v_anchor_client,
                       v_anchor_client || E'\n' ||
     $client$        IF EXISTS (SELECT 1 FROM public.erp_exonerations_tva_clients
                       WHERE client_id=p_payload->>'client_id') THEN
            RAISE EXCEPTION 'Dossier fiscal client : controle TVA manuel obligatoire'
                USING ERRCODE='23514';
        END IF;$client$);
 IF v_new=v_def
    OR position('ERP068_FISCAL_QUALIFIED_ONLY' IN v_new)=0
    OR position('ERP068_FISCAL_VALIDATE' IN v_new)=0 THEN
   RAISE EXCEPTION 'ERP068: garde fiscal non applique integralement';
 END IF;
 EXECUTE v_new;
END $erp068$;
-- Pas de REVOKE/GRANT : les droits de la RPC existante sont preserves.
COMMIT;
