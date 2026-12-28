"""ERP-074 : édition AI de bout en bout, sans accès externe."""
from unittest.mock import Mock

import pandas as pd
import pytest

from core import db_service as db
from modules.admin import service as admin


@pytest.mark.parametrize("sheet,table,key", [
    ("Clients", "clients", "client_id"),
    ("Fournisseurs", "fournisseurs", "fournisseur_id"),
])
def test_ai_allowed_at_all_layers(sheet, table, key):
    assert "ai" in admin.EDITABLE_FIELDS[sheet]
    assert "ai" in db.SCHEMA_CONFIG[table]["cols"]
    assert "ai" in db._HYBRID_UPDATE_FIELDS[table]
    db._check_write_columns(table, {"ai": "00123456789"})
    assert key not in admin.EDITABLE_FIELDS[sheet]
    assert key not in db._HYBRID_UPDATE_FIELDS[table]


@pytest.mark.parametrize("sheet,table,key", [
    ("Clients", "clients", "client_id"),
    ("Fournisseurs", "fournisseurs", "fournisseur_id"),
])
def test_admin_ai_edit_preserves_leading_zeros(monkeypatch, sheet, table, key):
    update = Mock(return_value=[{key: "TEST-1", "ai": "00123456789"}])
    monkeypatch.setattr(admin, "update_hybrid", update)
    assert admin.sauvegarder_modifications(sheet, key,
        pd.DataFrame([{key: "TEST-1", "ai": ""}]), {0: {"ai": "00123456789"}})
    update.assert_called_once_with(table, key, "TEST-1", {"ai": "00123456789"})


@pytest.mark.parametrize("table,key", [("clients","client_id"), ("fournisseurs","fournisseur_id")])
def test_db_ai_update_still_requires_permission(monkeypatch, table, key):
    monkeypatch.setattr(db, "check_server_permission", lambda *args: False)
    monkeypatch.setattr(db, "log_error", Mock())
    client = Mock()
    monkeypatch.setattr(db, "get_supabase_client", client)
    with pytest.raises(PermissionError):
        db.update_hybrid(table, key, "TEST-1", {"ai": "00123456789"})
    client.assert_not_called()


@pytest.mark.parametrize("table,key", [("clients","client_id"), ("fournisseurs","fournisseur_id")])
def test_db_ai_update_persists_and_syncs(monkeypatch, table, key):
    monkeypatch.setattr(db, "check_server_permission", lambda *args: True)
    client = Mock()
    client.table.return_value.update.return_value.eq.return_value.execute.return_value.data = [{key:"TEST-1","ai":"00123456789"}]
    monkeypatch.setattr(db, "get_supabase_client", lambda: client)
    monkeypatch.setattr(db, "log_action", Mock())
    sync = Mock()
    monkeypatch.setattr(db, "_sync_google_sheets_update", sync)
    assert db.update_hybrid(table, key, "TEST-1", {"ai":"00123456789"})[0]["ai"] == "00123456789"
    client.table.return_value.update.assert_called_once_with({"ai":"00123456789"})
    sync.assert_called_once_with(table,key,"TEST-1",{"ai":"00123456789"})
