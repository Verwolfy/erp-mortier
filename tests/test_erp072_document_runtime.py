"""ERP-072 : contrôle du moteur chargé et régression de l'identité."""
from types import SimpleNamespace

import pytest

from modules.documents import legal_identity
from modules.documents import erp_print
from modules.documents import runtime_provenance as runtime


def test_runtime_matches_current_sources():
    runtime.require_document_runtime()


def test_runtime_rejects_stale_identity(monkeypatch):
    monkeypatch.setattr(legal_identity, "ADDRESS", "ANCIENNE ADRESSE")
    with pytest.raises(runtime.DocumentRuntimeError):
        runtime.require_document_runtime()


def test_runtime_rejects_stale_function(monkeypatch):
    monkeypatch.setattr(erp_print, "load_operation_snapshot", lambda *a, **k: {})
    with pytest.raises(runtime.DocumentRuntimeError):
        runtime.require_document_runtime()


def test_new_copy_title_distinguishes_old_download():
    title = runtime.fresh_copy_title("FAC-TEST")
    assert title.startswith("Copie_FAC-TEST_ERP-072_")
    assert title.endswith("Z")


def test_loaded_code_is_not_proved_by_matching_file(tmp_path, monkeypatch):
    path = tmp_path / "sample.py"
    path.write_text("def compute():\n    return 1\n")
    namespace = {}
    exec(compile(path.read_bytes(), str(path), "exec"), namespace)
    module = SimpleNamespace(__file__=str(path), compute=namespace["compute"])
    monkeypatch.setattr(runtime, "_ROOT", tmp_path)
    runtime._verify_module(module, "sample.py", ("compute",))
    path.write_text("def compute():\n    return 2\n")
    with pytest.raises(runtime.DocumentRuntimeError):
        runtime._verify_module(module, "sample.py", ("compute",))
