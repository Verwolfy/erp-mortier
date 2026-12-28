"""Identité juridique officielle et validation des tiers pour les pièces ERP.

Valeurs fournies par NEXTGEN le 28/12/2026. Les documents historiques
déjà émis ne doivent jamais être réécrits rétroactivement.
"""
from __future__ import annotations

from collections.abc import Mapping

COMPANY = "SARL NEXT GENRATION BUILDING SOLUTIONS"
ADDRESS = "SIDI KHALED SECT 13GP 124 OUED EL BERDI, BOUIRA"
RC = "10/00-0285651 B26"
AI = "10050066536"
NIF = "002610028565199"
NIS = "002610010013277"
EMAIL = "contact@nextgen-buildingsolutions.com"

REQUIRED_PARTY = {
    "nom": "Raison Sociale",
    "adresse": "Adresse de Facturation",
    "rc": "RC",
    "ai": "AI",
    "nif": "NIF",
    "nis": "NIS",
}
DOCUMENTS_REQUIRE_PARTY = frozenset({
    "Facture", "Facture (aperçu interne)", "Facture fournisseur (aperçu interne)",
    "Devis", "Devis commercial", "Facture proforma", "Proforma",
    "Bon de commande fournisseur", "Commande fournisseur",
    "Bon de commande client", "Commande client", "Bon de livraison",
})


def company_data() -> dict[str, str]:
    return {
        "nom": COMPANY, "adresse": ADDRESS, "rc": RC, "ai": AI,
        "nif": NIF, "nis": NIS, "email_entreprise": EMAIL,
    }


def missing_legal_fields(data: Mapping | None) -> list[str]:
    data = data if isinstance(data, Mapping) else {}
    missing = []
    for key, label in REQUIRED_PARTY.items():
        value = data.get(key)
        if not isinstance(value, str) or not value.strip() or value.strip().casefold() in {
            "non renseigné", "non renseigne", "non renseignée", "non renseignee",
        }:
            missing.append(label)
    return missing


def require_legal_fields(data: Mapping | None, *, kind: str = "Tiers") -> None:
    missing = missing_legal_fields(data)
    if missing:
        raise ValueError(
            f"{kind} : informations légales obligatoires absentes : "
            + ", ".join(missing)
        )
