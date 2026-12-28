"""Garde documentaire ERP-072 : vérifier le code chargé, pas seulement le disque.

Aucune lecture de la BDD, aucune donnée personnelle, aucun rechargement forcé
de modules Python. En cas d'écart, les copies d'opérations sont bloquées.
"""
from __future__ import annotations

import ast
import inspect
import sys
from pathlib import Path
from types import CodeType

from datetime import datetime, timezone

REVISION = "ERP-072"
_ROOT = Path(__file__).resolve().parents[2]


class DocumentRuntimeError(RuntimeError):
    """Moteur documentaire en mémoire non vérifiable."""


def _verify_module(module, relative_path, functions):
    path = _ROOT / relative_path
    if Path(module.__file__).resolve() != path.resolve():
        raise DocumentRuntimeError("Origine du moteur documentaire inattendue.")
    source = path.read_bytes()
    compiled = compile(source, str(path), "exec", dont_inherit=True,
                       optimize=sys.flags.optimize)
    codes = {code.co_name: code for code in compiled.co_consts
             if isinstance(code, CodeType)}
    for name in functions:
        loaded = inspect.unwrap(getattr(module, name))
        if getattr(loaded, "__code__", None) != codes.get(name) or name not in codes:
            raise DocumentRuntimeError("Code documentaire chargé différent des sources.")
    return source


def require_document_runtime():
    """Refuser la préparation si les fonctions ou l'identité chargées divergent."""
    from modules.documents import erp_print, party_identity, branding_images, legal_identity

    try:
        _verify_module(erp_print, "modules/documents/erp_print.py",
                       ("load_operation_snapshot", "render_operation_pdf"))
        _verify_module(party_identity, "modules/documents/party_identity.py",
                       ("normalize_party", "configured_company"))
        _verify_module(branding_images, "modules/documents/branding_images.py",
                       ("branded_images",))
        source = _verify_module(legal_identity, "modules/documents/legal_identity.py",
                                ("company_data", "missing_legal_fields", "require_legal_fields"))
        names = ("COMPANY", "ADDRESS", "RC", "AI", "NIF", "NIS", "EMAIL")
        expected = {}
        for node in ast.parse(source).body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in names:
                        expected[target.id] = ast.literal_eval(node.value)
        if set(expected) != set(names):
            raise DocumentRuntimeError("Identité documentaire non vérifiable.")
        for name, value in expected.items():
            if getattr(legal_identity, name, None) != value or getattr(branding_images, name, None) != value:
                raise DocumentRuntimeError("Identité documentaire chargée obsolète.")
        # Les données statiques peuvent changer sans modifier le corps d'une fonction.
        fields = {"nom": "COMPANY", "adresse": "ADDRESS", "rc": "RC", "ai": "AI",
                  "nif": "NIF", "nis": "NIS", "email_entreprise": "EMAIL"}
        identity = {field: expected[name] for field, name in fields.items()}
        if legal_identity.company_data() != identity:
            raise DocumentRuntimeError("Identité du moteur incohérente.")
        labels = {"Raison Sociale": "nom", "Adresse de Facturation": "adresse",
                  "RC": "rc", "AI": "ai", "NIF": "nif", "NIS": "nis",
                  "E-mail entreprise": "email_entreprise"}
        if dict(party_identity.configured_company()) != {
            label: identity[field] for label, field in labels.items()
        }:
            raise DocumentRuntimeError("Normalisation de l'identité obsolète.")
        probe = dict(identity, ai="", nom_contact="TEST", email_contact="TEST",
                     poste_contact="TEST", mobile_contact="TEST")
        if "AI" not in legal_identity.missing_legal_fields(probe):
            raise DocumentRuntimeError("Contrôle des informations obligatoires obsolète.")
        if set(dict(party_identity.normalize_party(probe))) - set(labels):
            raise DocumentRuntimeError("Normalisation documentaire non conforme.")
        if "Facture (aperçu interne)" not in legal_identity.DOCUMENTS_REQUIRE_PARTY:
            raise DocumentRuntimeError("Contrôle des factures non vérifiable.")
        # Ne jamais réutiliser un pied graphique calculé avant le contrôle.
        branding_images.branded_images.cache_clear()
    except DocumentRuntimeError:
        raise
    except (OSError, AttributeError, TypeError, ValueError, SyntaxError, ImportError) as exc:
        raise DocumentRuntimeError("Moteur documentaire non vérifiable.") from exc


def fresh_copy_title(identifier):
    """Distinguer deux préparations le même jour, sans changer la référence ERP."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return f"Copie_{identifier}_{REVISION}_{stamp}"
