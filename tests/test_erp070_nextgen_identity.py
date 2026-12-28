"""ERP-070 / 071 : identité légale, codes tiers et contraintes sans faux identifiants."""
from __future__ import annotations

from io import BytesIO

import pytest

from modules.documents.legal_identity import (
    COMPANY, ADDRESS, RC, AI, NIF, NIS, EMAIL,
    company_data, missing_legal_fields, require_legal_fields,
)
from modules.documents.party_identity import configured_company, normalize_party
from modules.documents.branding_images import branded_images
from modules.documents.prefill import apply_party
from modules.documents.views import new_draft, validate_draft, export_pdf, export_docx


def _party():
    return {
        "nom": "SARL CLIENT TEST", "adresse": "BOUIRA CENTRE",
        "rc": "RC-TEST", "ai": "AI-TEST", "nif": "NIF-TEST",
        "nis": "NIS-TEST", "id": "CLI-TEST-2026",
        "nom_contact": "NE PAS IMPRIMER", "poste_contact": "CONTACT",
        "mobile_contact": "0555", "email_contact": "prive@example.dz",
    }


def _draft(kind="Facture"):
    doc = apply_party(new_draft(kind), _party())
    doc["items"] = [{
        "reference": "SKU-001", "designation": "Mortier colle",
        "unite": "SAC", "quantite": "1", "prix_unitaire": "100",
        "total_ht": "100",
    }]
    return doc


def test_nextgen_official_identity_exact():
    assert company_data() == {
        "nom": "SARL NEXT GENRATION BUILDING SOLUTIONS",
        "adresse": "SIDI KHALED SECT 13GP 124 OUED EL BERDI, BOUIRA",
        "rc": "10/00-0285651 B26",
        "ai": "10050066536",
        "nif": "002610028565199",
        "nis": "002610010013277",
        "email_entreprise": "contact@nextgen-buildingsolutions.com",
    }
    assert dict(configured_company())["AI"] == AI
    assert dict(configured_company())["NIS"] == NIS
    assert dict(configured_company())["Adresse de Facturation"] == ADDRESS


def test_no_private_contacts_in_export_identity():
    identity = normalize_party(_party())
    labels = [item[0] for item in identity]
    assert set(("Raison Sociale", "Adresse de Facturation",
                "RC", "AI", "NIF", "NIS")).issubset(labels)
    assert "Contact" not in labels
    assert "Fonction du contact" not in labels
    assert "Téléphone mobile" not in labels
    assert "E-mail contact" not in labels


@pytest.mark.parametrize("field", ["nom", "adresse", "rc", "ai", "nif", "nis"])
def test_missing_legal_field_rejected(field):
    partner = _party()
    partner[field] = ""
    assert missing_legal_fields(partner)
    with pytest.raises(ValueError, match="obligatoires"):
        require_legal_fields(partner)


@pytest.mark.parametrize("kind", ["Facture", "Facture proforma",
                                 "Bon de livraison", "Bon de commande fournisseur"])
def test_commercial_draft_requires_code_and_six_fields(kind):
    draft = _draft(kind)
    validate_draft(draft)
    assert draft["tiers_code"] == "CLI-TEST-2026"
    empty_code = dict(draft, tiers_code="")
    with pytest.raises(ValueError, match="Code Client/Fournisseur"):
        validate_draft(empty_code)
    missing_ai = dict(draft, tiers_ai="")
    with pytest.raises(ValueError, match="AI"):
        validate_draft(missing_ai)


def test_prefill_copies_code_but_no_private_contact():
    draft = apply_party(new_draft("Facture proforma"), _party())
    assert draft["tiers_code"] == "CLI-TEST-2026"
    assert draft["tiers_ai"] == "AI-TEST"
    assert "tiers_email_contact" not in draft


def test_shared_footer_images_constructed_with_all_fields():
    from PIL import Image
    _, footer = branded_images()
    with Image.open(BytesIO(footer)) as image:
        assert image.size == (1500, 174)
        assert image.getpixel((60, 2)) != image.getpixel((800, 160))


def test_pdf_docx_complete_commercial_exports():
    doc = _draft("Facture proforma")
    pdf = export_pdf(doc)
    docx = export_docx(doc)
    assert pdf.startswith(b"%PDF")
    assert docx.startswith(b"PK")
    from zipfile import ZipFile
    with ZipFile(BytesIO(docx)) as zipf:
        xml = zipf.read("word/document.xml").decode()
    assert "Code Client" in xml
    assert "CLI-TEST-2026" in xml
    assert "AI-TEST" in xml
    assert "prive@example.dz" not in xml
