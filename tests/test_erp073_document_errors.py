from unittest.mock import Mock

import pytest

from modules.documents.erp_print import IncompletePartyError, OperationPrintError
from modules.documents.error_messages import document_error_message, show_document_error
from modules.documents.runtime_provenance import DocumentRuntimeError


@pytest.mark.parametrize("action,label", [("consulter","Consultation"),("imprimer","Impression"),("pdf","Export PDF"),("export","Export")])
def test_incomplete_client_message(action,label):
    st = Mock()
    show_document_error(st, IncompletePartyError("CLIENT","CLI-TEST",["AI"],"Facture"), action=action)
    message = st.error.call_args.args[0]
    assert label in message and "CLI-TEST" in message and "Article d'imposition" in message
    assert "Administration → Clients" in st.info.call_args.args[0]


def test_supplier_multiple_fields():
    cause, correction = document_error_message(IncompletePartyError("FOURNISSEUR","FOU-TEST",["Adresse de Facturation","NIF","AI"],"Commande fournisseur"))
    assert all(field in cause for field in ("Adresse de Facturation","NIF","AI"))
    assert "Administration → Fournisseurs" in correction


@pytest.mark.parametrize("exc", [RuntimeError("SQL secret"), ValueError("SQL secret"), OperationPrintError("SQL secret"), PermissionError("SQL secret"), DocumentRuntimeError("SQL secret")])
def test_no_raw_errors(exc):
    assert "SQL secret" not in " ".join(document_error_message(exc))


def test_lines_error_and_a4():
    assert "lignes" in document_error_message(OperationPrintError("Lignes absentes ou incohérentes"))[0]
    assert "A4" in document_error_message(OperationPrintError("La pièce doit tenir sur une seule page A4"))[0]


def test_snapshot_missing_ai():
    from modules.documents.erp_print import load_operation_snapshot
    tables = {
        "factures": [{"facture_id":"FAC-TEST","client_id":"CLI-TEST","date":"2026-12-28","montant_ht":100,"montant_tva":19,"montant_ttc":119}],
        "lignes_facture": [{"facture_id":"FAC-TEST","sku_id":"SKU-TEST","quantite":1,"prix_unitaire":100}],
        "clients": [{"client_id":"CLI-TEST","nom":"CLIENT TEST","adresse":"BOUIRA","rc":"RC-TEST","nif":"NIF-TEST","nis":"NIS-TEST","ai":""}],
        "sku_conditionnement": [{"sku_id":"SKU-TEST","pf_id":"PF-TEST","format":"Sac","unite_vente":"SAC"}],
        "produits": [{"pf_id":"PF-TEST","nom":"PRODUIT TEST"}],
    }
    def reader(table, *, equal_column, equal_value, max_rows):
        return [r for r in tables[table] if r.get(equal_column)==equal_value]
    with pytest.raises(IncompletePartyError) as error:
        load_operation_snapshot("Facture (aperçu interne)", "FAC-TEST", reader=reader)
    assert error.value.code == "CLI-TEST"
    assert error.value.missing == ("AI",)
