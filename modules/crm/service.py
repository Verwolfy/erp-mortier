"""
Logique métier du module CRM.
Gère le Pipeline (opportunités) et les Interactions.
Conforme au schéma docs/schema_reference.md.
Lecture Supabase, Écriture hybride (Supabase + Google Sheets).
"""
import pandas as pd
from decimal import Decimal, InvalidOperation
from core.db_service import insert_hybrid
from core.strict_reads import fetch_data_strict as fetch_data
from core.utils import generate_unique_id, generate_technical_id, get_local_now


class CRMCreationUncertain(RuntimeError):
    """La tentative d'insertion peut avoir été COMMITée malgré l'erreur réseau.

    La référence est non sensible et sert uniquement à la réconciliation.
    AUCUNE nouvelle insertion ni retry automatique ne doit suivre.
    """

    def __init__(self, document_id: str) -> None:
        super().__init__("Création CRM non confirmée ; réconciliation nécessaire")
        self.document_id = document_id


def get_pipeline() -> pd.DataFrame:
    """Récupère toutes les opportunités du pipeline."""
    return pd.DataFrame(fetch_data("pipeline"))

def get_interactions() -> pd.DataFrame:
    """Récupère l'historique des interactions CRM."""
    return pd.DataFrame(fetch_data("interactions"))

def get_interactions_page(*, page: int = 1, page_size: int = 50):
    """Page CRM bornée ; aucune interaction au-delà du périmètre demandé."""
    from core.strict_reads import fetch_history_page_strict
    rows, total = fetch_history_page_strict(
        "interactions", page=page, page_size=page_size, date_column="date_creation")
    return pd.DataFrame(rows), total


def create_opportunite(prospect_nom: str, contact: str, statut: str, commercial_id: str, valeur_estimee: float, probabilite_pct: float):
    """
    Crée une nouvelle opportunité dans le Pipeline.
    """
    # Le formulaire Streamlit utilise un slider 0..100, mais ce service
    # peut aussi etre appele directement (tests, scripts, integrations).
    if isinstance(probabilite_pct, bool):
        raise ValueError("Probabilite CRM invalide")
    try:
        percent = Decimal(str(probabilite_pct))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("Probabilite CRM invalide") from exc
    if not percent.is_finite() or not Decimal("0") <= percent <= Decimal("100"):
        raise ValueError("La probabilite CRM doit etre entre 0 et 100")
    df_pipe = get_pipeline()
    exist_ids = df_pipe["opportunite_id"].tolist() if not df_pipe.empty else []

    opp_id = generate_unique_id("OPP", exist_ids)
    date_jour = get_local_now().strftime("%Y-%m-%d")

    data_opp = {
        "opportunite_id": opp_id,
        "prospect_nom": prospect_nom,
        "contact": contact,
        "statut": statut,
        "commercial_id": commercial_id,
        "valeur_estimee": valeur_estimee,
        "probabilite_pct": float(percent),
        "date_creation": date_jour,
        "date_derniere_action": date_jour
    }

    try:
        insert_hybrid("pipeline", data_opp)
    except Exception as exc:
        # Sans RPC idempotente, une erreur après l'envoi n'implique pas ROLLBACK.
        # Toujours transmettre la MÊME référence à l'UI, ne jamais régénérer.
        raise CRMCreationUncertain(opp_id) from exc
    return opp_id

def create_interaction(client_id: str, type_action: str, notes: str, date_rappel: str):
    """
    Enregistre une nouvelle interaction avec un client ou prospect.
    """
    int_id = generate_technical_id("INT")
    date_creation = get_local_now().strftime("%Y-%m-%d %H:%M")

    data_int = {
        "interaction_id": int_id,
        "client_id": client_id,
        "date_creation": date_creation,
        "type_action": type_action,
        "notes": notes,
        "date_rappel": date_rappel,
        "statut_rappel": "EN_ATTENTE"
    }

    try:
        insert_hybrid("interactions", data_int)
    except Exception as exc:
        # Sans RPC idempotente, une erreur après l'envoi n'implique pas ROLLBACK.
        # Toujours transmettre la MÊME référence à l'UI, ne jamais régénérer.
        raise CRMCreationUncertain(int_id) from exc
    return int_id