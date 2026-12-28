"""
Interface utilisateur de l'Administration.
Intègre le filtrage en cascade dynamique Pays -> Wilaya.
Édition directe en tableau (Inline Editing) avec menus déroulants robustes.
Gestion dynamique des listes de référence synchronisées avec import_data.py.
"""
import streamlit as st
import logging
from modules.help.contextual import show_context_help, topic_help, field_help
import pandas as pd
from config.roles import has_permission
from core.security_service import is_security_manager, STANDARD_ROLES, STANDARD_MODULES
from core.listes_service import get_liste, liste_to_dict
from core.db_service import fetch_data, insert_hybrid, update_hybrid, get_supabase_client
from modules.admin.tier_dedup import DuplicateTierError
from modules.admin.service import (
    get_dataframe, EDITABLE_FIELDS, add_fournisseur, add_matiere_premiere,
    add_produit, add_sku, add_client, sauvegarder_modifications,
    add_user, add_permission, get_users, get_permissions, get_audit_logs
)
from modules.admin.exonerations_service import (
    lister_attestations_pour_manager, creer_brouillon_attestation,
    est_validateur_fiscal, transition_attestation,
)
from modules.admin.qualification_sku_service import lister_sku_a_qualifier
from modules.admin.nextgen_readiness_service import (
    lister_blocages_nextgen, exporter_registre_nextgen_csv,
)
from core.registre_qualification_sku import registre_qualification_sku
from uuid import uuid4

# --- FALLBACKS SÉCURISÉS (Directement alignés avec import_data.py) ---
PAYS_FALLBACK = ["DZ", "CN", "TR", "IT", "FR", "ES", "DE", "AE", "SA", "IN", "EG", "TN", "MA", "PT", "BE", "KR", "Autre"]
WILAYA_FALLBACK = [str(i).zfill(2) for i in range(1, 59)]
CAT_CLIENT_FALLBACK = ["DISTRIB", "DROGUERIE", "ENT_BTP", "PROMO", "APPLIC", "CENTRALE", "MARCHE_PUB", "B2C"]
UNITE_FALLBACK = ["KG", "T", "G", "L", "ML", "U", "SAC", "SEAU", "FUT", "IBC", "PAL", "M"]
CAT_MP_FALLBACK = ["LIANT_HYD", "CHARGE_MIN", "RESINE_AQ", "RESINE_SOLV", "ADD_RHEO", "ADD_BETO", "PIGMENT_BL", "PIGMENT_COL", "SOLVANT", "BIOCIDE", "AGENT_SURF", "EMBALLAGE"]
CAT_PF_FALLBACK = ["MORT_COLLE", "MORT_JOINTS", "END_FACADE", "END_LISS", "MORT_TECH", "ADJ_PLAST", "ADJ_PRISE", "ADJ_HYDRO", "ADJ_CURE", "PEINT_INT", "PEINT_EXT", "PEINT_TECH", "ETANCHEITE", "PRIMAIRE"]
HS_CODE_FALLBACK = ["250510", "252220", "252329", "253090", "282110", "283650", "291816", "320611", "320649", "320820", "320910", "381600", "382440", "382450", "390529", "390690", "391239", "392321"]


_LOG = logging.getLogger(__name__)
_ACTIVE_ACCOUNT = frozenset({"OUI", "TRUE", "1", "YES", "ACTIF", "ACTIVE"})


def _admin_access() -> bool | None:
    """Autorisation Administration fraîche depuis le compte Supabase actif.

    None : accès refusé ; False : lecture seule ; True : lecture/écriture.
    Le rôle en session est intentionnellement ignoré.
    """
    try:
        state = st.session_state
        if state.get("authenticated") is not True:
            return None
        identity = state.get("user")
        if not isinstance(identity, dict):
            return None
        user_id = identity.get("user_id")
        if not isinstance(user_id, str) or not user_id.strip():
            return None
        response = (get_supabase_client().table("users")
                    .select("user_id,role,actif")
                    .eq("user_id", user_id).limit(2).execute())
        rows = response.data
        if not isinstance(rows, list) or len(rows) != 1:
            return None
        actor = rows[0]
        if not isinstance(actor, dict) or actor.get("user_id") != user_id:
            return None
        active = actor.get("actif")
        if not (active is True or (
                isinstance(active, str) and
                active.strip().upper() in _ACTIVE_ACCOUNT)):
            return None
        role = actor.get("role")
        if not isinstance(role, str) or not role.strip():
            return None
        if has_permission(role, "Administration", "lecture") is not True:
            return None
        return has_permission(role, "Administration", "ecriture") is True
    except Exception as exc:
        _LOG.warning("Habilitation Administration indisponible (%s)",
                     type(exc).__name__)
        return None


def _mark_admin_activity() -> None:
    """Signale une interaction sans renouvellement direct."""
    st.session_state["_erp_admin_interacted"] = True


def get_opts(liste_code: str, fallback: list) -> list:
    """Extrait les clés de la liste de référence, ou utilise le fallback si vide."""
    res = liste_to_dict(get_liste(liste_code))
    return [str(k) for k in res.keys()] if res else fallback


def _creation_confirmee(operation, data: dict, label: str) -> bool:
    """Affiche le succès seulement après réponse positive du service."""
    try:
        identifiant = operation(data)
    except DuplicateTierError as exc:
        st.warning(str(exc))
        return False
    except (ValueError, RuntimeError, PermissionError):
        st.error("Enregistrement non confirmé. Vérifiez Supabase avant tout nouvel essai.")
        return False
    if not isinstance(identifiant, str) or not identifiant:
        st.error("Réponse de création invalide ; vérifiez Supabase.")
        return False
    st.success(f"{label} enregistré dans Supabase ({identifiant}).")
    st.rerun()
    return True


def gerer_listes_reference():
    """Interface pour ajouter et modifier les catégories, pays, wilayas, etc."""
    st.subheader("⚙️ Gestion des Listes de Choix (Menus déroulants)", help=topic_help("admin.listes"))
    df_listes = pd.DataFrame(fetch_data("listes_reference"))

    listes_existantes = []
    if not df_listes.empty and "liste_code" in df_listes.columns:
        listes_existantes = sorted(df_listes["liste_code"].dropna().unique().tolist())

    col1, col2 = st.columns(2)
    action = col1.radio("Que voulez-vous faire ?", ["Éditer une liste existante", "Créer un nouveau type de liste"], help=field_help("Que voulez-vous faire ?", module="admin"))

    liste_cible = ""
    if action == "Éditer une liste existante":
        if listes_existantes:
            liste_cible = col2.selectbox("Sélectionnez la liste", listes_existantes, help=field_help("Sélectionnez la liste", module="admin"))
        else:
            st.info("Aucune liste configurée.")
    else:
        liste_cible = col2.text_input("Nom du code (ex: PAYS, WILAYA, CAT_CLIENT, CAT_MP)", help=field_help("Nom du code (ex: PAYS, WILAYA, CAT_CLIENT, CAT_MP)", module="admin")).strip().upper()

    if liste_cible:
        st.divider()
        st.markdown(f"### Éléments de la liste : `{liste_cible}`")

        with st.form(f"form_add_{liste_cible}"):
            c1, c2, c3 = st.columns([1, 2, 1])
            val_code = c1.text_input("Code court (ex: DZA, 31, MORT_COLLE)", help=field_help("Code court (ex: DZA, 31, MORT_COLLE)", module="admin"))
            val_libelle = c2.text_input("Libellé affiché (ex: Algérie, Oran, Mortiers Colles)", help=field_help("Libellé affiché (ex: Algérie, Oran, Mortiers Colles)", module="admin"))
            ordre = c3.number_input("Ordre d'affichage", min_value=1, value=1, step=1, help=field_help("Ordre d'affichage", module="admin"))

            if st.form_submit_button("➕ Ajouter l'élément", type="primary", on_click=_mark_admin_activity, help=field_help("➕ Ajouter l'élément", module="admin")):
                if val_code and val_libelle:
                    data_nouvel_element = {
                        "liste_code": liste_cible,
                        "parent_code": "",
                        "valeur_code": val_code,
                        "valeur_libelle": val_libelle,
                        "ordre": ordre,
                        "actif": "OUI"
                    }
                    try:
                        result = insert_hybrid("listes_reference", data_nouvel_element)
                        if not isinstance(result, list) or len(result) != 1:
                            raise RuntimeError("Ajout non confirmé : vérifier Supabase")
                        st.success(f"Élément '{val_libelle}' ajouté avec succès !")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erreur d'insertion : {e}")
                else:
                    st.error("Le code et le libellé sont obligatoires.")

        if not df_listes.empty and "liste_code" in df_listes.columns:
            df_filtre = df_listes[df_listes["liste_code"] == liste_cible].sort_values(by="ordre")

            if not df_filtre.empty:
                st.markdown("**Éléments actuellement configurés :**")
                for _, row in df_filtre.iterrows():
                    rc1, rc2, rc3 = st.columns([1, 2, 1])
                    rc1.code(row.get('valeur_code', ''))
                    rc2.write(row.get('valeur_libelle', ''))

                    statut_actuel = str(row.get("actif", "OUI")).upper()
                    nouveau_statut = rc3.selectbox(
                        "Statut",
                        ["OUI", "NON"],
                        index=0 if statut_actuel == "OUI" else 1,
                        key=f"statut_{row.get('id', row.get('valeur_code'))}"
                    , help=field_help("Statut", module="admin"))

                    if nouveau_statut != statut_actuel:
                        result = update_hybrid("listes_reference", "id", str(row.get('id')), {"actif": nouveau_statut})
                        if not isinstance(result, list) or len(result) != 1:
                            st.error("Modification non confirmée dans Supabase")
                            return
                        st.toast(f"Statut mis à jour pour {row.get('valeur_libelle')}")
                        st.rerun()
            else:
                st.info("Cette liste est vide.")


def render_editable_dataframe(sheet_name: str, id_col: str, can_write: bool, selectbox_cols: dict = None):
    """Génère un tableau interactif permettant l'édition directe des données avec listes de choix robustes."""
    df = get_dataframe(sheet_name)

    if df.empty or not can_write:
        st.dataframe(df, use_container_width=True, hide_index=True)
        return

    df = df.fillna("")
    df = df.replace(["None", "nan", "<NA>"], "")

    editor_key = f"editor_{sheet_name}"

    config = {
        id_col: st.column_config.TextColumn(id_col, disabled=True),
        "actif": st.column_config.SelectboxColumn("actif", options=["OUI", "NON"])
    }

    if sheet_name in {"Clients", "Fournisseurs"} and "ai" in df.columns:
        df["ai"] = df["ai"].astype(str)
        config["ai"] = st.column_config.TextColumn(
            "AI — Article d'imposition", help="Identifiant fiscal : saisir le numéro exact, zéros initiaux compris.",
        )

    if selectbox_cols:
        for col, opts in selectbox_cols.items():
            if col in df.columns:
                existing = [str(x) for x in df[col].unique() if str(x).strip() != ""]
                final_opts = [""] + sorted(list(set([str(x) for x in opts] + existing)))

                config[col] = st.column_config.SelectboxColumn(
                    col,
                    options=final_opts,
                    required=False
                )

    st.info("💡 **Astuce :** Double-cliquez sur une cellule pour la modifier. Les menus déroulants s'afficheront.")
    if sheet_name in {"Clients", "Fournisseurs"}:
        st.caption("La modification du nom, NIF ou RC est comparée à toutes les "
                   "autres fiches avant enregistrement. Un doublon est refusé "
                   "et la fiche existante est indiquée.")

    st.data_editor(
        df,
        key=editor_key,
        disabled=[col for col in df.columns if col not in EDITABLE_FIELDS[sheet_name]],
        column_config=config,
        use_container_width=True,
        hide_index=True,
        num_rows="fixed"
    )

    changes = st.session_state[editor_key].get("edited_rows", {})

    if changes:
        st.warning(f"⚠️ {len(changes)} ligne(s) modifiée(s) en attente de sauvegarde.")
        if len(changes) > 1:
            st.info("Pour éviter les enregistrements partiels, modifiez et enregistrez une seule ligne à la fois.")
        if st.button(f"💾 Enregistrer les modifications ({sheet_name})", type="primary", key=f"save_{sheet_name}", on_click=_mark_admin_activity):
            with st.spinner("Mise à jour dans Google Sheets/Supabase..."):
                try:
                    success = sauvegarder_modifications(sheet_name, id_col, df, changes)
                except DuplicateTierError as exc:
                    st.warning(str(exc))
                    return
                except (ValueError, RuntimeError) as exc:
                    st.error(str(exc))
                    return
                if success:
                    st.success("Modification confirmée dans Supabase.")
                    st.rerun()
                else:
                    st.error("Modification non confirmée dans Supabase.")


def _creer_brouillon_exoneration() -> None:
    """Formulaire de demande en attente, sans qualification fiscale automatique."""
    st.divider()
    st.subheader("Préparer une attestation client — À VALIDER", help=topic_help("admin.exonerations"))
    st.caption(
        "La création d'un brouillon n'accorde aucune exonération. "
        "Référence de pièce réelle et portée SKU obligatoires. "
        "La validation nécessite un second contrôleur fiscal habilité."
    )
    pending_key = "_erp_exoneration_creation_pending"
    pending = st.session_state.get(pending_key)
    if pending is not None:
        if (not isinstance(pending, dict)
            or set(pending) != {"operation_id", "payload"}):
            st.error("Demande en cours incohérente ; contrôle Supabase requis.")
            return
        st.warning(
            "Création non confirmée : conserver l'identifiant d'opération. "
            "Reprendre sans changer le contenu pour éviter un doublon."
        )
        if st.button("Reprendre la création", key="exo_resume_creation", help=field_help("Reprendre la création", module="admin")):
            try:
                identifiant = creer_brouillon_attestation(
                    pending["payload"], operation_id=pending["operation_id"]
                )
            except (ValueError, RuntimeError, PermissionError):
                st.error("Création non confirmée. Vérifier le dossier serveur.")
            except Exception:
                st.error("Transaction incertaine : reprendre avec le même identifiant.")
            else:
                st.session_state.pop(pending_key, None)
                st.success(f"Brouillon enregistré : {identifiant} (non validé).")
                st.rerun()
        return

    try:
        clients = get_dataframe("Clients")
        skus = get_dataframe("SkuConditionnement")
    except Exception:
        st.error("Impossible de consulter les référentiels autorisés.")
        return
    if (clients.empty or skus.empty
        or not {"client_id", "nom"}.issubset(clients.columns)
        or not {"sku_id", "format"}.issubset(skus.columns)):
        st.info("Clients et SKU enregistrés requis avant préparation.")
        return
    client_options = {
        str(row["client_id"]): f'{row["client_id"]} — {row["nom"]}'
        for _, row in clients.iterrows()
        if str(row.get("actif", "OUI")).upper() == "OUI"
        and isinstance(row.get("client_id"), str)
    }
    sku_options = {
        str(row["sku_id"]): f'{row["sku_id"]} — {row["format"]}'
        for _, row in skus.iterrows()
        if str(row.get("actif", "OUI")).upper() == "OUI"
        and isinstance(row.get("sku_id"), str)
    }
    if not client_options or not sku_options:
        st.info("Aucun client ou SKU actif disponible.")
        return
    with st.form("exo_brouillon_form"):
        client = st.selectbox(
            "Client concerné", list(client_options),
            format_func=lambda x: client_options[x],
         help=field_help("Client concerné", module="admin"))
        portee = st.multiselect(
            "SKU explicitement couverts", list(sku_options),
            format_func=lambda x: sku_options[x],
         help=field_help("SKU explicitement couverts", module="admin"))
        reference = st.text_input("Référence de l'attestation reçue", help=field_help("Référence de l'attestation reçue", module="admin"))
        autorite = st.text_input("Autorité émettrice (à vérifier)", help=field_help("Autorité émettrice (à vérifier)", module="admin"))
        piece = st.text_input("Référence interne de la pièce vérifiable", help=field_help("Référence interne de la pièce vérifiable", module="admin"))
        justification = st.text_area("Objet / justification à examiner", help=field_help("Objet / justification à examiner", module="admin"))
        c1, c2 = st.columns(2)
        debut = c1.date_input("Début de validité de la pièce", help=field_help("Début de validité de la pièce", module="admin"))
        fin = c2.date_input("Fin de validité de la pièce", help=field_help("Fin de validité de la pièce", module="admin"))
        envoyer = st.form_submit_button("Créer le brouillon (sans exonération)", help=field_help("Créer le brouillon (sans exonération)", module="admin"))
    if envoyer:
        payload = {
            "client_id": client, "sku_ids": list(portee),
            "reference_attestation": reference,
            "autorite_emettrice": autorite,
            "reference_piece_interne": piece,
            "justification": justification,
            "date_effet": debut.isoformat(),
            "date_fin": fin.isoformat(),
        }
        # Figer opération et saisie avant tout appel réseau.
        # Même après un timeout, le bouton Reprendre ne génère pas de nouvel ID.
        snapshot = {"operation_id": str(uuid4()), "payload": payload}
        st.session_state[pending_key] = snapshot
        try:
            identifiant = creer_brouillon_attestation(
                payload, operation_id=snapshot["operation_id"]
            )
        except (ValueError, PermissionError):
            st.session_state.pop(pending_key, None)
            st.error("Saisie ou autorisation invalide, aucun succès confirmé.")
        except Exception:
            st.error("Résultat réseau incertain : utiliser Reprendre la création.")
        else:
            st.session_state.pop(pending_key, None)
            st.success(f"Brouillon enregistré : {identifiant} (non validé).")
            st.rerun()


def _controle_exonerations_tva(dossiers: list[dict]) -> None:
    """Décision fiscale avec deuxième habilitation vérifiée côté RPC."""
    st.divider()
    try:
        autorise = est_validateur_fiscal()
    except (RuntimeError, PermissionError):
        st.error("Habilitation du contrôleur fiscal non vérifiable.")
        return
    except Exception:
        st.error("Consultation de l'habilitation fiscale indisponible.")
        return
    if not autorise:
        st.info(
            "Validation et révocation indisponibles : aucun droit fiscal "
            "distinct n'est confirmé pour ce compte."
        )
        return

    pending_key = "_erp_exoneration_transition_pending"
    pending = st.session_state.get(pending_key)
    if pending is not None:
        if (not isinstance(pending, dict)
            or set(pending) != {"action", "attestation_id",
                               "operation_id", "justification"}):
            st.error("Transition en cours incohérente : contrôle serveur requis.")
            return
        st.warning(
            "Résultat de transition incertain : conserver l'opération et "
            "reprendre avec le même contenu, sans nouvelle demande."
        )
        if st.button("Reprendre la décision", key="exo_reprise_transition", help=field_help("Reprendre la décision", module="admin")):
            try:
                identifiant = transition_attestation(
                    pending["action"],
                    attestation_id=pending["attestation_id"],
                    operation_id=pending["operation_id"],
                    justification=pending["justification"],
                )
            except Exception:
                st.error("Décision non confirmée. Vérifier le dossier serveur.")
            else:
                st.session_state.pop(pending_key, None)
                st.success(f"Décision confirmée pour l'attestation {identifiant}.")
                st.rerun()
        return

    choix = st.radio(
        "Décision fiscale", ["VALIDER", "REVOQUER"],
        horizontal=True, key="exo_action_fiscale",
     help=field_help("Décision fiscale", module="admin"))
    attendu = "A_VALIDER" if choix == "VALIDER" else "VALIDEE"
    user = st.session_state.get("user")
    acteur = user.get("user_id") if isinstance(user, dict) else None
    cibles = {
        row["attestation_id"]: (
            f'{row.get("client_id")} — {row.get("reference_attestation")}'
        )
        for row in dossiers
        if row.get("statut") == attendu
        and isinstance(row.get("attestation_id"), str)
        and row.get("cree_par") is not None
        and row.get("cree_par") != acteur
    }
    if not cibles:
        st.info("Aucun dossier admissible pour cette décision.")
        return

    from core.utils import get_local_now
    with st.form(f"exo_transition_{choix}"):
        dossier = st.selectbox(
            "Attestation à contrôler", list(cibles),
            format_func=lambda x: cibles[x],
         help=field_help("Attestation à contrôler", module="admin"))
        if choix == "VALIDER":
            st.caption(
                "Contrôler la pièce authentique, sa portée, les plafonds "
                "éventuels et les dates hors ERP avant de confirmer."
            )
            verification = st.date_input(
                "Date effective de vérification", value=get_local_now().date()
            , help=field_help("Date effective de vérification", module="admin"))
            avis = st.text_input("Référence de l'avis fiscal / documentaire", help=field_help("Référence de l'avis fiscal / documentaire", module="admin"))
            confirme = st.checkbox(
                "Je confirme la vérification documentaire indépendante"
            , help=field_help("Je confirme la vérification documentaire indépendante", module="admin"))
            justification = {
                "date_verification": verification.isoformat(),
                "reference_avis_validation": avis,
                "verification_documentaire": confirme,
            }
        else:
            motif = st.text_area("Motif obligatoire de révocation", help=field_help("Motif obligatoire de révocation", module="admin"))
            justification = {"motif_revocation": motif}
        executer = st.form_submit_button(
            "Confirmer la décision (écriture auditée)"
        , help=field_help("Confirmer la décision (écriture auditée)", module="admin"))

    if not executer:
        return
    if choix == "VALIDER" and not confirme:
        st.error("Confirmation documentaire explicite obligatoire.")
        return
    if not all(
        isinstance(v, str) and v.strip() for k, v in justification.items()
        if k != "verification_documentaire"
    ):
        st.error("Justificatif de décision obligatoire.")
        return
    # Le contrôleur ne peut pas créer deux opérations au premier timeout.
    snapshot = {
        "action": choix, "attestation_id": dossier,
        "operation_id": str(uuid4()),
        "justification": justification,
    }
    st.session_state[pending_key] = snapshot
    try:
        identifiant = transition_attestation(
            choix, attestation_id=dossier,
            operation_id=snapshot["operation_id"],
            justification=justification,
        )
    except (ValueError, PermissionError):
        st.session_state.pop(pending_key, None)
        st.error("Décision rejetée : contrôleur ou justificatif insuffisant.")
    except Exception:
        st.error("Transaction incertaine : reprendre avec la même opération.")
    else:
        st.session_state.pop(pending_key, None)
        st.success(f"Décision auditée : {identifiant}.")
        st.rerun()


def _revue_exonerations_tva_clients() -> None:
    """Consultation privée sans création, validation ni révocation depuis l'ERP."""
    st.subheader("Attestations d'exonération TVA clients — revue sécurisée", help=topic_help("admin.exonerations"))
    show_context_help(st, "admin.exonerations")
    if not is_security_manager():
        st.info("Consultation réservée au SECURITY_MANAGER.")
        return
    # Repère vérifiable uniquement pour un gestionnaire habilité.
    # Ne constitue PAS une confirmation du déploiement Streamlit hébergé.
    st.caption("Version Administration fiscale : SOF-ERP-20261029-EXO-028")
    try:
        dossiers = lister_attestations_pour_manager()
    except (PermissionError, ValueError, RuntimeError):
        st.error("Dossiers fiscaux non disponibles ou autorisation insuffisante.")
        return
    except Exception:
        st.error("Lecture des dossiers fiscaux impossible.")
        return
    if not dossiers:
        st.info("Aucune attestation enregistrée. Aucune exonération présumée.")
    else:
        st.dataframe(
            pd.DataFrame(dossiers),
            hide_index=True,
            use_container_width=True,
        )
        st.warning(
            "Dossiers consultables ; les validations fiscales sont distinctes "
            "et aucune activation à 0 % n'est réalisée depuis cette page."
        )
    _creer_brouillon_exoneration()
    _controle_exonerations_tva(dossiers)


def _revue_qualification_fiscale_sku() -> None:
    """Revue documentaire des SKU depuis Supabase, sans écriture fiscale."""
    st.subheader("Qualification TVA des SKU actifs — revue documentaire", help=topic_help("admin.tva"))
    show_context_help(st, "admin.tva")
    if not is_security_manager():
        st.info("Consultation réservée au SECURITY_MANAGER.")
        return
    st.caption("Version inventaire fiscal : SOF-ERP-20261031-SKU-REVUE-01")
    try:
        resultat = lister_sku_a_qualifier()
    except Exception:
        st.error("Inventaire TVA des SKU non vérifiable. Aucune qualification présumée.")
        return
    st.metric("SKU actifs", resultat["sku_actifs"])
    st.metric("SKU sans dossier fiscal", resultat["sku_sans_dossier"])
    st.warning(
        "Cette revue n'homologue aucun taux ni exonération. "
        "La TVA transactionnelle à 0 % reste désactivée."
    )
    if resultat["rows"]:
        st.dataframe(
            pd.DataFrame(resultat["rows"]),
            hide_index=True, use_container_width=True,
        )
    if resultat["sku_avec_dossier"] == 0:
        try:
            registre = registre_qualification_sku([
                {champ: row[champ] for champ in (
                    "sku_id", "pf_id", "format", "unite_vente"
                )}
                for row in resultat["rows"]
            ])
        except ValueError:
            st.error("Export documentaire indisponible : référentiel invalide.")
        else:
            st.download_button(
                "Exporter le registre des SKU à qualifier (Markdown)",
                data=registre, file_name="registre_qualification_sku.md",
                mime="text/markdown", key="export_qualification_sku",
            )
            from core.export_formats import build_export, export_filename, ExportError
            fmt = st.selectbox(
                "Format de la revue TVA (non validée)",
                ["Excel (.xlsx)", "CSV (.csv)", "PDF (.pdf)"],
                key="admin_tva_export_format",
            )
            try:
                champs = ("sku_id", "pf_id", "format", "unite_vente")
                rows = [
                    {**{field: row[field] for field in champs},
                     "statut_qualification": "NON_VERIFIE"}
                    for row in resultat["rows"]
                ]
                extension = fmt.split("(")[1].split(")")[0].lstrip(".")
                payload, mime, ext = build_export(
                    rows, list(champs) + ["statut_qualification"],
                    fmt=extension, title="Revue fiscale des SKU",
                    warning="REVUE INTERNE - aucune qualification TVA validée",
                )
            except (ExportError, ValueError, KeyError, TypeError):
                st.warning("Export fiscal tabulaire indisponible : registre non vérifiable.")
            else:
                st.download_button(
                    f"Télécharger la revue {fmt} non validée",
                    data=payload, mime=mime,
                    file_name=export_filename("Revue_TVA_Sku", ext),
                    key="admin_tva_export_multiformat",
                )
    else:
        st.info("Des dossiers fiscaux existent : vérifier leur portée et leurs preuves hors de ce registre.")


def _revue_nextgen_preparation() -> None:
    """Diagnostic uniquement; aucune habilitation fiscale conférée."""
    st.divider()
    st.subheader("NextGen — préparation des SKU et matières", help=topic_help("admin.qualite"))
    if not is_security_manager():
        st.info("Consultation réservée au SECURITY_MANAGER.")
        return
    try:
        result = lister_blocages_nextgen()
    except Exception:
        st.error("Inventaire NextGen non vérifiable. Aucune disponibilité présumée.")
        return
    st.caption("Suivi ERP : ni validation fiscale, ni certification laboratoire.")
    st.metric("Produits NextGen", result["produits_actifs"])
    st.metric("SKU actifs", result["sku_nextgen_actifs"])
    st.metric("SKU sans tarif", result["sans_tarif"])
    st.metric("SKU sans dossier fiscal", result["sans_dossier_fiscal"])
    st.metric("Kits incomplets", result["kits_incomplets"])
    st.metric("Liquides sans conversion", result["liquides_sans_conversion"])
    st.metric("Matières sans fournisseur", result["matieres_sans_fournisseur"])
    if result["produits_sans_sku"]:
        st.warning("Produits sans SKU : " + ", ".join(result["produits_sans_sku"]))
    st.warning("Activation ERP ne signifie pas autorisation de facturation ou fabrication.")
    if result["rows"]:
        st.dataframe(pd.DataFrame(result["rows"]), hide_index=True, use_container_width=True)
        try:
            registre_csv = exporter_registre_nextgen_csv(result)
        except (PermissionError, ValueError, RuntimeError):
            st.error("Export de qualification NextGen indisponible : contrôle non validé.")
        else:
            st.download_button(
                "Exporter le suivi des SKU NextGen (CSV à vérifier)",
                data=registre_csv,
                file_name="nextgen_sku_qualification_a_verifier.csv",
                mime="text/csv; charset=utf-8",
                key="export_nextgen_sku_readonly",
            )
            # Reprendre le CSV contrôlé par SECURITY_MANAGER, pas les lignes
            # brutes : le statut NON_VERIFIE et les preuves vides sont conservés.
            import csv
            from io import StringIO
            from core.export_formats import build_export, ExportError
            try:
                text_csv = (registre_csv.decode("utf-8-sig")
                            if isinstance(registre_csv, bytes) else
                            str(registre_csv).lstrip("\ufeff"))
                reader = csv.DictReader(StringIO(text_csv), delimiter=";")
                export_columns = list(reader.fieldnames or [])
                export_rows = list(reader)
                exports = {
                    fmt: build_export(
                        export_rows, export_columns, fmt=fmt,
                        title="Qualification SKU NextGen — À vérifier",
                        warning="NON VERIFIÉ - aucune qualification TVA ou produit accordée",
                    ) for fmt in ("xlsx", "pdf")
                }
            except (ExportError, ValueError, TypeError, KeyError):
                st.warning("Excel/PDF indisponibles : registre contrôlé incomplet.")
            else:
                c1, c2 = st.columns(2)
                for col, fmt, title in (
                    (c1, "xlsx", "Excel"), (c2, "pdf", "PDF"),
                ):
                    data, mime, _ = exports[fmt]
                    col.download_button(
                        f"Exporter le suivi NextGen {title} (à vérifier)",
                        data=data, mime=mime,
                        file_name=f"nextgen_sku_qualification_a_verifier.{fmt}",
                        key=f"export_nextgen_sku_{fmt}",
                    )


def show_admin_page():
    st.title("⚙️ Administration & Référentiels")

    # Refus avant même l'affichage des panneaux ; aucune confiance dans
    # le rôle mémorisé par le navigateur après révocation en base.
    can_write = _admin_access()
    if can_write is None:
        st.error("Accès Administration refusé : compte ou droits non vérifiables.")
        return

    if not can_write:
        st.info("🔒 Mode lecture seule : vous n'avez pas les droits d'ajout ou de modification.")

    # st.tabs exécutait les dix vues, même lorsqu'elles étaient masquées.
    # Ne lire que les catalogues du référentiel sélectionné et ouvert.
    admin_panels = (
        "👥 Clients", "🏢 Fournisseurs", "🧪 Matières Premières",
        "🛍️ Produits", "📦 SKU", "📝 Listes de choix",
        "📑 Exonérations TVA (lecture)", "📋 Qualification TVA SKU",
        "📄 Documents NEXTGEN", "📊 Qualité référentiels",
    )
    active_panel = st.selectbox(
        "Vue Administration", admin_panels, key="_erp_admin_active_panel",
        on_change=_mark_admin_activity,
        help="Seule la vue choisie charge ses données.",
    )
    _active_keys = {
        admin_panels[0]: ("ng_admin_create_client", "ng_admin_full_clients"),
        admin_panels[1]: ("ng_admin_create_fournisseur", "ng_admin_full_fournisseurs"),
        admin_panels[2]: ("ng_admin_create_mp", "ng_admin_full_matieres_premieres"),
        admin_panels[3]: ("ng_admin_create_product", "ng_admin_full_produits"),
        admin_panels[4]: ("ng_admin_create_sku", "ng_admin_full_sku_conditionnement"),
    }
    allowed_keys = frozenset(_active_keys.get(active_panel, ()))

    # Les cases d'un autre panneau peuvent rester True dans session_state :
    # elles ne doivent plus déclencher une lecture lorsque la vue change.
    def _active(*keys):
        return can_write and any(
            st.session_state.get(key) is True for key in keys if key in allowed_keys
        )

    geo = ("ng_admin_create_client", "ng_admin_create_fournisseur",
           "ng_admin_full_clients", "ng_admin_full_fournisseurs")
    mp = ("ng_admin_create_mp", "ng_admin_full_matieres_premieres")
    pf = ("ng_admin_create_product", "ng_admin_full_produits")
    sku = ("ng_admin_create_sku", "ng_admin_full_sku_conditionnement")
    pays_opts = get_opts("PAYS", PAYS_FALLBACK) if _active(*geo, *mp) else []
    wilaya_opts = get_opts("WILAYA", WILAYA_FALLBACK) if _active(*geo) else []
    unite_opts = get_opts("UNITE_MESURE", UNITE_FALLBACK) if _active(*mp, *pf, *sku) else []
    cat_client_opts = get_opts("CAT_CLIENT", CAT_CLIENT_FALLBACK) if _active(
        "ng_admin_create_client", "ng_admin_full_clients") else []
    cat_mp_opts = get_opts("CAT_MP", CAT_MP_FALLBACK) if _active(*mp) else []
    cat_pf_opts = get_opts("CAT_PF", CAT_PF_FALLBACK) if _active(*pf) else []
    hs_code_opts = get_opts("HS_CODE", HS_CODE_FALLBACK) if _active(*mp) else []

    if active_panel == admin_panels[8]:
        from modules.documents.views import show_documents_page
        show_documents_page()

    if active_panel == admin_panels[9]:
        st.subheader("Contrôle transversal des référentiels", help=topic_help("admin.qualite"))
        show_context_help(st, "admin.qualite")
        st.caption("Audit en lecture seule : Clients, Fournisseurs, Produits, SKU et Matières premières. Aucune correction automatique.")
        if st.button("Analyser les référentiels autorisés", key="ng_admin_audit_quality", help=field_help("Analyser les référentiels autorisés", module="admin")):
            from modules.admin.data_quality import audit_autorise
            try:
                bilan = audit_autorise()
            except (PermissionError, ValueError, RuntimeError, OSError):
                st.error("Audit indisponible : droits insuffisants, référentiel incomplet ou lecture interrompue.")
            else:
                st.table(bilan)
                anomalies = sum(
                    item["ID manquants"] + item["ID en doublon"] +
                    item["Désignations manquantes"] + item["Liens invalides"]
                    for item in bilan
                )
                if anomalies:
                    st.warning(f"{anomalies} anomalies de référentiel détectées. Corriger via les procédures métier.")
                else:
                    st.success("Aucune anomalie de structure détectée sur les référentiels contrôlés.")
                st.caption("Les statuts inactifs sont affichés séparément, sans être considérés comme des erreurs.")
        st.divider()
        st.caption("Ventes, Achats et Production : relations avec leurs référentiels.")
        if st.button("Analyser les liens métier autorisés", key="ng_admin_audit_links", help=field_help("Analyser les liens métier autorisés", module="admin")):
            from modules.admin.data_quality import audit_operations_autorise
            try:
                bilan_m = audit_operations_autorise()
            except (PermissionError, ValueError, RuntimeError, OSError):
                st.error("Contrôle métier indisponible : accès interdit ou lecture incomplète.")
            else:
                st.table(bilan_m)
                total_links = sum(
                    item["Liens manquants"] + item["Liens introuvables"]
                    for item in bilan_m
                )
                if total_links:
                    st.warning(f"{total_links} liens métier à vérifier dans les modules concernés.")
                else:
                    st.success("Aucun lien métier absent dans les périmètres contrôlés.")
        st.divider()
        st.caption("Stocks MP/PF et lots : anomalies de quantités et de références.")
        if st.button("Analyser les stocks autorisés", key="ng_admin_audit_stocks", help=field_help("Analyser les stocks autorisés", module="admin")):
            from modules.admin.stock_quality import audit_stocks_autorise
            try:
                bilan_s = audit_stocks_autorise()
            except (PermissionError, ValueError, RuntimeError, OSError):
                st.error("Contrôle des stocks indisponible : lecture ou permission insuffisante.")
            else:
                st.table(bilan_s)
                anomalies_stock = sum(
                    item["ID manquants"] + item["ID en doublon"] +
                    item["Références introuvables"] + item["Quantités invalides"] +
                    item["Quantités négatives"] + item["Lots au-delà de l'initial"]
                    for item in bilan_s
                )
                if anomalies_stock:
                    st.warning(f"{anomalies_stock} anomalies potentielles à examiner dans Stocks.")
                else:
                    st.success("Aucune anomalie de structure Stocks détectée.")
                st.caption("Audit indicatif : aucun rapprochement automatique des soldes avec les lots historiques.")
        if st.button("Analyser les mouvements de stock autorisés", key="ng_admin_audit_moves", help=field_help("Analyser les mouvements de stock autorisés", module="admin")):
            from modules.admin.stock_quality import audit_stock_movements_autorise
            try:
                moves = audit_stock_movements_autorise()
            except (PermissionError, ValueError, RuntimeError, OSError):
                st.error("Contrôle des mouvements indisponible : accès ou lecture incomplète.")
            else:
                st.table(moves)
                errors_moves = sum(
                    item["Articles introuvables"] + item["Lots absents ou incompatibles"] +
                    item["Quantités invalides"] + item["Quantités non positives"] +
                    item["Types inconnus"] for item in moves
                )
                if errors_moves:
                    st.warning(f"{errors_moves} incohérences potentielles dans les mouvements.")
                else:
                    st.success("Aucune incohérence structurelle de mouvement détectée.")
                st.caption("Ne reconstitue pas les soldes historiques : les mouvements antérieurs peuvent être incomplets.")
        st.divider()
        st.caption("Achats et Ventes : liens entre commandes, lignes, réceptions, livraisons et factures.")
        if st.button("Analyser les flux Achats et Ventes autorisés", key="ng_admin_audit_flows", help=field_help("Analyser les flux Achats et Ventes autorisés", module="admin")):
            from modules.admin.sales_purchases_quality import audit_sales_purchases_autorise
            try:
                quality_flows = audit_sales_purchases_autorise()
            except (PermissionError, ValueError, RuntimeError, OSError):
                st.error("Contrôle des flux indisponible : droits insuffisants ou lecture incomplète.")
            else:
                st.table(quality_flows)
                total_problems = sum(
                    row["Parents manquants"] + row["Parents introuvables"] +
                    row["Articles manquants"] + row["Articles introuvables"] +
                    row["Quantités invalides"] + row["Quantités non positives"]
                    for row in quality_flows
                )
                if total_problems:
                    st.warning(f"{total_problems} incohérences potentielles à examiner dans Achats/Ventes.")
                else:
                    st.success("Aucune incohérence structurelle détectée sur les flux analysés.")
                st.caption("Les liens commande facultatifs sont tolérés ; aucun montant fiscal ni solde n'est recalculé.")

    if active_panel == admin_panels[9]:
        from modules.admin.finance_rh_quality_view import render_finance_rh_quality
        render_finance_rh_quality()

    # --- CLIENTS ---
    if active_panel == admin_panels[0]:
        st.subheader("Gestion des Clients", help=topic_help("admin.clients"))
        show_context_help(st, "admin.clients")
        st.caption("Avant l'enregistrement : contrôle des doublons par nom, NIF et RC "
                   "dans le référentiel Clients. Une fiche suspecte est bloquée "
                   "et doit être vérifiée dans la recherche.")
        if can_write and st.checkbox("Préparer : ➕ Ajouter un client",
                                     value=False, key="ng_admin_create_client", help=field_help("Préparer : ➕ Ajouter un client", module="admin")):
            with st.expander("➕ Ajouter un client"):
                st.markdown("**Informations de base**")
                c1, c2, c3 = st.columns(3)
                nom = c1.text_input("Raison Sociale *", key="cli_nom", help=field_help("Nom de l'entreprise *", module="admin"))
                cat = c2.selectbox("Catégorie", options=cat_client_opts, key="cli_cat", help=field_help("Catégorie", module="admin"))
                type_c = c3.selectbox("Type", ["Entreprise", "Particulier"], key="cli_type", help=field_help("Type", module="admin"))

                st.markdown("**Coordonnées**")
                c4, c5, c6 = st.columns(3)
                pays = c4.selectbox("Pays", options=pays_opts, key="cli_pays", help=field_help("Pays", module="admin"))

                parent_code = f"PAYS:{pays}" if pays else None
                dict_wilaya = liste_to_dict(get_liste("WILAYA", parent_code=parent_code))
                wilaya_aj = c5.selectbox("Wilaya / Région", options=list(dict_wilaya.keys()) if dict_wilaya else wilaya_opts, key="cli_wilaya", help=field_help("Wilaya / Région", module="admin"))
                adresse = c6.text_input("Adresse de Facturation *", key="cli_adresse", help=field_help("Adresse", module="admin"))

                st.markdown("**Informations légales obligatoires & contacts facultatifs**")
                c7, c8, c9 = st.columns(3)
                rc = c7.text_input("Registre de Commerce (RC)", key="cli_rc", help=field_help("Registre de Commerce (RC)", module="admin"))
                nif = c8.text_input("NIF", key="cli_nif", help=field_help("NIF", module="admin"))
                nis = c9.text_input("NIS *", key="cli_nis", help=field_help("NIS", module="admin"))
                ai = st.text_input("AI *", key="cli_ai")

                c10, c11, c12 = st.columns(3)
                nom_contact = c10.text_input("Nom du contact", key="cli_nom_c", help=field_help("Nom du contact", module="admin"))
                poste_contact = c11.text_input("Poste", key="cli_poste_c", help=field_help("Poste", module="admin"))
                mobile_contact = c12.text_input("Mobile / Téléphone", key="cli_mob_c", help=field_help("Mobile / Téléphone", module="admin"))
                email_contact = st.text_input("Email du contact", key="cli_email_c", help=field_help("Email du contact", module="admin"))

                if st.button("Enregistrer le client", type="primary", key="btn_save_client", on_click=_mark_admin_activity, help=field_help("Enregistrer le client", module="admin")):
                    if nom:
                        _creation_confirmee(add_client, {
                            "nom": nom, "categorie_client": cat, "type_client": type_c,
                            "pays": pays, "wilaya": wilaya_aj, "adresse": adresse,
                            "rc": rc, "ai": ai, "nif": nif, "nis": nis,
                            "nom_contact": nom_contact, "poste_contact": poste_contact,
                            "mobile_contact": mobile_contact, "email_contact": email_contact
                        }, "Client")
                    else:
                        st.error("Le nom est obligatoire.")

        config_cli = {
            "categorie_client": cat_client_opts,
            "type_client": ["Entreprise", "Particulier"],
            "pays": pays_opts,
            "wilaya": wilaya_opts
        }
        from modules.admin.catalog_search_view import render_catalog_search
        render_catalog_search("clients")
        # L'éditeur complet reste disponible sur demande, jamais au rendu initial.
        if st.checkbox("Afficher / modifier le référentiel Clients",
                       value=False, key="ng_admin_full_clients", help=field_help("Afficher / modifier le référentiel Clients", module="admin")):
            render_editable_dataframe("Clients", "client_id", can_write, config_cli)

    # --- FOURNISSEURS ---
    if active_panel == admin_panels[1]:
        st.subheader("Gestion des Fournisseurs", help=topic_help("admin.fournisseurs"))
        show_context_help(st, "admin.fournisseurs")
        st.caption("Avant l'enregistrement : contrôle des doublons par nom, NIF et RC "
                   "dans le référentiel Fournisseurs. Une fiche suspecte est bloquée "
                   "et doit être vérifiée dans la recherche.")
        if can_write and st.checkbox("Préparer : ➕ Ajouter un fournisseur",
                                     value=False, key="ng_admin_create_fournisseur", help=field_help("Préparer : ➕ Ajouter un fournisseur", module="admin")):
            with st.expander("➕ Ajouter un fournisseur"):
                st.markdown("**Informations de base**")
                c1, c2, c3 = st.columns(3)
                nom = c1.text_input("Raison Sociale *", key="fou_nom", help=field_help("Nom du fournisseur *", module="admin"))
                categorie = c2.text_input("Catégorie d'achats", key="fou_cat", help=field_help("Catégorie d'achats", module="admin"))
                type_ent = c3.selectbox("Type d'entreprise", ["Fabricant", "Distributeur", "Grossiste", "Autre"], key="fou_type", help=field_help("Type d'entreprise", module="admin"))

                st.markdown("**Coordonnées & Logistique**")
                c4, c5, c6 = st.columns(3)
                pays = c4.selectbox("Pays d'origine", options=pays_opts, key="fou_pays", help=field_help("Pays d'origine", module="admin"))

                parent_code = f"PAYS:{pays}" if pays else None
                dict_wilaya = liste_to_dict(get_liste("WILAYA", parent_code=parent_code))
                wilaya_aj = c5.selectbox("Wilaya / Région", options=list(dict_wilaya.keys()) if dict_wilaya else wilaya_opts, key="fou_wilaya", help=field_help("Wilaya / Région", module="admin"))
                delai = c6.number_input("Délai approvisionnement (jours)", min_value=0, step=1, key="fou_delai", help=field_help("Délai approvisionnement (jours)", module="admin"))
                adresse = st.text_input("Adresse de Facturation *", key="fou_adresse")

                st.markdown("**Informations légales obligatoires & contacts facultatifs**")
                c7, c8, c9 = st.columns(3)
                rc = c7.text_input("Registre de Commerce (RC)", key="fou_rc", help=field_help("Registre de Commerce (RC)", module="admin"))
                nif = c8.text_input("NIF", key="fou_nif", help=field_help("NIF", module="admin"))
                nis = c9.text_input("NIS *", key="fou_nis", help=field_help("NIS", module="admin"))
                ai = st.text_input("AI *", key="fou_ai")

                c10, c11, c12 = st.columns(3)
                nom_contact = c10.text_input("Nom du contact", key="fou_nom_c", help=field_help("Nom du contact", module="admin"))
                poste_contact = c11.text_input("Poste", key="fou_poste_c", help=field_help("Poste", module="admin"))
                mobile_contact = c12.text_input("Mobile / Téléphone", key="fou_mob_c", help=field_help("Mobile / Téléphone", module="admin"))
                email_contact = st.text_input("Email du contact", key="fou_email_c", help=field_help("Email du contact", module="admin"))

                if st.button("Enregistrer le fournisseur", type="primary", key="btn_save_fou", on_click=_mark_admin_activity, help=field_help("Enregistrer le fournisseur", module="admin")):
                    if nom:
                        _creation_confirmee(add_fournisseur, {
                            "nom": nom, "categorie": categorie, "type_entreprise": type_ent,
                            "pays": pays, "wilaya": wilaya_aj, "adresse": adresse, "delai_appro_jours": delai,
                            "rc": rc, "ai": ai, "nif": nif, "nis": nis,
                            "nom_contact": nom_contact, "poste_contact": poste_contact,
                            "mobile_contact": mobile_contact, "email_contact": email_contact
                        }, "Fournisseur")
                    else:
                        st.error("Le nom du fournisseur est obligatoire.")

        config_fou = {
            "type_entreprise": ["Fabricant", "Distributeur", "Grossiste", "Autre"],
            "pays": pays_opts,
            "wilaya": wilaya_opts
        }
        from modules.admin.catalog_search_view import render_catalog_search
        render_catalog_search("fournisseurs")
        # L'éditeur complet reste disponible sur demande, jamais au rendu initial.
        if st.checkbox("Afficher / modifier le référentiel Fournisseurs",
                       value=False, key="ng_admin_full_fournisseurs", help=field_help("Afficher / modifier le référentiel Fournisseurs", module="admin")):
            render_editable_dataframe("Fournisseurs", "fournisseur_id", can_write, config_fou)

    # --- MATIERES PREMIERES ---
    if active_panel == admin_panels[2]:
        st.subheader("Matières Premières", help=topic_help("admin.matieres"))
        show_context_help(st, "admin.matieres")
        if can_write and st.checkbox("Préparer : ➕ Nouvelle Matière Première",
                                     value=False, key="ng_admin_create_mp", help=field_help("Préparer : ➕ Nouvelle Matière Première", module="admin")):
            with st.expander("➕ Nouvelle Matière Première"):
                with st.form("form_mp"):
                    st.markdown("**Informations de base**")
                    c1, c2 = st.columns(2)
                    nom = c1.text_input("Désignation *", help=field_help("Désignation *", module="admin"))
                    cat_mp = c2.selectbox("Catégorie", options=cat_mp_opts, help=field_help("Catégorie", module="admin"))

                    unite = c1.selectbox("Unité de stock", options=unite_opts, help=field_help("Unité de stock", module="admin"))
                    origine_pays = c2.selectbox("Pays d'origine", options=pays_opts, help=field_help("Pays d'origine", module="admin"))

                    st.markdown("**Gestion des Stocks & Logistique**")
                    c3, c4, c5 = st.columns(3)
                    poids_net = c3.number_input("Poids net unitaire", min_value=0.0, step=1.0, help=field_help("Poids net unitaire", module="admin"))
                    stock_mini = c4.number_input("Stock minimum", min_value=0.0, step=1.0, help=field_help("Stock minimum", module="admin"))
                    stock_maxi = c5.number_input("Stock maximum", min_value=0.0, step=1.0, help=field_help("Stock maximum", module="admin"))

                    c6, c7 = st.columns(2)
                    duree_peremption = c6.number_input("Durée de péremption (jours)", min_value=0, step=1, help=field_help("Durée de péremption (jours)", module="admin"))
                    hs = c7.selectbox("Code SH (Douane)", options=hs_code_opts, help=field_help("Code SH (Douane)", module="admin"))

                    taux_dedouanement = st.number_input("Taux de dédouanement (%)", min_value=0.0, max_value=100.0, step=1.0, help=field_help("Taux de dédouanement (%)", module="admin"))

                    st.markdown("**Documents Techniques**")
                    lien_ft = st.text_input("Lien Fiche Technique (URL)", help=field_help("Lien Fiche Technique (URL)", module="admin"))
                    lien_fds = st.text_input("Lien Fiche de Données de Sécurité - FDS (URL)", help=field_help("Lien Fiche de Données de Sécurité - FDS (URL)", module="admin"))

                    if st.form_submit_button("Enregistrer", type="primary", on_click=_mark_admin_activity, help=field_help("Enregistrer", module="admin")):
                        if nom:
                            _creation_confirmee(add_matiere_premiere, {
                                "nom": nom, "categorie_mp": cat_mp, "unite_stock": unite,
                                "origine_pays": origine_pays, "duree_peremption_jours": duree_peremption,
                                "poids_net": poids_net, "stock_mini": stock_mini, "stock_maxi": stock_maxi,
                                "hs_code": hs, "taux_dedouanement": taux_dedouanement,
                                "lien_fiche_technique": lien_ft, "lien_fiche_securite": lien_fds
                            }, "Matière première")
                        else:
                            st.error("La désignation est obligatoire.")

        config_mp = {
            "categorie_mp": cat_mp_opts,
            "unite_stock": unite_opts,
            "origine_pays": pays_opts,
            "hs_code": hs_code_opts
        }
        from modules.admin.catalog_search_view import render_catalog_search
        render_catalog_search("matieres_premieres")
        if st.checkbox("Afficher / modifier le référentiel Matières premières",
                       value=False, key="ng_admin_full_matieres_premieres", help=field_help("Afficher / modifier le référentiel Matières premières", module="admin")):
            render_editable_dataframe("MatieresPremieres", "mp_id", can_write, config_mp)

    # --- PRODUITS ---
    if active_panel == admin_panels[3]:
        st.subheader("Produits Finis", help=topic_help("admin.produits"))
        show_context_help(st, "admin.produits")
        if can_write and st.checkbox("Préparer : ➕ Nouveau Produit",
                                     value=False, key="ng_admin_create_product", help=field_help("Préparer : ➕ Nouveau Produit", module="admin")):
            with st.expander("➕ Nouveau Produit"):
                with st.form("form_pf"):
                    c1, c2 = st.columns(2)
                    nom = c1.text_input("Nom du Produit *", help=field_help("Nom du Produit *", module="admin"))
                    cat_pf = c2.selectbox("Catégorie", options=cat_pf_opts, help=field_help("Catégorie", module="admin"))
                    unite = c1.selectbox("Unité de production", options=unite_opts, help=field_help("Unité de production", module="admin"))

                    if st.form_submit_button("Enregistrer", type="primary", on_click=_mark_admin_activity, help=field_help("Enregistrer", module="admin")):
                        if nom:
                            _creation_confirmee(add_produit, {"nom": nom, "categorie_pf": cat_pf, "unite_production": unite}, "Produit")
                        else:
                            st.error("Le nom du produit est obligatoire.")

        config_pf = {
            "categorie_pf": cat_pf_opts,
            "unite_production": unite_opts
        }
        from modules.admin.catalog_search_view import render_catalog_search
        render_catalog_search("produits")
        # L'éditeur complet reste disponible sur demande, jamais au rendu initial.
        if st.checkbox("Afficher / modifier le référentiel Produits",
                       value=False, key="ng_admin_full_produits", help=field_help("Afficher / modifier le référentiel Produits", module="admin")):
            render_editable_dataframe("Produits", "pf_id", can_write, config_pf)

    # --- SKUs ---
    if active_panel == admin_panels[4]:
        st.subheader("Conditionnements (SKU)", help=topic_help("admin.sku"))
        show_context_help(st, "admin.sku")
        if can_write and st.checkbox("Préparer la création d’un SKU",
                                     value=False, key="ng_admin_create_sku", help=field_help("Préparer la création d’un SKU", module="admin")):
            df_pf = get_dataframe("Produits", only_active=True)
            df_mp = get_dataframe("MatieresPremieres", only_active=True)

            if not df_pf.empty:
                liste_pf = {row["pf_id"]: f"{row['pf_id']} - {row['nom']}" for _, row in df_pf.iterrows()}

                # Prise en charge universelle des emballages (EMBALLAGE ou EMBALLAGE_CONSOMMABLE)
                if not df_mp.empty and "categorie_mp" in df_mp.columns:
                    df_emballage = df_mp[df_mp["categorie_mp"].isin(["EMBALLAGE", "EMBALLAGE_CONSOMMABLE"])]
                    liste_emballage = {row["mp_id"]: f"{row['mp_id']} - {row['nom']}" for _, row in df_emballage.iterrows()}
                else:
                    liste_emballage = {}

                with st.expander("➕ Nouveau SKU"):
                    with st.form("form_sku"):
                        pf_id = st.selectbox("Produit lié", options=list(liste_pf.keys()), format_func=lambda x: liste_pf[x], help=field_help("Produit lié", module="admin"))

                        st.markdown("**Informations commerciales**")
                        c1, c2 = st.columns(2)
                        format_val = c1.text_input("Format (ex: Sac 25kg)", help=field_help("Format (ex: Sac 25kg)", module="admin"))
                        prix = c2.number_input("Prix de vente défaut (DZD)", min_value=0.0, step=10.0, help=field_help("Prix de vente défaut (DZD)", module="admin"))

                        st.markdown("**Informations techniques (Production & Stocks)**")
                        c3, c4 = st.columns(2)
                        emballage_mp_id = c3.selectbox("Emballage principal", options=[""] + list(liste_emballage.keys()), format_func=lambda x: liste_emballage.get(x, "Aucun" if x == "" else x), help=field_help("Emballage principal", module="admin"))
                        poids_net = c4.number_input("Poids net (Kg/L)", min_value=0.01, step=1.0, help=field_help("Poids net (Kg/L)", module="admin"))

                        c5, c6 = st.columns(2)
                        unite = c5.selectbox("Unité de vente", options=unite_opts, help=field_help("Unité de vente", module="admin"))
                        facteur = c6.number_input("Facteur de conversion (vs unité prod)", min_value=0.001, value=1.0, step=0.1, help=field_help("Facteur de conversion (vs unité prod)", module="admin"))

                        if st.form_submit_button("Enregistrer", type="primary", on_click=_mark_admin_activity, help=field_help("Enregistrer", module="admin")):
                            _creation_confirmee(add_sku, {
                                "pf_id": pf_id, "format": format_val, "prix_vente_defaut": prix,
                                "emballage_mp_id": emballage_mp_id, "poids_net": poids_net, "unite_vente": unite,
                                "facteur_conversion": facteur
                            }, "SKU")
            else:
                st.warning("Créez d'abord un produit actif.")

        from modules.admin.catalog_search_view import render_catalog_search
        render_catalog_search("sku_conditionnement")
        if st.checkbox("Afficher / modifier le référentiel SKU",
                       value=False, key="ng_admin_full_sku_conditionnement", help=field_help("Afficher / modifier le référentiel SKU", module="admin")):
            df_produits = get_dataframe("Produits")
            pf_opts = []
            if not df_produits.empty and "pf_id" in df_produits.columns:
                pf_opts = [str(x) for x in df_produits["pf_id"].dropna().unique() if str(x).strip() not in ["", "None", "nan"]]

            df_mp = get_dataframe("MatieresPremieres")
            emballage_opts = []
            if not df_mp.empty and "categorie_mp" in df_mp.columns and "mp_id" in df_mp.columns:
                emballage_opts = [str(x) for x in df_mp[df_mp["categorie_mp"].isin(["EMBALLAGE", "EMBALLAGE_CONSOMMABLE"])]["mp_id"].dropna().unique()]

            config_sku = {
                "pf_id": pf_opts if pf_opts else [""],
                "emballage_mp_id": emballage_opts if emballage_opts else [""],
                "unite_vente": unite_opts
            }
            render_editable_dataframe("SkuConditionnement", "sku_id", can_write, config_sku)

    # --- LISTES DE CHOIX ---
    if active_panel == admin_panels[5]:
        show_context_help(st, "admin.listes")
        if can_write:
            if st.checkbox("Ouvrir la gestion des listes de choix",
                           value=False, key="ng_admin_open_reference_lists", help=field_help("Ouvrir la gestion des listes de choix", module="admin")):
                gerer_listes_reference()
            else:
                st.caption("Ouvrez la gestion pour consulter ou modifier les listes autorisées.")
        else:
            st.info("🔒 Mode lecture seule : vous ne pouvez pas modifier les listes.")


    # --- DOSSIERS EXONERATIONS ---
    if active_panel == admin_panels[6]:
        _revue_exonerations_tva_clients()

    if active_panel == admin_panels[7]:
        _revue_qualification_fiscale_sku()
        _revue_nextgen_preparation()


# ==========================================
# PAGE DE GESTION DES UTILISATEURS
# ==========================================
def show_user_management():
    """Affiche l'interface de gestion des accès, de la sécurité et des logs."""
    st.title("🔐 Sécurité & Utilisateurs")

    user_role = st.session_state.get("user", {}).get("role", "")
    # Un droit Administration/ecriture ne confère PAS l'autorité de sécurité.
    if not is_security_manager():
        st.error("Habilitation SECURITY_MANAGER requise.")
        return

    # st.tabs exécute les quatre sections, même masquées : l'annuaire et
    # les journaux ne doivent pas être lus à l'ouverture d'un formulaire.
    security_panels = (
        "Créer un Utilisateur", "Définir les Permissions",
        "Annuaire Existant", "Piste d'Audit (Logs)",
    )
    security_panel = st.selectbox(
        "Vue Sécurité", security_panels, key="_erp_security_active_panel",
        on_change=_mark_admin_activity,
        help="Le seul panneau sélectionné est exécuté.",
    )

    # ONGLET 1 : Création de compte
    if security_panel == security_panels[0]:
        st.subheader("Ajouter un nouvel accès", help=topic_help("admin.utilisateur"))
        show_context_help(st, "admin.utilisateur")
        with st.form("form_add_user", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                nom = st.text_input("Nom complet de l'employé *", help=field_help("Nom complet de l'employé *", module="admin"))
                login = st.text_input("Identifiant de connexion (ex: jdupont) *", help=field_help("Identifiant de connexion (ex: jdupont) *", module="admin"))
            with col2:
                role = st.selectbox("Rôle non privilégié *", STANDARD_ROLES, help=field_help("Rôle non privilégié *", module="admin"))
                mdp = st.text_input("Mot de passe temporaire *", type="password", help=field_help("Mot de passe temporaire *", module="admin"))

            submit_user = st.form_submit_button("Enregistrer l'utilisateur", use_container_width=True, help=field_help("Enregistrer l'utilisateur", module="admin"))

            if submit_user:
                if nom and login and role and mdp:
                    try:
                        nouveau_id = add_user(nom, login, mdp, role)
                        st.success(f"Utilisateur {nom} ({nouveau_id}) créé avec succès ! Le mot de passe a été crypté.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Une erreur est survenue : {e}")
                else:
                    st.warning("Veuillez remplir tous les champs obligatoires (*).")

    # ONGLET 2 : Gestion des permissions
    if security_panel == security_panels[1]:
        st.subheader("Attribuer des droits d'accès à un rôle", help=topic_help("admin.permissions"))
        show_context_help(st, "admin.permissions")
        st.info("Rappel : Les statuts doivent s'écrire 'OUI' ou 'NON'.")

        with st.form("form_add_perm", clear_on_submit=True):
            role_cible = st.selectbox("Rôle concerné *", STANDARD_ROLES, help=field_help("Rôle concerné *", module="admin"))
            modules_disponibles = STANDARD_MODULES
            module_cible = st.selectbox("Module de l'ERP", modules_disponibles, help=field_help("Module de l'ERP", module="admin"))

            col_l, col_e = st.columns(2)
            with col_l:
                droit_lecture = st.selectbox("Peut lire les données ?", ["OUI", "NON"], index=0, help=field_help("Peut lire les données ?", module="admin"))
            with col_e:
                droit_ecriture = st.selectbox("Peut modifier/créer des données ?", ["OUI", "NON"], index=1, help=field_help("Peut modifier/créer des données ?", module="admin"))

            submit_perm = st.form_submit_button("Ajouter la permission", use_container_width=True, help=field_help("Ajouter la permission", module="admin"))

            if submit_perm:
                if role_cible:
                    try:
                        add_permission(role_cible, module_cible, droit_lecture, droit_ecriture)
                        st.success(f"La permission sur le module '{module_cible}' a été ajoutée au rôle '{role_cible}'.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Une erreur est survenue : {e}")
                else:
                    st.warning("Veuillez saisir un nom de rôle.")

    # ONGLET 3 : Consultation rapide
    if security_panel == security_panels[2]:
        st.subheader("Annuaire des Utilisateurs", help=topic_help("admin.annuaire"))
        show_context_help(st, "admin.annuaire")
        df_users = get_users()
        if not df_users.empty:
            cols_a_afficher = [col for col in df_users.columns if col != "hash_mdp"]
            st.dataframe(df_users[cols_a_afficher], use_container_width=True, hide_index=True)
        else:
            st.write("Aucun utilisateur trouvé.")

        st.subheader("Matrice des Permissions", help=topic_help("admin.annuaire"))
        df_perms = get_permissions()
        if not df_perms.empty:
            st.dataframe(df_perms, use_container_width=True, hide_index=True)
        else:
            st.write("Aucune permission trouvée.")

    # ONGLET 4 : Piste d'audit (Logs)
    if security_panel == security_panels[3]:
        st.subheader("Historique des Actions (Audit Trail)", help=topic_help("admin.audit"))
        show_context_help(st, "admin.audit")
        st.info("Les créations sensibles réalisées via RPC sont auditées atomiquement ; les anciennes actions peuvent être en mode best-effort.")

        if st.button("🔄 Rafraîchir les logs", on_click=_mark_admin_activity, help=field_help("🔄 Rafraîchir les logs", module="admin")):
            pass

        df_logs = get_audit_logs()
        if not df_logs.empty:
            st.dataframe(df_logs, use_container_width=True, hide_index=True)
        else:
            st.write("Aucune activité enregistrée pour le moment.")