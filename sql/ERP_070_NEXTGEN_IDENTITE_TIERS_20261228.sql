-- ERP-070 - identité NEXTGEN et colonne AI des référentiels.
-- Non destructif : ne réécrit aucun tiers historique ni facture émise.
BEGIN;
SET LOCAL lock_timeout='2000ms';
SET LOCAL statement_timeout='12000ms';
ALTER TABLE public.clients ADD COLUMN IF NOT EXISTS ai text;
ALTER TABLE public.fournisseurs ADD COLUMN IF NOT EXISTS ai text;
INSERT INTO public.parametres(cle,valeur) VALUES
 ('NEXTGEN_RAISON_SOCIALE','SARL NEXT GENRATION BUILDING SOLUTIONS'),
 ('NEXTGEN_ADRESSE_FACTURATION','SIDI KHALED SECT 13GP 124 OUED EL BERDI, BOUIRA'),
 ('NEXTGEN_RC','10/00-0285651 B26'),
 ('NEXTGEN_AI','10050066536'),
 ('NEXTGEN_NIF','002610028565199'),
 ('NEXTGEN_NIS','002610010013277'),
 ('NEXTGEN_EMAIL_ENTREPRISE','contact@nextgen-buildingsolutions.com')
ON CONFLICT(cle) DO UPDATE SET valeur=excluded.valeur;
COMMIT;
