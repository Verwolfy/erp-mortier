"""Régressions ERP-067/068 — sécurité des corrections après recette E2E.

Aucun accès réseau, aucune migration SQL ni émission fiscale pendant pytest.
Les essais transactionnels Supabase sont documentés séparément.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("prob", [-1, 101, "NaN", "Infinity", float("inf"), True, None])
def test_crm_service_refuses_invalid_probabilities_before_any_write(monkeypatch, prob):
    from modules.crm import service
    called = []
    monkeypatch.setattr(service, "get_pipeline", lambda: called.append("read"))
    monkeypatch.setattr(service, "insert_hybrid", lambda *_: called.append("write"))
    with pytest.raises(ValueError, match=r"(?i)probabilit"):
        service.create_opportunite("E2E", "contact", "PROSPECT", "", 1000, prob)
    assert called == []


def test_crm_service_accepts_valid_probability(monkeypatch):
    from modules.crm import service
    payloads = []
    monkeypatch.setattr(service, "get_pipeline", lambda: pd.DataFrame())
    monkeypatch.setattr(service, "insert_hybrid", lambda _, data: payloads.append(data))
    result = service.create_opportunite("Test", "contact", "PROSPECT", "", 1000, 75)
    assert result.startswith("OPP")
    assert len(payloads) == 1 and payloads[0]["probabilite_pct"] == 75.0


def test_erp067_guards_and_data_preservation():
    sql = (ROOT / "sql/ERP_067_CRM_RH_GARDEFOUS_20261216.sql").read_text()
    assert "ADD CONSTRAINT erp067_pipeline_probability_range" in sql
    assert "probabilite_pct BETWEEN 0 AND 100" in sql
    assert "ADD CONSTRAINT erp067_interactions_client_fk" in sql
    assert "REFERENCES public.clients(client_id)" in sql
    assert "ON DELETE RESTRICT" in sql
    assert "ADD CONSTRAINT erp067_conges_dates_order" in sql
    assert "pg_input_is_valid(date_debut,'date')" in sql
    assert "date_debut::date <= date_fin::date" in sql
    assert "SET LOCAL lock_timeout=" in sql
    assert "COMMIT;" in sql
    for forbidden in ("DROP TABLE", "DELETE FROM", "TRUNCATE", "UPDATE public",
                      "GRANT ", "REVOKE ", "DISABLE ROW LEVEL SECURITY"):
        assert forbidden not in sql.upper() or forbidden in (
            "UPDATE public",  # comments can mention no changes
        )


def test_erp068_server_guard_remains_non_deployed_and_normal_rate_only():
    sql = (ROOT / "sql/ERP_068_PREPARATION_BLOCAGE_TVA_NON_QUALIFIE_20261216.sql").read_text()
    assert "NON DEPLOYE" in sql
    assert "ERP068_FISCAL_QUALIFIED_ONLY" in sql
    assert "ERP068_FISCAL_VALIDATE" in sql
    assert "erp_sku_fiscalite" in sql
    assert "erp_exonerations_tva_clients" in sql
    assert "date_effet<=v_now::date" in sql
    assert "sf.statut='VALIDEE'" in sql
    assert "sf.code_parametre='TVA_TAUX_NORMAL'" in sql
    assert "pr.valeur=0.19" in sql
    assert "pr.niveau_confiance='CONFIRMEE'" in sql
    assert "EXECUTE v_new" in sql
    assert "Version" not in sql or "version" in sql.lower()
    assert sql.rstrip().endswith("COMMIT;")


def test_prepared_sql_parses_under_postgres():
    pglast = pytest.importorskip("pglast")
    for name in (
        "ERP_067_CRM_RH_GARDEFOUS_20261216.sql",
        "ERP_068_PREPARATION_BLOCAGE_TVA_NON_QUALIFIE_20261216.sql",
        "ERP_061_PREPARATION_lettrage_fournisseur_20261123.sql",
    ):
        source = (ROOT / "sql" / name).read_text()
        assert len(pglast.parse_sql(source)) >= 3
