"""Brouillons documentaires NEXTGEN, sans écriture métier ni validation fiscale."""
from __future__ import annotations
from datetime import date
from io import BytesIO
import json
from hashlib import sha256
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

import streamlit as st
from modules.help.contextual import show_context_help, topic_help, field_help

from modules.documents.legal_identity import (
    COMPANY, ADDRESS, RC, AI, NIF, NIS, EMAIL,
    DOCUMENTS_REQUIRE_PARTY, require_legal_fields,
)

DOCUMENTS = {
    "Ventes": ["Devis", "Facture proforma", "Bon de commande client", "Facture", "Avoir", "Bon de livraison"],
    "Achats": ["Demande d'achat", "Bon de commande fournisseur", "Bon de réception", "Contrôle facture fournisseur"],
    "Stocks": ["Bon de consommation", "Bon de sortie", "Transfert de stock", "Inventaire"],
    "Production": ["Ordre de fabrication", "Rapport de fabrication", "Contrôle qualité"],
    "Finance": ["Accusé interne d'encaissement", "Ordre de paiement"],
    "RH": ["Demande de congé", "Feuille de temps"],
}
FISCAL = {"Facture", "Avoir"}
COLUMNS = ["Référence", "Désignation", "Unité", "Quantité", "Prix unitaire", "Montant HT"]


def new_draft(kind: str) -> dict:
    if kind not in {name for values in DOCUMENTS.values() for name in values}:
        raise ValueError("Type documentaire inconnu")
    return {
        "type": kind, "numero": "BROUILLON", "date": date.today().isoformat(),
        "tiers_nom": "", "tiers_adresse": "", "tiers_code": "", "objet": "",
        **{"tiers_" + key: "" for key in (
            "wilaya", "pays", "rc", "nif", "nis", "ai",
            "email_entreprise", "telephone_fixe", "site_web",
        )},
        "items": [], "total_ht": "", "total_taxes": "", "total_ttc": "",
        "observations": "", "trace_id": "NG-" + uuid4().hex.upper(),
        "statut": "BROUILLON",
    }


def validate_draft(doc: dict) -> None:
    if not isinstance(doc, dict) or doc.get("type") not in {x for xs in DOCUMENTS.values() for x in xs}:
        raise ValueError("Document invalide")
    if not isinstance(doc.get("trace_id"), str) or not doc["trace_id"].startswith("NG-"):
        raise ValueError("Identifiant de traçabilité invalide")
    if not isinstance(doc.get("items"), list) or len(doc["items"]) > 200:
        raise ValueError("Nombre de lignes incorrect")
    if doc["type"] in DOCUMENTS_REQUIRE_PARTY:
        if not isinstance(doc.get("tiers_code"), str) or not doc["tiers_code"].strip():
            raise ValueError("Code Client/Fournisseur obligatoire")
        party = {"nom": doc.get("tiers_nom", ""),
                 "adresse": doc.get("tiers_adresse", "")}
        party.update({key: doc.get("tiers_" + key, "")
                      for key in ("rc", "ai", "nif", "nis")})
        require_legal_fields(party, kind=doc["type"])
    for item in doc["items"]:
        if not isinstance(item, dict):
            raise ValueError("Ligne de document invalide")


def tracking_payload(doc: dict) -> str:
    """QR hors ligne : identifiant et empreinte, sans information personnelle."""
    validate_draft(doc)
    canonical = json.dumps(doc, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"), default=str, allow_nan=False)
    digest = sha256(canonical.encode("utf-8")).hexdigest()[:32]
    return json.dumps({
        "v": 1, "erp": "NEXTGEN", "id": doc["trace_id"],
        "type": doc["type"], "reference": str(doc.get("numero", ""))[:100],
        "date": str(doc.get("date", ""))[:20], "empreinte": digest,
        "statut": "BROUILLON",
    }, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def _safe(value: object) -> str:
    return str(value if value is not None else "").encode("latin-1", "replace").decode("latin-1")[:250]


def _verified_logo(logo_path: str | bytes | None) -> str | bytes | None:
    """Un logo absent ou endommagé ne doit jamais empêcher un export."""
    if not logo_path:
        return None
    from pathlib import Path
    from PIL import Image, UnidentifiedImageError
    try:
        if isinstance(logo_path, bytes):
            if len(logo_path) > 4 * 1024 * 1024:
                return None
            with Image.open(BytesIO(logo_path)) as picture:
                if picture.width < 400 or picture.height < 200:
                    return None
                picture.verify()
            return logo_path
        path = Path(logo_path)
        if not path.is_file():
            return None
        with Image.open(path) as picture:
            picture.verify()
        return str(path)
    except (UnidentifiedImageError, OSError, ValueError, TypeError):
        return None


def _draw_qr_vector(pdf, doc: dict, x: float, y: float, size: float = 36) -> None:
    """Dessine un QR vectoriel à modules carrés, indépendant du codec image."""
    import qrcode
    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
    code.add_data(tracking_payload(doc))
    code.make(fit=True)
    matrix = code.get_matrix()
    step = size / len(matrix)
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(x, y, size, size, style="F")
    pdf.set_fill_color(0, 0, 0)
    for row_no, row in enumerate(matrix):
        for col_no, filled in enumerate(row):
            if filled:
                pdf.rect(x + col_no * step, y + row_no * step,
                         step + 0.01, step + 0.01, style="F")


def export_pdf(doc: dict, logo_path: str | bytes | None = None) -> bytes:
    """PDF harmonisé NEXTGEN, brouillon non émis et QR hors ligne."""
    validate_draft(doc)
    from modules.documents.calculations import normalize_financial_export
    doc = normalize_financial_export(doc)
    from modules.documents.layout_nextgen import render_pdf
    return render_pdf(
        doc, _verified_logo(logo_path),
        company=COMPANY, address=ADDRESS, rc=RC, nif=NIF, email=EMAIL,
        tracking_payload=tracking_payload, draw_qr=_draw_qr_vector,
    )


def export_docx(doc: dict, logo_path: str | bytes | None = None) -> bytes:
    validate_draft(doc)
    from modules.documents.calculations import normalize_financial_export
    doc = normalize_financial_export(doc)
    from docx import Document
    from docx.shared import Cm, Pt, RGBColor
    from modules.documents.branding_images import branded_images
    document = Document()
    sec = document.sections[0]
    sec.top_margin = Cm(5.3)
    sec.bottom_margin = Cm(3.4)
    sec.left_margin = Cm(1.1)
    sec.right_margin = Cm(1.1)
    sec.header_distance = Cm(0)
    sec.footer_distance = Cm(0.25)
    header_png, footer_png = branded_images(_verified_logo(logo_path))
    header = sec.header.paragraphs[0]
    header.add_run().add_picture(BytesIO(header_png), width=Cm(18.8))
    document.add_heading(doc["type"].upper(), 0)
    p = document.add_paragraph("BROUILLON - NON VALABLE / NON EMIS")
    p.runs[0].font.color.rgb = RGBColor(190, 37, 38)
    from modules.documents.party_identity import (
        PARTY_LABELS, configured_company, normalize_party,
    )
    from modules.documents.pdf_presentation import (
        amount_in_words, format_money, has_value,
    )
    for label, key in (("N°", "numero"), ("Date", "date"), ("Objet", "objet")):
        if not has_value(doc.get(key)):
            continue
        paragraph = document.add_paragraph()
        paragraph.add_run(label + " : ").bold = True
        paragraph.add_run(str(doc.get(key, "")))
    # Aligner les exports Word et PDF sur la même identité juridique.
    document.add_heading("NEXTGEN", level=2)
    for label, value in configured_company():
        line = document.add_paragraph()
        line.add_run(label + " : ").bold = True
        line.add_run(value)
    from modules.documents.prefill import SUPPLIER_TYPES, CLIENT_TYPES
    kind = doc.get("type", "")
    if kind in SUPPLIER_TYPES or kind in CLIENT_TYPES:
        if kind in DOCUMENTS_REQUIRE_PARTY:
            line = document.add_paragraph()
            label = "Code Fournisseur" if kind in SUPPLIER_TYPES else "Code Client"
            line.add_run(label + " : ").bold = True
            line.add_run(str(doc.get("tiers_code", "")))
        party = {"nom": doc.get("tiers_nom", ""), "adresse": doc.get("tiers_adresse", "")}
        party.update({key: doc.get("tiers_" + key, "") for _, key, _ in PARTY_LABELS
                      if key not in ("nom", "adresse")})
        document.add_heading(
            "Fournisseur" if kind in SUPPLIER_TYPES else "Client",
            level=2,
        )
        for label, value in normalize_party(party):
            line = document.add_paragraph()
            line.add_run(label + " : ").bold = True
            line.add_run(value)
    from modules.documents.layout_nextgen import columns_for, signature_labels, FINANCIAL_KINDS
    columns = columns_for(doc["type"])
    table = document.add_table(rows=1, cols=len(columns))
    table.style = "Table Grid"
    for cell, (_, value) in zip(table.rows[0].cells, columns):
        cell.text = value
    for item in doc["items"]:
        for cell, (key, _) in zip(table.add_row().cells, columns):
            cell.text = str(item.get(key, ""))
    if doc["type"] in FINANCIAL_KINDS:
        tax_name = "TVA" if doc["type"] in FISCAL else "Taxes"
        for label, key in (("Total HT", "total_ht"), (tax_name, "total_taxes"),
                           ("Total TTC", "total_ttc")):
            if has_value(doc.get(key)):
                document.add_paragraph(f"{label} : {format_money(doc[key])} DZD")
        if doc["type"] in FISCAL and has_value(doc.get("total_ttc")):
            document.add_paragraph("Arrêté le présent document à : "
                                   + amount_in_words(doc["total_ttc"]))
    if has_value(doc.get("observations")):
        document.add_paragraph("Observations : " + str(doc["observations"]))
    import qrcode
    qr = qrcode.make(tracking_payload(doc))
    image = BytesIO()
    qr.save(image, format="PNG")
    image.seek(0)
    document.add_picture(image, width=Cm(3))
    document.add_paragraph("Identifiant QR : " + doc["trace_id"])
    for label in signature_labels(doc["type"]):
        document.add_paragraph(label + " : __________________________")
    foot = sec.footer.paragraphs[0]
    foot.add_run().add_picture(BytesIO(footer_png), width=Cm(18.8))
    out = BytesIO()
    document.save(out)
    return out.getvalue()


def show_documents_page():
    st.title("Documents administratifs NEXTGEN")
    show_context_help(st, "documents.edition")
    st.caption("20 modèles administratifs + fiches techniques et FDS - exports PDF/DOCX sans écriture Supabase")
    st.warning("Aucune pièce officielle n'est émise ici. Le QR fournit un identifiant unique, pas encore un suivi en ligne.")
    group = st.selectbox("Module", list(DOCUMENTS) + ["Fiches produits"], key="doc_group", help=field_help("Module", module="documents"))
    if group == "Fiches produits":
        from modules.documents.product_sheets import show_product_sheets_page
        show_product_sheets_page()
        return
    with st.expander("Imprimer une opération ERP enregistrée (copie interne)", expanded=False):
        st.caption("OF, BL, BR, factures et commandes : consultation par référence exacte. "
                   "Aucune écriture en base ; les factures restent NON VALABLES fiscalement.")
        from modules.documents.erp_print import (
            KINDS, OperationPrintError, load_operation_snapshot, render_operation_pdf,
        )
        operation_kind = st.selectbox("Opération enregistrée", list(KINDS),
                                      key="ng_operation_print_kind")
        operation_id = st.text_input("Référence exacte de l'opération",
                                     key="ng_operation_print_id", max_chars=128)
        operation_format = st.selectbox(
            "Format de la copie", ["PDF", "Excel", "CSV"],
            key="ng_operation_print_format",
        )
        if st.button("Préparer l'export de l'opération", key="ng_operation_print_load"):
            try:
                from modules.documents.runtime_provenance import (
                    require_document_runtime, fresh_copy_title,
                )
                require_document_runtime()
                snapshot = load_operation_snapshot(operation_kind, operation_id.strip())
                from core.export_formats import build_export, export_filename
                if operation_format == "PDF":
                    payload, mime, ext = render_operation_pdf(snapshot), "application/pdf", "pdf"
                else:
                    # Les lignes sont exportées telles qu'enregistrées, sans reconstitution
                    # fiscale ; identité et totaux de la pièce conservés dans le fichier.
                    total_text = " | ".join(
                        f"{key}: {value}" for key, value in snapshot["totals"])
                    rows = [
                        {"document_erp": snapshot["id"], "date": snapshot["date"],
                         "tiers": snapshot["partner"], **line,
                         "totaux_enregistres": total_text}
                        for line in snapshot["lines"]
                    ]
                    fields = ["document_erp", "date", "tiers", "reference",
                              "designation", "unite", "quantite", "prix_unitaire",
                              "total_ht", "lot", "totaux_enregistres"]
                    payload, mime, ext = build_export(
                        rows, fields,
                        fmt="xlsx" if operation_format == "Excel" else "csv",
                        title=f"Copie {snapshot['kind']} — {snapshot['id']}",
                        warning=snapshot["warning"],
                    )
            except (OperationPrintError, PermissionError, ValueError, RuntimeError,
                    ImportError, TypeError, KeyError) as exc:
                from modules.documents.error_messages import show_document_error
                show_document_error(st, exc, action="export")
            else:
                st.caption(f"ERP-072 : moteur vérifié. Source ERP : {snapshot['source']} / {snapshot['id']}. "
                           "Copie de consultation non émise et non signée.")
                st.download_button(
                    f"Télécharger {operation_format} — copie interne", payload,
                    file_name=export_filename(fresh_copy_title(snapshot["id"]), ext),
                    mime=mime, key="ng_operation_print_download",
                )
    kind = st.selectbox("Type de document", DOCUMENTS[group], key="doc_kind", help=field_help("Type de document", module="documents"))
    doc_key = "nextgen_doc_draft"
    if st.session_state.get("nextgen_doc_type") != kind:
        for widget_key in list(st.session_state):
            if widget_key.startswith("ng_line_") or widget_key in (
                "doc_number", "doc_date", "doc_tiers", "doc_address",
                "doc_subject", "doc_lines", "ng_doc_taxes", "ng_doc_apply_vat_19", "ng_doc_auto_vat_19",
                "ng_party_choice", "ng_sku_choice", "ng_material_choice",
            ):
                st.session_state.pop(widget_key, None)
        st.session_state[doc_key] = new_draft(kind)
        st.session_state["nextgen_doc_type"] = kind
        st.session_state.pop("ng_doc_draft_action", None)
    doc = st.session_state[doc_key]
    st.subheader("Reprendre un brouillon", help=topic_help("documents.import"))
    show_context_help(st, "documents.import")
    import_file = st.file_uploader(
        "Importer un brouillon JSON exporté précédemment (300 Ko maximum)",
        type=["json"], key="ng_draft_import",
        help="Lecture locale : aucune création de pièce dans Supabase.",
    )
    if st.button("Charger le brouillon JSON", key="ng_draft_import_button",
                 disabled=import_file is None, help=field_help("Charger le brouillon JSON", module="documents")):
        from modules.documents.draft_io import read_draft_json
        try:
            imported = read_draft_json(import_file.getvalue(), kind)
        except ValueError as exc:
            st.error(str(exc))
        else:
            for state_key in list(st.session_state):
                if state_key.startswith("ng_line_") or state_key in (
                    "doc_number", "doc_date", "doc_tiers", "doc_address",
                    "doc_subject", "doc_lines", "ng_doc_taxes", "ng_doc_apply_vat_19", "ng_doc_auto_vat_19",
                ):
                    st.session_state.pop(state_key, None)
            st.session_state[doc_key] = imported
            st.success("Brouillon importé. Identifiant QR conservé.")
            st.rerun()
    # Les référentiels ne sont lus qu'à la demande, via les droits de lecture
    # serveur du service ERP (aucun accès direct avec service_role).
    from modules.documents.prefill import (
        CLIENT_TYPES, SUPPLIER_TYPES, PRODUCT_TYPES, MATERIAL_TYPES,
        list_parties, list_skus, list_materials,
        apply_party, append_sku, append_material,
    )
    with st.expander("Préremplir depuis les référentiels (lecture seule)", expanded=False):
        st.caption("Les données restent modifiables. Aucun document, tarif ou taxe n'est validé automatiquement.")
        if st.button("Charger les référentiels autorisés", key="ng_load_refs", help=field_help("Charger les référentiels autorisés", module="documents")):
            try:
                parties = list_parties(kind)
                skus = list_skus(kind)
                materials = list_materials(kind)
            except (PermissionError, ValueError, RuntimeError, OSError) as exc:
                st.session_state.pop("ng_ref_catalog", None)
                st.error("Lecture des référentiels indisponible ou non autorisée.")
            else:
                st.session_state["ng_ref_catalog"] = {
                    "type": kind, "parties": parties, "skus": skus,
                    "materials": materials
                }
        catalog = st.session_state.get("ng_ref_catalog")
        if isinstance(catalog, dict) and catalog.get("type") == kind:
            parties = catalog.get("parties", [])
            if kind in CLIENT_TYPES or kind in SUPPLIER_TYPES:
                if parties:
                    by_id = {party["id"]: party for party in parties}
                    choice = st.selectbox(
                        "Client / fournisseur",
                        options=[""] + list(by_id),
                        format_func=lambda k: "Sélectionner..." if not k else
                                    by_id[k]["nom"] + " (" + k + ")",
                        key="ng_party_choice",
                     help=field_help("Client / fournisseur", module="documents"))
                    if st.button("Reprendre les coordonnées du tiers",
                                 key="ng_apply_party", disabled=not choice, help=field_help("Reprendre les coordonnées du tiers", module="documents")):
                        st.session_state[doc_key] = apply_party(doc, by_id[choice])
                        for k in ("doc_tiers", "doc_address", "doc_tiers_code"):
                            st.session_state.pop(k, None)
                        for _, field, _ in __import__(
                            "modules.documents.party_identity",
                            fromlist=["PARTY_LABELS"]
                        ).PARTY_LABELS:
                            st.session_state.pop("ng_tiers_" + field, None)
                        st.rerun()
                else:
                    st.info("Aucun tiers actif accessible.")
            skus = catalog.get("skus", [])
            if kind in PRODUCT_TYPES:
                if skus:
                    by_sku = {sku["id"]: sku for sku in skus}
                    selected = st.selectbox(
                        "Produit / conditionnement",
                        options=[""] + list(by_sku),
                        format_func=lambda k: "Sélectionner..." if not k else
                                    by_sku[k]["designation"] + " — " + k,
                        key="ng_sku_choice",
                     help=field_help("Produit / conditionnement", module="documents"))
                    if selected:
                        st.caption(
                            "Prix catalogue indicatif : " +
                            (by_sku[selected]["prix_vente_defaut"] or "non renseigné") +
                            " DZD. Prix à saisir et confirmer manuellement."
                        )
                    if st.button("Ajouter ce SKU au brouillon", key="ng_apply_sku",
                                 disabled=not selected, help=field_help("Ajouter ce SKU au brouillon", module="documents")):
                        try:
                            st.session_state[doc_key] = append_sku(doc, by_sku[selected])
                        except ValueError as exc:
                            st.error(str(exc))
                        else:
                            for key in list(st.session_state):
                                if key.startswith("ng_line_") and key != "ng_line_add" and key != "ng_line_remove":
                                    st.session_state.pop(key, None)
                            st.rerun()
                else:
                    st.info("Aucun SKU actif accessible.")
            materials = catalog.get("materials", [])
            if kind in MATERIAL_TYPES:
                if materials:
                    by_material = {m["id"]: m for m in materials}
                    selected_mp = st.selectbox(
                        "Matière première",
                        options=[""] + list(by_material),
                        format_func=lambda key: "Sélectionner..." if not key else
                                    by_material[key]["designation"] + " — " + key,
                        key="ng_material_choice",
                     help=field_help("Matière première", module="documents"))
                    if st.button("Ajouter cette matière au brouillon",
                                 key="ng_apply_material", disabled=not selected_mp, help=field_help("Ajouter cette matière au brouillon", module="documents")):
                        try:
                            st.session_state[doc_key] = append_material(
                                doc, by_material[selected_mp])
                        except ValueError as exc:
                            st.error(str(exc))
                        else:
                            for key in list(st.session_state):
                                if key.startswith("ng_line_") and key not in (
                                    "ng_line_add", "ng_line_remove"):
                                    st.session_state.pop(key, None)
                            st.rerun()
                else:
                    st.info("Aucune matière première active accessible.")
    doc["numero"] = st.text_input("Numéro / référence", value=doc["numero"], key="doc_number", help=field_help("Numéro / référence", module="documents"))
    doc["date"] = str(st.date_input("Date", value=date.fromisoformat(doc["date"]), key="doc_date", help=field_help("Date", module="documents")))
    doc["tiers_nom"] = st.text_input("Client / fournisseur / service", value=doc["tiers_nom"], key="doc_tiers", help=field_help("Client / fournisseur / service", module="documents"))
    if kind in DOCUMENTS_REQUIRE_PARTY:
        doc["tiers_code"] = st.text_input(
            "Code Fournisseur *" if "fournisseur" in kind.lower()
            else "Code Client *",
            value=doc.get("tiers_code", ""), key="doc_tiers_code")
    doc["tiers_adresse"] = st.text_input("Adresse de Facturation", value=doc["tiers_adresse"], key="doc_address", help=field_help("Adresse", module="documents"))
    from modules.documents.party_identity import PARTY_LABELS
    from modules.documents.prefill import CLIENT_TYPES, SUPPLIER_TYPES
    if kind in CLIENT_TYPES or kind in SUPPLIER_TYPES:
        with st.expander("Coordonnées et identifiants légaux du tiers", expanded=False):
            st.caption(
                "RC, NIF, NIS et AI : saisir uniquement les numéros communiqués "
                "par le client ou fournisseur. Ces six informations sont obligatoires avant export."
            )
            for label, field, _ in PARTY_LABELS:
                if field in ("nom", "adresse"):
                    continue
                doc["tiers_" + field] = st.text_input(
                    label, value=str(doc.get("tiers_" + field) or ""),
                    key="ng_tiers_" + field,
                )
    doc["objet"] = st.text_input("Objet", value=doc["objet"], key="doc_subject", help=field_help("Objet", module="documents"))
    from modules.documents.layout_nextgen import columns_for, FINANCIAL_KINDS
    columns = columns_for(kind)
    if not doc["items"]:
        doc["items"] = [{key: "" for key, _ in columns}]
    st.subheader("Lignes", help=topic_help("documents.lignes"))
    show_context_help(st, "documents.lignes")
    st.caption("Saisie simplifiée, sans composant DataFrame.")
    actions = st.columns(2)
    if actions[0].button("➕ Ajouter une ligne", key="ng_line_add"):
        if len(doc["items"]) < 200:
            doc["items"].append({key: "" for key, _ in columns})
        st.rerun()
    if actions[1].button("➖ Supprimer la dernière ligne", key="ng_line_remove",
                         disabled=len(doc["items"]) <= 1):
        last = len(doc["items"]) - 1
        for field, _ in columns:
            st.session_state.pop(f"ng_line_{last}_{field}", None)
        doc["items"].pop()
        st.rerun()
    updated = []
    for index, item in enumerate(doc["items"]):
        with st.expander(f"Ligne {index + 1}", expanded=index == 0):
            groups = st.columns(2)
            values = {}
            for col_index, (field, label) in enumerate(columns):
                if kind in FINANCIAL_KINDS and field == "total_ht":
                    continue  # colonne dérivée ; jamais de saisie manuelle
                widget_key = f"ng_line_{index}_{field}"
                with groups[col_index % 2]:
                    values[field] = st.text_input(
                        label,
                        value=str(item.get(field, "") or ""),
                        key=widget_key,
                    )
            updated.append(values)
    doc["items"] = updated
    financial_errors = []
    if kind in FISCAL:
        st.warning("Brouillon fiscal NON ÉMIS : taux standard proposé de 19 %. "
                   "Vérifier l'éligibilité, un éventuel taux réduit ou une exonération.")
    if kind in FINANCIAL_KINDS:
        from modules.documents.calculations import calculate_financial_draft
        if kind in FISCAL and st.checkbox(
                "Appliquer la TVA normale de 19 % à cette simulation "
                "(éligibilité des lignes vérifiée)",
                value=False, key="ng_doc_apply_vat_19"):
            preview = calculate_financial_draft(doc["items"])
            if preview["total_ht"] and not preview["errors"]:
                doc["total_taxes"] = format(
                    (Decimal(preview["total_ht"]) * Decimal("0.19")).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP), "f")
                st.session_state["ng_doc_taxes"] = doc["total_taxes"]
                st.session_state["ng_doc_auto_vat_19"] = True
            else:
                st.warning("TVA à 19 % non calculable sans lignes HT valides.")
        elif kind in FISCAL and st.session_state.get("ng_doc_auto_vat_19"):
            # Ne jamais laisser une simulation fiscale implicite après
            # désactivation explicite du taux standard.
            doc["total_taxes"] = ""
            st.session_state["ng_doc_taxes"] = ""
            st.session_state["ng_doc_auto_vat_19"] = False
        doc["total_taxes"] = st.text_input(
            "Montant des taxes validé, en DZD (laisser vide si inconnu)",
            value=str(doc.get("total_taxes") or ""), key="ng_doc_taxes",
         help=field_help("Montant des taxes validé, en DZD (laisser vide si inconnu)", module="documents"))
        result = calculate_financial_draft(doc["items"], doc["total_taxes"])
        doc["items"] = result["items"]
        doc["total_ht"] = result["total_ht"]
        doc["total_ttc"] = result["total_ttc"]
        financial_errors = result["errors"]
        for error in financial_errors:
            st.error(error)
        if doc["total_ht"]:
            st.metric("Total HT calculé", f'{doc["total_ht"]} DZD')
        else:
            st.caption("Total HT indisponible tant que les lignes ne sont pas complètes.")
        if doc["total_ttc"]:
            st.metric("Total TTC (taxes saisies)", f'{doc["total_ttc"]} DZD')
        else:
            st.caption("Total TTC non calculé sans montant de taxes validé.")
        st.caption("Aucun taux fiscal calculé automatiquement ; brouillon non émis.")
    doc["observations"] = st.text_area("Observations", value=doc["observations"], help=field_help("Observations", module="documents"))
    st.code(doc["trace_id"], language=None)
    from modules.documents.trace_integrity import draft_sha256
    try:
        fingerprint = draft_sha256(doc)
    except ValueError:
        st.caption("Empreinte SHA-256 indisponible : renseigner un brouillon valide.")
    else:
        st.caption("Empreinte SHA-256 locale (sans preuve d'émission ou de certification) :")
        st.code(fingerprint, language=None)
    st.subheader("Identité visuelle", help=topic_help("documents.logo"))
    show_context_help(st, "documents.logo")
    st.caption("Logo officiel HD NEXTGEN installé par défaut (2048 × 868 pixels).")
    uploaded_logo = st.file_uploader(
        "Logo officiel haute définition (JPG ou PNG, 4 Mo maximum)",
        type=["jpg", "jpeg", "png"], key="ng_brand_logo_upload",
        help="Utilisé uniquement pour les exports de cette session ; aucune écriture Supabase.",
    )
    logo_override = None
    if uploaded_logo is not None:
        logo_override = _verified_logo(uploaded_logo.getvalue())
        if logo_override is None:
            st.error("Image invalide : utilisez un logo d'au moins 400 × 200 pixels, inférieur à 4 Mo.")
        else:
            st.caption("Logo haute définition chargé pour les PDF et Word de cette session.")
    if financial_errors:
        st.warning("Corrige les montants avant tout export.")
        return
    try:
        logo = logo_override or "assets/nextgen_logo_hd.jpg"
        pdf = export_pdf(doc, logo)
        word = export_docx(doc, logo)
    except (ValueError, RuntimeError, ImportError) as exc:
        st.error(f"Export indisponible : {type(exc).__name__}")
        return
    st.subheader("Actions du brouillon")
    st.caption("Consulter, imprimer ou télécharger : document non émis et non signé.")
    c_view, c_print, c_pdf = st.columns(3)
    if c_view.button("👁️ Consulter", key="ng_doc_draft_view"):
        st.session_state["ng_doc_draft_action"] = "consulter"
    if c_print.button("🖨️ Imprimer", key="ng_doc_draft_print"):
        st.session_state["ng_doc_draft_action"] = "imprimer"
    c_pdf.download_button("📄 PDF", pdf, file_name=doc["trace_id"] + ".pdf",
                          mime="application/pdf", key="ng_doc_draft_pdf")
    action = st.session_state.get("ng_doc_draft_action")
    if action in ("consulter", "imprimer"):
        st.warning("BROUILLON NON ÉMIS / NON SIGNÉ — aperçu interne.")
        if callable(getattr(st, "pdf", None)):
            try:
                st.pdf(pdf, height=650)
            except Exception:
                st.caption("Lecteur PDF indisponible : utiliser 📄 PDF pour imprimer localement.")
        else:
            st.caption("Téléchargez le PDF puis ouvrez-le pour le consulter ou l'imprimer (Ctrl+P).")
        if st.button("Fermer l'aperçu", key="ng_doc_draft_close"):
            st.session_state.pop("ng_doc_draft_action", None)
            st.rerun()
    st.download_button("Exporter Word modifiable", word,
                       file_name=doc["trace_id"] + ".docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    st.download_button("Exporter JSON (brouillon)", json.dumps(doc, ensure_ascii=False, indent=2),
                       file_name=doc["trace_id"] + ".json", mime="application/json")
    # Les feuilles Excel/CSV exportent les lignes du même brouillon normalisé
    # que le PDF/DOCX : aucun total, prix ou taux ne peut être recalculé librement.
    from core.export_formats import build_export, ExportError
    try:
        from modules.documents.calculations import normalize_financial_export
        from modules.documents.layout_nextgen import columns_for
        prepared = normalize_financial_export(doc)
        fields = [name for name, _ in columns_for(doc["type"])]
        draft_rows = [
            {"numero_brouillon": doc["numero"], "trace_id": doc["trace_id"],
             **{field: row.get(field, "") for field in fields}}
            for row in prepared["items"]
        ]
        columns = ["numero_brouillon", "trace_id"] + fields
        xlsx, xlsx_mime, _ = build_export(
            draft_rows, columns, fmt="xlsx", title=f"Brouillon {doc['type']}",
            warning="BROUILLON NON ÉMIS / NON VALABLE FISCALEMENT",
        )
        csv_bytes, csv_mime, _ = build_export(
            draft_rows, columns, fmt="csv", title=f"Brouillon {doc['type']}",
            warning="BROUILLON NON ÉMIS / NON VALABLE FISCALEMENT",
        )
    except (ExportError, ValueError, KeyError, TypeError) as exc:
        st.warning("Lignes non exportables en Excel/CSV : données de brouillon incomplètes.")
    else:
        c1, c2 = st.columns(2)
        c1.download_button(
            "Exporter les lignes Excel (brouillon)", xlsx,
            file_name=doc["trace_id"] + ".xlsx", mime=xlsx_mime,
            key="ng_doc_draft_xlsx",
        )
        c2.download_button(
            "Exporter les lignes CSV (brouillon)", csv_bytes,
            file_name=doc["trace_id"] + ".csv", mime=csv_mime,
            key="ng_doc_draft_csv",
        )
