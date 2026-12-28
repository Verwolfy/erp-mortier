-- ERP-071 : six informations legales requises UNIQUEMENT sur INSERT nouveau tiers.
-- Les clients/fournisseurs historiques incomplets restent consultables et
-- modifiables ; aucune suppression ni inventaire d'identifiants inventes.
BEGIN;
SET LOCAL lock_timeout='2000ms';
SET LOCAL statement_timeout='12000ms';
CREATE OR REPLACE FUNCTION public.erp_tier_legal_insert_guard()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,public AS $body$
BEGIN
  IF NULLIF(btrim(NEW.nom),'') IS NULL OR
     NULLIF(btrim(NEW.adresse),'') IS NULL OR
     NULLIF(btrim(NEW.rc),'') IS NULL OR
     NULLIF(btrim(NEW.ai),'') IS NULL OR
     NULLIF(btrim(NEW.nif),'') IS NULL OR
     NULLIF(btrim(NEW.nis),'') IS NULL THEN
    RAISE EXCEPTION 'Création de tiers interdite : Raison Sociale, Adresse de Facturation, RC, AI, NIF et NIS obligatoires'
      USING ERRCODE='23514';
  END IF;
  RETURN NEW;
END $body$;
DROP TRIGGER IF EXISTS erp071_clients_legal_insert ON public.clients;
CREATE TRIGGER erp071_clients_legal_insert BEFORE INSERT ON public.clients
FOR EACH ROW EXECUTE FUNCTION public.erp_tier_legal_insert_guard();
DROP TRIGGER IF EXISTS erp071_fournisseurs_legal_insert ON public.fournisseurs;
CREATE TRIGGER erp071_fournisseurs_legal_insert BEFORE INSERT ON public.fournisseurs
FOR EACH ROW EXECUTE FUNCTION public.erp_tier_legal_insert_guard();
COMMIT;
