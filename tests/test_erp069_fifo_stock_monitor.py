"""Audit FIFO : lecture seule, aucune mutation ni correction automatique."""
from __future__ import annotations

import pytest

from scripts.recalculer_stock import auditer_couverture_fifo, StockAuditError


class _Query:
    def __init__(self, rows):
        self.rows = rows
        self.calls = []
        self.start = 0
        self.end = 0

    def select(self, columns):
        self.calls.append("select")
        return self

    def order(self, column):
        self.calls.append("order")
        return self

    def range(self, begin, end):
        self.calls.append("range")
        self.start, self.end = begin, end
        return self

    def execute(self):
        from types import SimpleNamespace
        return SimpleNamespace(data=self.rows[self.start:self.end + 1])


class _Client:
    def __init__(self, tables):
        self.tables = tables
        self.queries = []

    def table(self, table):
        assert table in ("lots", "stock_actuel", "stock_actuel_pf")
        query = _Query(self.tables[table])
        self.queries.append(query)
        return query


def test_identifies_fifo_coverage_without_changing_any_data():
    tables = {
        "lots": [
            {"lot_id": "L1", "item_id": "MP1", "type_item": "MP",
             "statut": "ACTIF", "quantite_restante": 10},
            {"lot_id": "L2", "item_id": "PF1", "type_item": "PF",
             "statut": "DISPONIBLE", "quantite_restante": 2},
            {"lot_id": "L3", "item_id": "MP2", "type_item": "MP",
             "statut": "ACTIF", "quantite_restante": 3},
        ],
        "stock_actuel": [
            {"mp_id": "MP1", "quantite_disponible": 10},
            {"mp_id": "MP2", "quantite_disponible": 5},
        ],
        "stock_actuel_pf": [
            {"sku_id": "PF1", "quantite_disponible": 2},
        ],
    }
    db = _Client(tables)
    result = auditer_couverture_fifo(db)
    assert result["lots_lus"] == 3
    assert {(x["type"], x["id"]) for x in result["anomalies"]} == {
        ("MP", "MP2"), ("PF", "PF1"),
    }
    assert result["anomalies"][0]["ecart"] == "2"
    assert tables["lots"][1]["statut"] == "DISPONIBLE"
    assert all(set(q.calls) <= {"select", "range", "order"} for q in db.queries)


def test_fifo_complete_when_active_lot_equals_global_stock():
    db = _Client({
        "lots": [{"lot_id": "L1", "item_id": "M1", "type_item": "MP",
                  "statut": "ACTIF", "quantite_restante": 4}],
        "stock_actuel": [{"mp_id": "M1", "quantite_disponible": 4}],
        "stock_actuel_pf": [],
    })
    assert auditer_couverture_fifo(db)["anomalies"] == []


def test_unknown_positive_lot_quantity_is_not_silently_zero():
    db = _Client({
        "lots": [{"lot_id": "L1", "item_id": "M1", "type_item": "MP",
                  "statut": "ACTIF", "quantite_restante": None}],
        "stock_actuel": [{"mp_id": "M1", "quantite_disponible": 4}],
        "stock_actuel_pf": [],
    })
    with pytest.raises(StockAuditError):
        auditer_couverture_fifo(db)
