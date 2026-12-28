"""ERP-073 : messages métier contrôlés, sans détails techniques ni données privées."""
from modules.documents.erp_print import OperationPrintError, IncompletePartyError
from modules.documents.internal_print import InternalPrintError
from modules.documents.runtime_provenance import DocumentRuntimeError
from modules.documents.legal_identity import REQUIRED_PARTY

_LABELS = {
    "AI": "AI — Article d'imposition",
    "RC": "RC — Registre du commerce",
    "NIF": "NIF — Numéro d'identification fiscale",
    "NIS": "NIS — Numéro d'identification statistique",
}
# Uniquement des messages constants contrôlés. Jamais str(exc) pour une erreur
# inconnue, SQL, réseau ou autorisation.
_REASONS = {
    "Montant invalide": ("Un montant enregistré est invalide.", "Vérifiez les montants de la pièce avec le service concerné."),
    "Date du document absente": ("La date du document est manquante.", "Complétez la date dans le dossier d'origine."),
    "Date du document invalide": ("La date du document est invalide.", "Vérifiez la date dans le dossier d'origine."),
    "Dossier absent ou ambigu": ("La référence est introuvable ou non unique.", "Vérifiez la référence et vos droits de consultation."),
    "Référence de dossier incohérente": ("La référence du dossier est incohérente.", "Signalez le dossier à l'administrateur ERP."),
    "Lignes absentes ou incohérentes": ("Les lignes du document sont absentes ou incohérentes.", "Vérifiez les lignes dans le dossier d'origine."),
    "Lignes d'opération invalides": ("Les lignes du document sont invalides.", "Vérifiez les articles, quantités et références du dossier."),
    "Client non rattaché": ("Aucun client n'est rattaché au document.", "Vérifiez le client dans le dossier d'origine."),
    "Client de devis non rattaché": ("Aucun client n'est rattaché au devis.", "Vérifiez le client dans le dossier d'origine."),
    "Fournisseur non rattaché": ("Aucun fournisseur n'est rattaché au document.", "Vérifiez le fournisseur dans le dossier d'origine."),
    "Commande fournisseur absente": ("La commande fournisseur liée est absente.", "Vérifiez le rapprochement avec la commande d'achat."),
    "Fournisseur facture/commande incohérent": ("Le fournisseur de la facture diffère de celui de la commande.", "Faites vérifier le rapprochement facture/commande."),
    "Article de ligne absent": ("Une ligne ne possède pas de référence article.", "Vérifiez les lignes du document."),
    "Article ou prestation de facture absent": ("Un article ou une prestation est manquant.", "Vérifiez les lignes de facture."),
    "Remise de devis hors limites": ("Une remise du devis dépasse les limites autorisées.", "Vérifiez les remises enregistrées."),
    "Type ou référence non valide": ("Le type ou la référence du document est invalide.", "Sélectionnez le bon type et vérifiez la référence."),
    "Statut documentaire absent": ("Le statut de copie interne n'est pas vérifiable.", "Contactez l'administrateur ERP."),
    "PDF non vérifiable": ("Le fichier PDF n'a pas pu être validé.", "Réessayez ou contactez l'administrateur ERP."),
    "Période du congé incohérente": ("Les dates du congé sont incohérentes.", "Vérifiez le dossier RH."),
    "Données internes absentes": ("Les informations du document interne sont absentes.", "Vérifiez le dossier d'origine."),
    "Date absente": ("La date est manquante.", "Vérifiez le dossier d'origine."),
    "Date incorrecte": ("La date est incorrecte.", "Vérifiez le dossier d'origine."),
}
_A4 = frozenset({
    "Ligne trop longue pour l'impression A4",
    "Tableau trop long pour une seule page A4 : réduire les lignes",
    "Espace insuffisant pour le QR sur une seule page A4",
    "La pièce doit tenir sur une seule page A4",
    "Identité du tiers trop volumineuse pour une seule page A4",
    "Document trop volumineux pour une seule page A4 : réduire le nombre de lignes ou les informations affichées",
})


def document_error_message(exc):
    """Retourne (cause, correction) sans exposer le texte d'une exception brute."""
    if isinstance(exc, IncompletePartyError):
        role = "fournisseur" if exc.role == "FOURNISSEUR" else "client"
        allowed = set(REQUIRED_PARTY.values())
        fields = [_LABELS.get(f, f) for f in exc.missing if f in allowed]
        # Le code provient d'une lecture autorisée ; ne jamais afficher du texte arbitraire.
        import re
        code = exc.code if isinstance(exc.code, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", exc.code) else ""
        suffix = f" ({code})" if code else ""
        return (f"Informations légales du {role}{suffix} incomplètes : " + (", ".join(fields) or "champs obligatoires"),
                f"Administration → {'Fournisseurs' if role == 'fournisseur' else 'Clients'} : complétez la fiche avec les justificatifs réels, enregistrez puis réessayez. Si vous n'avez pas les droits, contactez un administrateur.")
    if isinstance(exc, DocumentRuntimeError):
        return ("Le moteur documentaire chargé n'est pas vérifiable.", "Contactez l'administrateur pour vérifier la version ERP et redémarrer le serveur.")
    if isinstance(exc, PermissionError):
        return ("Vos droits ne permettent pas cette opération.", "Demandez une vérification des habilitations à l'administrateur.")
    if isinstance(exc, (OperationPrintError, InternalPrintError)):
        message = str(exc)
        if message in _REASONS:
            return _REASONS[message]
        if message in _A4:
            return ("Le contenu ne tient pas intégralement sur une page A4.", "Demandez une adaptation de la mise en page ; ne supprimez aucune ligne comptable.")
    return ("Le document ou ses données n'ont pas pu être vérifiés.", "Réessayez. Si le problème persiste, transmettez la référence à l'administrateur ERP.")


def show_document_error(st, exc, *, action):
    cause, correction = document_error_message(exc)
    verb = {"consulter": "Consultation", "imprimer": "Impression", "pdf": "Export PDF", "export": "Export"}.get(action, "Opération")
    st.error(f"{verb} impossible : {cause}")
    st.info("Comment résoudre le problème ? " + correction)
    st.caption("Aucune copie partielle n'a été produite.")
