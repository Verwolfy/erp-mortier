-- ERP-067 : garde-fous CRM et RH confirms par recette E2E 2026-12-16.
-- Migration non destructive, sans changement des GRANT, roles, RLS ou donnees.
-- Preconditions: aucune probabilite hors plage, interaction orpheline,
-- ni conge aux dates invalides/inversees.
-- Appliquer seulement apres validation des tests de regression et des locks.
BEGIN;
SET LOCAL lock_timeout='1500ms';
SET LOCAL statement_timeout='12000ms';
DO $erp067$
BEGIN
 IF EXISTS(SELECT 1 FROM public.pipeline
            WHERE probabilite_pct IS NOT NULL AND
             (probabilite_pct<0 OR probabilite_pct>100)) THEN
  RAISE EXCEPTION 'ERP067: probas invalides preexistantes'; END IF;
 IF EXISTS(SELECT 1 FROM public.interactions i
            WHERE i.client_id IS NOT NULL AND
                  NOT EXISTS(SELECT 1 FROM public.clients c
                              WHERE c.client_id=i.client_id)) THEN
  RAISE EXCEPTION 'ERP067: interactions orphelines preexistantes'; END IF;
 IF EXISTS(SELECT 1 FROM public.demandes_conges
            WHERE date_debut IS NOT NULL AND date_fin IS NOT NULL
             AND (NOT pg_input_is_valid(date_debut,'date')
               OR NOT pg_input_is_valid(date_fin,'date')
               OR date_debut>date_fin)) THEN
  RAISE EXCEPTION 'ERP067: dates de conges invalides preexistantes'; END IF;
END $erp067$;
ALTER TABLE public.pipeline ADD CONSTRAINT erp067_pipeline_probability_range
 CHECK(probabilite_pct IS NULL OR probabilite_pct BETWEEN 0 AND 100);
ALTER TABLE public.interactions ADD CONSTRAINT erp067_interactions_client_fk
 FOREIGN KEY(client_id) REFERENCES public.clients(client_id)
 ON UPDATE NO ACTION ON DELETE RESTRICT;
-- Dates legacy stockees en TEXT : CASE force le controle de validite
-- AVANT tout transtypage en DATE pour eviter l'erreur de conversion.
ALTER TABLE public.demandes_conges ADD CONSTRAINT erp067_conges_dates_order
 CHECK(
 CASE WHEN date_debut IS NULL OR date_fin IS NULL THEN TRUE
      WHEN NOT pg_input_is_valid(date_debut,'date') OR
           NOT pg_input_is_valid(date_fin,'date') THEN FALSE
      ELSE date_debut::date <= date_fin::date END
 );
COMMIT;
