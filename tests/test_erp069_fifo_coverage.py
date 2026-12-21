"""ERP-069: audit FIFO sans modification, y compris incoherence lots/stocks.

Fake Supabase minimal : impose lecture paginee et interdit toute DML.
"""
from decimal import Decimal

import pytest

from scripts.recalculer_stock import StockAuditError, auditer_couverture_fifo


class FakeResult:
    def __init__(self, rows):
        self.data = rows


class FakeQuery:
    def __init__(self, records, spy):
        self.records = records
        self.spy = spy
        self.sort_field = None
        self.projection = None

    def select(self, columns):
        self.projection = columns.split(",")
        return self

    def order(self, field):
        self.sort_field = field
        return self

    def range(self, start, end):
        self.spy.append(("range", start, end))
        self.start, self.end = start, end
        return self

    def execute(self):
        ordered = sorted(self.records, key=lambda x: x[self.sort_field])
        rows = ordered[self.start:self.end + 1]
        return FakeResult([{key: v for key, v in item.items()
                            if key in self.projection} for item in rows])


class FakeClient:
    def __init__(self, tables):
        self.tables = tables
        self.actions = []

    def table(self, name):
        self.actions.append(("table", name))
        return FakeQuery(self.tables.get(name, []), self.actions)


def _data():
    return {
        "lots": [
            dict(lot_id="L2", item_id="MP1", type_item="MP",
                 statut="ACTIF", quantite_restante=Decimal("6")),
            dict(lot_id="L1", item_id="MP1", type_item="MP",
                 statut="ACTIF", quantite_restante=Decimal("4")),
            dict(lot_id="L3", item_id="PF1", type_item="PF",
                 statut="DISPONIBLE", quantite_restante=Decimal("5")),
        ],
        "stock_actuel": [dict(mp_id="MP1", quantite_disponible=10)],
        "stock_actuel_pf": [dict(sku_id="PF1", quantite_disponible=5)],
    }


def test_detects_fifo_unavailable_although_global_stock_exists():
    client = FakeClient(_data())
    summary = auditer_couverture_fifo(client)
    assert summary["lots_lus"] == 3
    assert summary["anomalies"] == [{
        "type": "PF", "id": "PF1", "stock_global": "5",
        "lots_actifs": "0", "ecart": "5",
    }]
    assert all(a[0] in {"table", "range"} for a in client.actions)


def test_fifo_multiple_active_lots_reconciled():
    data = _data()
    data["lots"][2]["statut"] = "ACTIF"
    client = FakeClient(data)
    assert auditer_couverture_fifo(client)["anomalies"] == []


def test_fifo_partial_lots_flag_difference_without_mutation():
    data = _data()
    data["lots"][1]["quantite_restante"] = Decimal("2")
    out = auditer_couverture_fifo(FakeClient(data))
    assert out["anomalies"][0] == {
        "type": "MP", "id": "MP1", "stock_global": "10",
        "lots_actifs": "8", "ecart": "2",
    }


@pytest.mark.parametrize("bad", [None, "NaN", "-1", "Infinity", "abc"])
def test_fifo_audit_fails_closed_for_invalid_lot_quantity(bad):
    data = _data()
    data["lots"][0]["quantite_restante"] = bad
    with pytest.raises(StockAuditError):
        auditer_couverture_fifo(FakeClient(data))


def test_fifo_zero_stock_with_positive_lot_is_flagged():
    data = _data()
    data["stock_actuel"][0]["quantite_disponible"] = 0
    anomalies = auditer_couverture_fifo(FakeClient(data))["anomalies"]
    assert anomalies[0]["type"] == "MP"
    assert anomalies[0]["ecart"] == "-10"


def test_fifo_orphan_active_lot_without_stock_row_is_reported():
    data = _data()
    data["lots"].append(dict(
        lot_id="L4", item_id="MP-ORPHAN", type_item="MP",
        statut="ACTIF", quantite_restante="3",
    ))
    records = auditer_couverture_fifo(FakeClient(data))["anomalies"]
    assert any(r == {
        "type": "MP", "id": "MP-ORPHAN", "stock_global": "ABSENT",
        "lots_actifs": "3", "ecart": "INDETERMINE",
    } for r in records)


def test_fifo_duplicate_stock_ids_fail_closed():
    data = _data()
    data["stock_actuel"].append(dict(
        mp_id="MP1", quantite_disponible=10,
    ))
    with pytest.raises(StockAuditError, match="duplique"):
        auditer_couverture_fifo(FakeClient(data))
