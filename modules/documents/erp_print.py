"""Impression de COPIES ERP à partir d'opérations enregistrées, lecture seule.

Ne génère jamais de facture fiscale homologuée, ne signe ni n'émet de document.
Les valeurs et taxes imprimées proviennent exclusivement des lignes persistées.
Chaque lecture réutilise le contrôle RBAC frais de core.strict_reads.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from io import BytesIO
import re

from modules.documents.pdf_presentation import (
    amount_in_words, draw_qr, format_money, format_quantity,
    has_value, qr_payload, vat_label,
)

KINDS = {
    "Ordre de fabrication": ("ordres_fabrication", "of_id", None, None),
    "Bon de livraison": ("bons_livraison", "bl_id", "lignes_bons_livraison", "bl_id"),
    "Facture (aperçu interne)": ("factures", "facture_id", "lignes_facture", "facture_id"),
    "Bon de réception": ("bons_reception", "bon_reception_id", "lignes_bons_reception", "bon_reception_id"),
    "Commande client": ("commandes_ventes", "commande_vente_id", "lignes_commande_ventes", "commande_vente_id"),
    "Commande fournisseur": ("commandes_achats", "commande_achat_id", "lignes_achats", "commande_achat_id"),
    "Facture fournisseur (aperçu interne)": (
        "factures_fournisseurs", "facture_fournisseur_id",
        "lignes_factures_fournisseurs", "facture_fournisseur_id"),
    "Devis commercial": ("devis", "devis_id", "lignes_devis", "devis_id"),
}
_IDENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}\Z")


class OperationPrintError(ValueError):
    """Dossier documentaire non vérifiable."""


class IncompletePartyError(OperationPrintError):
    """Identité incomplète constatée après lecture autorisée du tiers."""

    def __init__(self, role, code, missing, kind):
        self.role = role
        self.code = code
        self.missing = tuple(missing)
        super().__init__(f"{kind} : informations légales obligatoires absentes : "
                         + ", ".join(self.missing))


def _amount(value: object, *, allow_null: bool = True) -> str:
    if value is None and allow_null:
        return ""
    if isinstance(value, bool):
        raise OperationPrintError("Montant invalide")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise OperationPrintError("Montant invalide") from exc
    if not n.is_finite() or n < 0 or n >= Decimal("1e15"):
        raise OperationPrintError("Montant invalide")
    return format(n, "f")


def _day(value: object) -> str:
    if not isinstance(value, str) or len(value) < 10:
        raise OperationPrintError("Date du document absente")
    try:
        return date.fromisoformat(value[:10]).isoformat()
    except ValueError as exc:
        raise OperationPrintError("Date du document invalide") from exc


def _single(reader, table: str, key: str, value: str) -> dict:
    records = reader(table, equal_column=key, equal_value=value, max_rows=2)
    if not isinstance(records, list) or len(records) != 1 or not isinstance(records[0], dict):
        raise OperationPrintError("Dossier absent ou ambigu")
    if records[0].get(key) != value:
        raise OperationPrintError("Référence de dossier incohérente")
    return records[0]


def _lines(reader, table: str, key: str, value: str) -> list[dict]:
    records = reader(table, equal_column=key, equal_value=value, max_rows=200)
    if not isinstance(records, list) or not records or len(records) > 200 or any(
        not isinstance(x, dict) or x.get(key) != value for x in records
    ):
        raise OperationPrintError("Lignes absentes ou incohérentes")
    return records


def load_operation_snapshot(kind: str, identifier: str, *, reader=None) -> dict:
    """Résout une opération existante ; aucun montant fiscal n'est recalculé."""
    if kind not in KINDS or not isinstance(identifier, str) or not _IDENT.fullmatch(identifier):
        raise OperationPrintError("Type ou référence non valide")
    if reader is None:
        from core.strict_reads import fetch_data_strict
        reader = fetch_data_strict
    table, pk, line_table, foreign_key = KINDS[kind]
    header = _single(reader, table, pk, identifier)
    source_lines = (_lines(reader, line_table, foreign_key, identifier)
                    if line_table else [])
    meta: list[tuple[str, str]] = []
    totals: list[tuple[str, str]] = []
    partner = ""
    party_record = None
    party_role = ""
    if kind == "Ordre de fabrication":
        source_lines = [{
            "sku_id": header.get("sku_id"),
            "quantite": header.get("quantite_prevue"),
        }]
        meta = [
            ("Produit", str(header.get("pf_id") or "")),
            ("Recette", str(header.get("recette_id") or "")),
            ("Statut", str(header.get("statut") or "")),
            ("Quantité produite", _amount(header.get("quantite_produite"))),
            ("Notes", str(header.get("notes") or "")),
        ]
        doc_date = header.get("date_planification")
    elif kind == "Devis commercial":
        client_id = header.get("client_id")
        if not isinstance(client_id, str) or not client_id:
            raise OperationPrintError("Client de devis non rattaché")
        client = _single(reader, "clients", "client_id", client_id)
        partner = str(client.get("nom") or client_id)
        party_record, party_role = client, "CLIENT"
        meta = [
            ("Client", partner), ("Code Client", client_id),
            ("Statut du devis", str(header.get("statut") or "")),
            ("Commercial (référence)", str(header.get("commercial_id") or "")),
            ("Validité", str(header.get("validite") or "")),
        ]
        doc_date = header.get("date")
    elif kind in ("Bon de livraison", "Commande client"):
        order = (header if kind == "Commande client" else
                 _single(reader, "commandes_ventes", "commande_vente_id",
                         str(header.get("commande_vente_id") or "")))
        client_id = order.get("client_id")
        if not isinstance(client_id, str) or not client_id:
            raise OperationPrintError("Client non rattaché")
        client = _single(reader, "clients", "client_id", client_id)
        partner = str(client.get("nom") or client_id)
        party_record, party_role = client, "CLIENT"
        meta = [("Client", partner), ("Code Client", client_id), ("Commande", str(order.get("commande_vente_id") or "")),
                ("Statut", str(header.get("statut") or ""))]
        if kind == "Bon de livraison":
            meta.extend([("Transporteur", str(header.get("transporteur") or "")),
                         ("Zone", str(header.get("zone") or ""))])
        doc_date = header.get("date")
    elif kind == "Facture (aperçu interne)":
        client_id = header.get("client_id")
        if not isinstance(client_id, str) or not client_id:
            raise OperationPrintError("Client non rattaché")
        client = _single(reader, "clients", "client_id", client_id)
        partner = str(client.get("nom") or client_id)
        party_record, party_role = client, "CLIENT"
        meta = [("Client", partner), ("Code Client", client_id), ("Statut ERP", str(header.get("statut") or "")),
                ("Type ERP", str(header.get("type_facture") or "")),
                ("Commande", str(header.get("commande_vente_id") or ""))]
        totals = [
            ("Total HT", _amount(header.get("montant_ht"))),
            (vat_label(ht=header.get("montant_ht"), vat=header.get("montant_tva")), _amount(header.get("montant_tva"))),
            ("Timbre", _amount(header.get("montant_timbre"))),
            ("Total TTC", _amount(header.get("montant_ttc"))),
        ]
        doc_date = header.get("date")
    elif kind == "Facture fournisseur (aperçu interne)":
        order_id = header.get("commande_achat_id")
        if not isinstance(order_id, str) or not order_id:
            raise OperationPrintError("Commande fournisseur absente")
        order = _single(reader, "commandes_achats", "commande_achat_id", order_id)
        supplier_id = header.get("fournisseur_id")
        if not isinstance(supplier_id, str) or not supplier_id or order.get("fournisseur_id") != supplier_id:
            raise OperationPrintError("Fournisseur facture/commande incohérent")
        supplier = _single(reader, "fournisseurs", "fournisseur_id", supplier_id)
        partner = str(supplier.get("nom") or supplier_id)
        party_record, party_role = supplier, "FOURNISSEUR"
        meta = [
            ("Fournisseur", partner),
            ("Commande fournisseur", order_id),
            ("Référence facture fournisseur", str(header.get("reference_facture_fournisseur") or "")),
            ("Statut paiement", str(header.get("statut_paiement") or "")),
            ("Taux TVA", _amount(header.get("taux_tva"))),
        ]
        totals = [
            ("Total HT enregistré", _amount(header.get("montant_ht"))),
            (vat_label(rate=header.get("taux_tva"), ht=header.get("montant_ht"), vat=header.get("montant_tva")), _amount(header.get("montant_tva"))),
            ("Total TTC enregistré", _amount(header.get("montant_ttc"))),
        ]
        doc_date = header.get("date")
    else:
        order = (header if kind == "Commande fournisseur" else
                 _single(reader, "commandes_achats", "commande_achat_id",
                         str(header.get("commande_achat_id") or "")))
        supplier_id = order.get("fournisseur_id")
        if not isinstance(supplier_id, str) or not supplier_id:
            raise OperationPrintError("Fournisseur non rattaché")
        supplier = _single(reader, "fournisseurs", "fournisseur_id", supplier_id)
        partner = str(supplier.get("nom") or supplier_id)
        party_record, party_role = supplier, "FOURNISSEUR"
        meta = [("Fournisseur", partner), ("Code Fournisseur", supplier_id),
                ("Commande", str(order.get("commande_achat_id") or "")),
                ("Statut", str(header.get("statut") or ""))]
        if kind == "Bon de réception":
            meta.append(("Contrôle conformité", str(header.get("controle_conformite") or "")))
            doc_date = header.get("date_reception")
        else:
            totals = [("Total", _amount(header.get("montant_total_local")))]
            doc_date = header.get("date_commande")
    lines = []
    for row in source_lines:
        sku_id = row.get("sku_id")
        mp_id = row.get("mp_id")
        if kind == "Facture fournisseur (aperçu interne)":
            # mp_id_ou_service peut désigner une prestation : ne jamais prétendre
            # que chaque ligne est une matière première ou inventer une unité.
            article = row.get("mp_id_ou_service")
            if not isinstance(article, str) or not article.strip():
                raise OperationPrintError("Article ou prestation de facture absent")
            designation, unit = article, ""
        else:
            article = sku_id or mp_id
            if not isinstance(article, str) or not article:
                raise OperationPrintError("Article de ligne absent")
            if sku_id:
                sku = _single(reader, "sku_conditionnement", "sku_id", sku_id)
                product = _single(reader, "produits", "pf_id", str(sku.get("pf_id") or ""))
                designation = f"{product.get('nom') or sku_id} — {sku.get('format') or ''}"
                unit = str(sku.get("unite_vente") or "")
            else:
                material = _single(reader, "matieres_premieres", "mp_id", mp_id)
                designation = str(material.get("nom") or mp_id)
                unit = str(material.get("unite_stock") or "")
                if kind == "Commande fournisseur":
                    # Une commande conserve son unité historique dans la ligne.
                    # Ne pas substituer l'unité actuelle si elle a changé depuis.
                    recorded_unit = row.get("unite_cond")
                    if isinstance(recorded_unit, str) and recorded_unit.strip():
                        unit = recorded_unit.strip()
        if kind == "Bon de livraison":
            qty = row.get("quantite_livree")
        elif kind == "Bon de réception":
            qty = row.get("quantite_recue")
        elif kind == "Commande fournisseur":
            qty = row.get("qte_totale")
        else:
            qty = row.get("quantite")
        discount = row.get("remise_ligne") if kind == "Facture (aperçu interne)" else None
        if discount is not None and Decimal(_amount(discount)) != 0:
            designation += f" (remise : {_amount(discount)})"
        if kind == "Devis commercial":
            rate = row.get("remise_pct")
            if rate is not None:
                parsed_rate = Decimal(_amount(rate))
                if parsed_rate > Decimal("100"):
                    raise OperationPrintError("Remise de devis hors limites")
                designation += f" (remise : {_amount(rate)} %)"
        line_total = _amount(
            row.get("total_ligne_ht") if kind == "Facture (aperçu interne)"
            else row.get("total_ht") if kind == "Facture fournisseur (aperçu interne)"
            else row.get("total_devise") if kind == "Commande fournisseur" else None)
        if (not line_total and kind == "Commande client"
                and row.get("prix_unitaire") is not None):
            # Calcul indicatif de commande client à partir des quantités/prix ERP.
            # Aucun calcul de taxe, aucune écriture dans la base.
            subtotal = Decimal(_amount(qty, allow_null=False)) * Decimal(
                _amount(row["prix_unitaire"], allow_null=False))
            
            line_total = format(subtotal.quantize(Decimal("0.01")), "f")
        lines.append({
            "reference": article, "designation": designation, "unite": unit,
            "quantite": _amount(qty, allow_null=False),
            "prix_unitaire": _amount(row.get("prix_unitaire")),
            "total_ht": line_total,
            "lot": str(row.get("lot_id") or row.get("lot_attribue_id") or ""),
        })
    if not lines or len(lines) > 200:
        raise OperationPrintError("Lignes d'opération invalides")
    if kind == "Commande client" and all(
            has_value(line.get("total_ht")) for line in lines):
        total = sum((Decimal(line["total_ht"]) for line in lines), Decimal("0"))
        totals = [("Total HT", format(total, "f"))]
    from modules.documents.party_identity import normalize_party
    from modules.documents.legal_identity import (
        DOCUMENTS_REQUIRE_PARTY, missing_legal_fields,
    )
    if kind in DOCUMENTS_REQUIRE_PARTY:
        missing = missing_legal_fields(party_record)
        if missing:
            code_key = "fournisseur_id" if party_role == "FOURNISSEUR" else "client_id"
            raise IncompletePartyError(party_role, (party_record or {}).get(code_key),
                                       missing, kind)
    return {
        "kind": kind, "id": identifier, "date": _day(doc_date),
        "partner": partner, "meta": meta, "totals": totals, "lines": lines,
        "party_fields": normalize_party(party_record) if party_record is not None else [],
        "party_role": party_role,
        "currency": (
            str(header.get("devise") or "DZD").strip().upper()
            if kind == "Commande fournisseur" else "DZD"
        ),
        "source": table, "warning": (
            "APERÇU INTERNE - NON VALABLE FISCALEMENT / NON ÉMIS"
            if kind in ("Facture (aperçu interne)", "Facture fournisseur (aperçu interne)")
            else "COPIE DE CONSULTATION - NON SIGNÉE / NON ÉMISE"
        ),
    }


def render_operation_pdf(snapshot: dict) -> bytes:
    """Copie A4 : données présentes seulement, QR de repérage et aucune émission."""
    from pathlib import Path
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos
    from modules.documents.branding_images import branded_images
    from modules.documents.party_identity import (
        NAVY, GREEN, PALE, configured_company, draw_party_panels,
        pdf_safe, wrap_pdf_text, wrap_table_cell_text, draw_table_cell_text,
    )

    if not isinstance(snapshot, dict) or snapshot.get("kind") not in KINDS:
        raise OperationPrintError("Dossier d'impression invalide")
    if not isinstance(snapshot.get("lines"), list) or not 1 <= len(snapshot["lines"]) <= 200:
        raise OperationPrintError("Lignes d'impression invalides")

    logo = Path("assets/nextgen_logo_hd.jpg")
    header_png, footer_png = branded_images(str(logo) if logo.is_file() else None)

    class OperationPDF(FPDF):
        def header(self):
            self.image(BytesIO(header_png), x=0, y=0, w=210, h=46.2)

        def footer(self):
            self.image(BytesIO(footer_png), x=0, y=268, w=210, h=24.36)
            self.set_y(-8)
            self.set_font("Helvetica", "", 7)
            self.set_text_color(*NAVY)
            self.cell(190, 5, f"Page {self.page_no()}/{{nb}}", align="R")

    pdf = OperationPDF(format="A4", unit="mm")
    pdf.set_creator("NEXTGEN ERP-072 - moteur des copies internes")
    pdf.single_page = True
    pdf.alias_nb_pages()
    # Une pièce opérationnelle doit être intégralement imprimable sur une
    # seule page A4 : jamais de nouvelle page silencieuse.
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    pdf.set_y(49)

    def ensure_height(height: float, *, extra_margin: float = 0) -> None:
        if pdf.get_y() + height + extra_margin > 257:
            raise OperationPrintError(
                "Document trop volumineux pour une seule page A4 : "
                "réduire le nombre de lignes ou les informations affichées"
            )

    # Bandeau titre cohérent avec les autres documents NEXTGEN.
    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(190, 11, pdf_safe(snapshot["kind"]).upper(),
             align="C", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(175, 32, 40)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.multi_cell(190, 5, pdf_safe(snapshot["warning"]),
                   align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    pdf.set_fill_color(*PALE)
    pdf.set_text_color(*NAVY)
    pdf.set_font("Helvetica", "B", 9)
    reference_lines = wrap_pdf_text(
        pdf, f"Référence : {snapshot['id']}     |     Date : {snapshot['date']}", 186)
    pdf.multi_cell(190, max(5, 8 / len(reference_lines)),
                   "\n".join(reference_lines), fill=True,
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    counterpart = snapshot.get("party_fields")
    if isinstance(counterpart, list) and counterpart:
        issuer = configured_company()
        if snapshot["kind"] == "Facture fournisseur (aperçu interne)":
            # L'original vient du fournisseur : ne jamais présenter NEXTGEN
            # comme émetteur de cette facture tierce.
            draw_party_panels(pdf, "FOURNISSEUR", counterpart,
                              "NEXTGEN", issuer)
        else:
            title = "FOURNISSEUR" if snapshot.get("party_role") == "FOURNISSEUR" else "CLIENT"
            draw_party_panels(pdf, "NEXTGEN", issuer, title, counterpart)
        if pdf.page_no() != 1:
            raise OperationPrintError(
                "Identité du tiers trop volumineuse pour une seule page A4"
            )

    # Metadata opérationnelles, sans redoubler la raison sociale du tiers.
    metadata = [(label, value) for label, value in snapshot["meta"]
                if label not in ("Client", "Fournisseur") and has_value(value)]
    if metadata:
        ensure_height(9)
        pdf.set_fill_color(*PALE)
        pdf.set_text_color(*NAVY)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(190, 7, "Informations de l'opération",
                 fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 8)
        for label, value in metadata:
            lines = wrap_pdf_text(pdf, f"{label} : {value}", 186)
            for line in lines:
                ensure_height(5)
                pdf.cell(190, 4.5, line,
                         new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(3)

    currency = pdf_safe(snapshot.get("currency") or "DZD")
    logistical = snapshot["kind"] in (
        "Ordre de fabrication", "Bon de livraison", "Bon de réception",
    )
    columns = [
        ("reference", "Référence"), ("designation", "Désignation"),
        ("unite", "Unité"), ("quantite", "Qté"),
    ]
    if not logistical:
        columns.extend((("prix_unitaire", f"P.U. {currency}"),
                        ("total_ht", f"Total HT {currency}")))
    # Ne pas réserver de colonne pour une information absente de toute la pièce.
    columns = [(key, label) for key, label in columns
               if key in ("reference", "designation", "quantite")
               or any(has_value(row.get(key)) for row in snapshot["lines"])]
    fixed = {"reference": 38, "unite": 18, "quantite": 19,
             "prix_unitaire": 27, "total_ht": 31}
    designation_width = 190 - sum(fixed[key] for key, _ in columns
                                  if key != "designation")
    widths = [designation_width if key == "designation" else fixed[key]
              for key, _ in columns]
    headings = [label for _, label in columns]

    def table_header() -> None:
        ensure_height(9)
        pdf.set_x(10)
        pdf.set_fill_color(*NAVY)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 7.6)
        for width, title in zip(widths, headings):
            pdf.cell(width, 8, pdf_safe(title), border=1, fill=True)
        pdf.ln(8)
        pdf.set_text_color(*NAVY)

    table_header()
    for index, item in enumerate(snapshot["lines"]):
        if not isinstance(item, dict):
            raise OperationPrintError("Ligne d'impression invalide")
        values = []
        for key, _ in columns:
            value = item.get(key, "")
            if has_value(value) and key in ("prix_unitaire", "total_ht"):
                value = format_money(value)
            elif has_value(value) and key == "quantite":
                value = format_quantity(value)
            values.append(value)
        pdf.set_font("Helvetica", "", 7.5)
        wrapped = [wrap_table_cell_text(pdf, v, width)
                   for width, v in zip(widths, values)]
        row_height = max(8, max(len(lines) for lines in wrapped) * 4.1 + 2)
        if row_height > 185:
            raise OperationPrintError("Ligne trop longue pour l'impression A4")
        if pdf.get_y() + row_height > 255:
            raise OperationPrintError(
                "Tableau trop long pour une seule page A4 : réduire les lignes"
            )

        row_y = pdf.get_y()
        fill = index % 2 == 1
        if fill:
            pdf.set_fill_color(*PALE)
        x = 10
        for col, (width, lines) in enumerate(zip(widths, wrapped)):
            pdf.rect(x, row_y, width, row_height, style="DF" if fill else "D")
            draw_table_cell_text(
                pdf, lines, x=x, y=row_y, width=width,
                height=row_height, line_height=4.1,
                align="R" if columns[col][0] in (
                    "quantite", "prix_unitaire", "total_ht") else "L",
            )
            x += width
        pdf.set_xy(10, row_y + row_height)
        if item.get("lot"):
            pdf.set_font("Helvetica", "I", 7.1)
            lot_lines = wrap_pdf_text(pdf, f"Lot : {item['lot']}", 186)
            for lot_line in lot_lines:
                ensure_height(5)
                pdf.cell(190, 4.5, lot_line,
                         new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.ln(4)
    # Le QR et les totaux partagent la même bande horizontale.
    # À gauche : QR 28 mm ; à droite : totaux (à partir de x=82).
    # Cela évite la page 2 qui ne contenait que le QR et la mention.
    summary_y = pdf.get_y()
    qr_size = 28
    qr_bottom = summary_y + 38
    if qr_bottom > 256:
        raise OperationPrintError(
            "Espace insuffisant pour le QR sur une seule page A4"
        )
    draw_qr(pdf, qr_payload(snapshot), x=12, y=summary_y, size=qr_size)
    pdf.set_xy(11, summary_y + 29)
    pdf.set_font("Helvetica", "", 6.7)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(65, 3.6, "QR de repérage ERP - copie non émise",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(summary_y)
    pdf.set_text_color(*NAVY)
    for label, value in snapshot["totals"]:
        if not has_value(value):
            continue
        formatted = format_money(value) + " " + currency
        line_text = f"{label} : {formatted}"
        pdf.set_font("Helvetica", "B", 8.5)
        prepared = wrap_pdf_text(pdf, line_text, 115)
        height = max(8, 4.6 * len(prepared) + 2)
        ensure_height(height + 1)
        pdf.set_x(82)
        x, y = pdf.get_x(), pdf.get_y()
        pdf.set_fill_color(*PALE)
        pdf.rect(x, y, 118, height, style="F")
        pdf.set_xy(x + 2, y + 1)
        pdf.multi_cell(114, 4.6, "\n".join(prepared), align="R")
        pdf.set_y(y + height)
    # Aucun chevauchement entre le QR gauche et le texte en lettres.
    pdf.set_y(max(pdf.get_y(), qr_bottom))
    if snapshot["kind"] in ("Facture (aperçu interne)",
                            "Facture fournisseur (aperçu interne)"):
        ttc = next((value for label, value in snapshot["totals"]
                    if label == "Total TTC" and has_value(value)), None)
        if ttc is not None:
            pdf.set_font("Helvetica", "B", 9)
            words = "Arrêté le présent document à : " + amount_in_words(ttc)
            wrapped_words = wrap_pdf_text(pdf, words, 184)
            ensure_height(6 * len(wrapped_words) + 3)
            pdf.ln(3)
            pdf.multi_cell(190, 6, "\n".join(wrapped_words),
                           new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # La mise en garde NON ÉMIS / NON VALABLE est déjà clairement inscrite
    # sous le titre. Ne pas répéter cette mention en pied de corps :
    # elle créait la page 2 pour une facture pourtant lisible sur une page.
    if pdf.get_y() > 257 or pdf.page_no() != 1:
        raise OperationPrintError("La pièce doit tenir sur une seule page A4")
    result = pdf.output()
    return bytes(result) if not isinstance(result, str) else result.encode("latin-1")
