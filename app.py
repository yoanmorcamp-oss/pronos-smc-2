import base64
from datetime import datetime
import json
import os
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
from github import Github, GithubException

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="Pronos SMC - Saison 2026-2027",
    page_icon="logo.png",
    layout="wide",
)

MOT_DE_PASSE_ADMIN = "yoan"
PARTICIPANTS_INITIAUX = ["Nathéo", "Adri", "Allan", "Jo", "Vincent", "Tony", "Yoan"]
FUSEAU_HORAIRE = ZoneInfo("Europe/Paris")

EFFECTIF_SMC = [
    "Anthony Mandréa", "Yannis Clémentia", "Parfait Mandanda", "Nassim Titebah",
    "Diabé Bolumbu", "Sacha M'Baka", "Dennis Appiah", "Nazim Babaï",
    "Hugo Lamouliatte", "Josué Kimboma", "Freddy Bomo", "Gabin Tome",
    "Léo Milliner", "Zoumana Bagbema", "Mohamed El Idrissi", "Samuel Noireau-Dauriat",
    "Fahd El Khoumisti", "Ivann Botella", "Armand Gnanduillet", "Keelyan Portut",
    "Mohamed Hafid", "Salim Diakité", "Autre"
]

FICHIER_JSON = "donnees_pronos.json"
FICHIER_AUDIO = "chant_smc.mp3"


def _afficher_logo_centre(chemin_logo: str = "logo.png"):
    if not os.path.exists(chemin_logo):
        return
    try:
        with open(chemin_logo, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        st.markdown(
            f"""
            <div style="width: 100%; display: flex; justify-content: center; margin: 1.2rem auto 0.35rem auto;">
                <img
                    src="data:image/png;base64,{b64}"
                    alt="Logo SMC"
                    style="display: block; margin: 0 auto; width: 145px; max-width: 48vw; height: auto;"
                />
            </div>
            """,
            unsafe_allow_html=True,
        )
    except Exception:
        pass


def _afficher_ambiance_audio(chemin_audio: str = FICHIER_AUDIO):
    """Affiche un lecteur audio discret et centré si un fichier MP3/OGG est présent."""
    if not chemin_audio or not os.path.exists(chemin_audio):
        return
    try:
        ext = os.path.splitext(chemin_audio)[1].lower().lstrip(".")
        mime = "audio/mpeg" if ext == "mp3" else f"audio/{ext or 'mpeg'}"
        with open(chemin_audio, "rb") as f:
            b64_audio = base64.b64encode(f.read()).decode("utf-8")

        st.markdown(
            f"""
            <div style="
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                margin: 4px auto 16px auto;
                max-width: 420px;
                text-align: center;
            ">
                <div style="font-size: 0.85rem; font-weight: 700; color: #002D62; margin-bottom: 4px;">
                    📣 Ambiance tribune SMC
                </div>
                <audio controls preload="none" style="width: 100%; max-width: 340px; height: 36px;">
                    <source src="data:{mime};base64,{b64_audio}" type="{mime}">
                </audio>
            </div>
            """,
            unsafe_allow_html=True,
        )
    except Exception:
        pass


def _afficher_animation_noel(forcer_active: bool = False):
    """Affiche une animation de Noël (flocons + Père Noël) en décembre."""
    est_decembre = datetime.now(FUSEAU_HORAIRE).month == 12
    if not (forcer_active or est_decembre):
        return

    st.markdown(
        """
        <style>
            .noel-layer {
                position: fixed;
                inset: 0;
                width: 100vw;
                height: 100vh;
                pointer-events: none;
                z-index: 9998;
                overflow: hidden;
            }
            .flocon {
                position: fixed;
                top: -2rem;
                color: #1d5fa7;
                text-shadow: 0 0 4px #ffffff, 0 1px 3px rgba(0, 45, 98, 0.35);
                user-select: none;
                pointer-events: none;
                animation-name: chute-flocon;
                animation-timing-function: linear;
                animation-iteration-count: infinite;
            }
            @keyframes chute-flocon {
                0% {
                    transform: translate3d(0, -10vh, 0) rotate(0deg);
                    opacity: 0.9;
                }
                50% {
                    transform: translate3d(18px, 50vh, 0) rotate(180deg);
                    opacity: 0.95;
                }
                100% {
                    transform: translate3d(-12px, 108vh, 0) rotate(360deg);
                    opacity: 0.7;
                }
            }
            .pere-noel-anim {
                position: fixed;
                top: 14%;
                left: -120px;
                font-size: clamp(2rem, 5vw, 3rem);
                user-select: none;
                pointer-events: none;
                z-index: 9999;
                animation: traîneau-noel 14s linear infinite;
            }
            @keyframes traîneau-noel {
                0% {
                    transform: translate3d(-10vw, 0px, 0) rotate(-3deg);
                }
                25% {
                    transform: translate3d(25vw, -10px, 0) rotate(3deg);
                }
                50% {
                    transform: translate3d(55vw, 6px, 0) rotate(-3deg);
                }
                75% {
                    transform: translate3d(85vw, -8px, 0) rotate(3deg);
                }
                100% {
                    transform: translate3d(115vw, 0px, 0) rotate(-2deg);
                }
            }
            @media (prefers-reduced-motion: reduce) {
                .flocon, .pere-noel-anim {
                    animation: none !important;
                }
            }
        </style>

        <div class="noel-layer" aria-hidden="true">
            <div class="flocon" style="left: 5%; font-size: 1.05rem; animation-duration: 9s; animation-delay: 0s;">❄</div>
            <div class="flocon" style="left: 14%; font-size: 1.4rem; animation-duration: 11s; animation-delay: -3s;">❅</div>
            <div class="flocon" style="left: 24%; font-size: 0.95rem; animation-duration: 8.5s; animation-delay: -5s;">❄</div>
            <div class="flocon" style="left: 35%; font-size: 1.5rem; animation-duration: 12s; animation-delay: -2s;">❆</div>
            <div class="flocon" style="left: 46%; font-size: 1.1rem; animation-duration: 9.5s; animation-delay: -7s;">❄</div>
            <div class="flocon" style="left: 58%; font-size: 1.35rem; animation-duration: 10.5s; animation-delay: -4s;">❅</div>
            <div class="flocon" style="left: 69%; font-size: 1rem; animation-duration: 8s; animation-delay: -6s;">❄</div>
            <div class="flocon" style="left: 80%; font-size: 1.45rem; animation-duration: 11.5s; animation-delay: -1s;">❆</div>
            <div class="flocon" style="left: 91%; font-size: 1.15rem; animation-duration: 9.2s; animation-delay: -8s;">❄</div>
            <div class="pere-noel-anim">🎅🛷</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _nettoyer_df_bonus(df_bonus):
    if df_bonus is None or df_bonus.empty:
        return pd.DataFrame(columns=["Participant", "Points Bonus"])

    df = df_bonus.copy()
    rename_map = {}
    for col in df.columns:
        low = str(col).strip().lower()
        if low in ("participant", "pseudo", "joueur", "nom"):
            rename_map[col] = "Participant"
        elif low in ("points bonus", "bonus", "points_bonus", "pts bonus"):
            rename_map[col] = "Points Bonus"
    if rename_map:
        df = df.rename(columns=rename_map)

    if "Participant" not in df.columns:
        df["Participant"] = ""
    if "Points Bonus" not in df.columns:
        df["Points Bonus"] = 0

    df["Participant"] = df["Participant"].fillna("").astype(str).str.strip()
    df = df[df["Participant"] != ""]
    df["Points Bonus"] = pd.to_numeric(df["Points Bonus"], errors="coerce").fillna(0).astype(int)

    if df.empty:
        return pd.DataFrame(columns=["Participant", "Points Bonus"])

    return df.groupby("Participant", as_index=False)["Points Bonus"].sum()


def ajouter_points_bonus(participant: str, points: int):
    participant = str(participant).strip()
    if not participant:
        return

    if "bonus" not in st.session_state or st.session_state.bonus is None:
        st.session_state.bonus = pd.DataFrame(columns=["Participant", "Points Bonus"])

    df_b = _nettoyer_df_bonus(st.session_state.bonus)
    masque = df_b["Participant"] == participant
    if masque.any():
        df_b.loc[masque, "Points Bonus"] = df_b.loc[masque, "Points Bonus"] + int(points)
    else:
        nouvelle = pd.DataFrame({"Participant": [participant], "Points Bonus": [int(points)]})
        df_b = pd.concat([df_b, nouvelle], ignore_index=True)

    st.session_state.bonus = df_b.groupby("Participant", as_index=False)["Points Bonus"].sum()
    sauvegarder_donnees()


def est_match_ouvert(row) -> bool:
    res = str(row.get("Résultat", "")).strip()
    if res != "" and res.lower() != "nan":
        return False

    date_str = str(row.get("Date", "")).strip()
    heure_str = str(row.get("Heure", "")).strip() or "00:00"
    try:
        fmt = "%Y-%m-%d %H:%M:%S" if len(heure_str.split(":")) == 3 else "%Y-%m-%d %H:%M"
        dt_match = datetime.strptime(f"{date_str} {heure_str}", fmt).replace(tzinfo=FUSEAU_HORAIRE)
        maintenant = datetime.now(FUSEAU_HORAIRE)
        return maintenant < dt_match
    except Exception:
        return True


# --- GITHUB / DONNÉES ---
def get_github_repo():
    try:
        if "GITHUB_TOKEN" in st.secrets:
            g = Github(st.secrets["GITHUB_TOKEN"])
            repo_name = st.secrets.get("GITHUB_REPO", "")
            if repo_name:
                return g.get_repo(repo_name)
    except Exception:
        pass
    return None


def charger_donnees():
    df_matchs = pd.DataFrame(
        columns=["ID Match", "Adversaire", "Date", "Heure", "Résultat", "Score Réel", "Buteurs"]
    )
    df_pronos = pd.DataFrame(
        columns=["Participant", "Match", "Prono (1N2)", "Score", "Buteur", "Doublé ?", "Points"]
    )
    df_bonus = pd.DataFrame(columns=["Participant", "Points Bonus"])
    passwords = {}
    feedbacks_vus = {}

    data = None
    repo = get_github_repo()
    if repo:
        try:
            content = repo.get_contents(FICHIER_JSON)
            data = json.loads(content.decoded_content.decode("utf-8"))
        except Exception:
            pass

    if data is None and os.path.exists(FICHIER_JSON):
        try:
            with open(FICHIER_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass

    if data:
        if "matchs" in data and data["matchs"]:
            df_matchs = pd.DataFrame(data["matchs"])
        if "pronos" in data and data["pronos"]:
            df_pronos = pd.DataFrame(data["pronos"])
            if "Participant" in df_pronos.columns:
                df_pronos["Participant"] = df_pronos["Participant"].fillna("").astype(str).str.strip()
                df_pronos = df_pronos[df_pronos["Participant"] != ""]
        if "bonus" in data and data["bonus"]:
            df_bonus = _nettoyer_df_bonus(pd.DataFrame(data["bonus"]))
        if "passwords" in data and data["passwords"]:
            passwords = {
                str(k).strip(): v
                for k, v in data["passwords"].items()
                if str(k).strip() != ""
            }
        if "feedbacks_vus" in data and isinstance(data["feedbacks_vus"], dict):
            feedbacks_vus = {
                str(k).strip(): list(dict.fromkeys(str(x) for x in v))
                for k, v in data["feedbacks_vus"].items()
                if str(k).strip() != "" and isinstance(v, list)
            }

    return df_matchs, df_pronos, df_bonus, passwords, feedbacks_vus


def _get_feedbacks_vus_dict() -> dict:
    fv = st.session_state.get("feedbacks_vus")
    if not isinstance(fv, dict):
        fv = {}
        st.session_state.feedbacks_vus = fv
    return fv


def sauvegarder_donnees():
    st.session_state.bonus = _nettoyer_df_bonus(st.session_state.bonus)
    if not st.session_state.pronos.empty and "Participant" in st.session_state.pronos.columns:
        st.session_state.pronos["Participant"] = st.session_state.pronos["Participant"].fillna("").astype(str).str.strip()
        st.session_state.pronos = st.session_state.pronos[st.session_state.pronos["Participant"] != ""]

    data = {
        "matchs": st.session_state.matchs.to_dict(orient="records"),
        "pronos": st.session_state.pronos.to_dict(orient="records"),
        "bonus": st.session_state.bonus.to_dict(orient="records"),
        "passwords": st.session_state.passwords,
        "feedbacks_vus": _get_feedbacks_vus_dict(),
    }
    json_str = json.dumps(data, ensure_ascii=False, indent=4)
    with open(FICHIER_JSON, "w", encoding="utf-8") as f:
        f.write(json_str)

    repo = get_github_repo()
    if repo:
        try:
            file = repo.get_contents(FICHIER_JSON)
            repo.update_file(FICHIER_JSON, "Mise à jour pronos", json_str, file.sha)
        except GithubException:
            try:
                repo.create_file(FICHIER_JSON, "Création pronos", json_str)
            except Exception:
                pass


if "init" not in st.session_state:
    m, p, b, pw, fv = charger_donnees()
    st.session_state.matchs = m
    st.session_state.pronos = p
    st.session_state.bonus = b
    st.session_state.passwords = pw
    st.session_state.feedbacks_vus = fv
    st.session_state.init = True

_get_feedbacks_vus_dict()

if "message_validation" not in st.session_state:
    st.session_state.message_validation = ""

if "joueur_actif" not in st.session_state:
    st.session_state.joueur_actif = ""


def calculer_points(sauvegarder=True):
    if st.session_state.pronos.empty or st.session_state.matchs.empty:
        return
    for idx, row_p in st.session_state.pronos.iterrows():
        m_id = str(row_p["Match"]).strip()
        match_info = st.session_state.matchs[
            st.session_state.matchs["ID Match"].str.strip() == m_id
        ]
        if not match_info.empty:
            m_row = match_info.iloc[0]
            res_reel = str(m_row["Résultat"]).strip()
            score_reel = (
                str(m_row["Score Réel"])
                .strip()
                .replace(" ", "")
                .replace("–", "-")
                .replace("/", "-")
            )
            buteurs_reels = [
                b.strip().lower()
                for b in str(m_row["Buteurs"]).split(",")
                if b.strip()
            ]
            compteur_buts = {b: buteurs_reels.count(b) for b in set(buteurs_reels)}

            pts = 0
            prono_1n2_str = str(row_p["Prono (1N2)"]).strip()
            p_1n2 = prono_1n2_str.split()[0] if prono_1n2_str else ""
            p_score = (
                str(row_p["Score"])
                .strip()
                .replace(" ", "")
                .replace("–", "-")
                .replace("/", "-")
            )
            p_buteur = str(row_p["Buteur"]).strip()
            p_double = str(row_p["Doublé ?"]).strip()

            if res_reel and p_1n2 == res_reel:
                pts += 2
            if score_reel and p_score == score_reel:
                pts += 10

            choix_buteurs = [
                b.strip() for b in p_buteur.split(",") if b.strip() and b != "nan"
            ]
            for b in choix_buteurs:
                if b.lower() in compteur_buts and compteur_buts[b.lower()] > 0:
                    pts += 3

            if p_double and p_double != "Aucun" and p_double != "nan":
                if compteur_buts.get(p_double.lower(), 0) >= 2:
                    pts += 5
                else:
                    pts -= 3

            st.session_state.pronos.loc[idx, "Points"] = int(pts)
        else:
            st.session_state.pronos.loc[idx, "Points"] = 0
    if sauvegarder:
        sauvegarder_donnees()


def _joueur_a_deja_prono_match(joueur: str, id_match: str) -> bool:
    if not joueur or not id_match or st.session_state.pronos.empty:
        return False
    df_p = st.session_state.pronos
    if "Participant" not in df_p.columns or "Match" not in df_p.columns:
        return False
    mask = (
        df_p["Participant"].astype(str).str.strip() == str(joueur).strip()
    ) & (df_p["Match"].astype(str).str.strip() == str(id_match).strip())
    return bool(mask.any())


def afficher_bandeau_saison_2026_2027(joueur_connecte: str = ""):
    """Affiche 'Prono à valider : <Match>' centré sous Saison 2026-2027 tant que le match
    n'a pas commencé et que le joueur connecté n'a pas encore validé son prono.
    """
    if st.session_state.matchs.empty:
        return

    ouverts = st.session_state.matchs[st.session_state.matchs.apply(est_match_ouvert, axis=1)]
    if ouverts.empty:
        return

    for _, row_m in ouverts.iterrows():
        id_m = str(row_m.get("ID Match", "")).strip()
        if not id_m:
            continue
        if joueur_connecte and _joueur_a_deja_prono_match(joueur_connecte, id_m):
            continue

        date_m = str(row_m.get("Date", "")).strip()
        heure_m = str(row_m.get("Heure", "")).strip()
        infos_horaire = f"Limite : <b>{date_m} {heure_m}</b>".strip() if (date_m or heure_m) else ""
        texte_complet = f"⚽ <b>Prono à valider : {id_m}</b>   {infos_horaire}".strip()

        st.markdown(
            f"""
            <div style="
                background-color: #e8f1fb;
                color: #002D62;
                border-radius: 10px;
                padding: 12px 16px;
                margin: 8px auto 18px auto;
                max-width: 760px;
                text-align: center;
                font-size: 0.98rem;
                box-shadow: 0 1px 3px rgba(0, 45, 98, 0.08);
            ">
                {texte_complet}
            </div>
            """,
            unsafe_allow_html=True,
        )


def afficher_feedback_resultat_unique(joueur: str):
    """Affiche le message de félicitations ou de chambrage EN GRAND une seule fois
    uniquement pour le DERNIER match terminé (sans remonter aux anciens matchs).
    """
    if not joueur or st.session_state.matchs.empty or st.session_state.pronos.empty:
        return

    matchs_avec_res = st.session_state.matchs[
        st.session_state.matchs["Résultat"].fillna("").astype(str).str.strip() != ""
    ]
    if matchs_avec_res.empty:
        return

    m_row = matchs_avec_res.iloc[-1]

    id_m = str(m_row.get("ID Match", "")).strip()
    res_reel = str(m_row.get("Résultat", "")).strip()
    score_reel = str(m_row.get("Score Réel", "")).strip()
    buteurs_reels = [
        b.strip().lower()
        for b in str(m_row.get("Buteurs", "")).split(",")
        if b.strip()
    ]
    compteur_buts = {b: buteurs_reels.count(b) for b in set(buteurs_reels)}

    if not id_m or not res_reel:
        return

    fv_dict = _get_feedbacks_vus_dict()
    if not isinstance(fv_dict.get(joueur), list):
        fv_dict[joueur] = []
    vus_joueur = fv_dict[joueur]
    vus_session = st.session_state.setdefault("feedbacks_vus_session", set())

    jeton_res = f"{id_m}::{res_reel}::{score_reel}"
    cle_session = f"{joueur}::{jeton_res}"
    if jeton_res in vus_joueur or cle_session in vus_session:
        return

    prono_j = st.session_state.pronos[
        (st.session_state.pronos["Participant"].astype(str).str.strip() == joueur)
        & (st.session_state.pronos["Match"].astype(str).str.strip() == id_m)
    ]
    if prono_j.empty:
        return

    p_row = prono_j.iloc[0]
    pts = int(pd.to_numeric(p_row.get("Points", 0), errors="coerce") or 0)
    p_double = str(p_row.get("Doublé ?", "")).strip()
    doubler_rate = bool(
        p_double
        and p_double not in ("Aucun", "nan", "None", "")
        and compteur_buts.get(p_double.lower(), 0) < 2
    )

    score_txt = f" ({score_reel})" if score_reel else ""
    if pts >= 10:
        emoji = "🏆"
        titre = f"Énorme coup {joueur} sur {id_m}{score_txt} !"
        detail = f"Tu empoches <b>{pts} pts</b> — le classement tremble !"
        bordure = "#1b7f4b"
        fond = "#eaf7ef"
    elif doubler_rate:
        emoji = "😬"
        titre = f"Chambrage pour {joueur} sur {id_m}{score_txt} !"
        detail = f"Le doublé annoncé sur <i>{p_double}</i> n'est pas tombé (<b>{pts} pts</b>)."
        bordure = "#c97a00"
        fond = "#fff7e6"
    elif pts == 0:
        emoji = "😂"
        titre = f"0 pointé pour {joueur} sur {id_m}{score_txt}..."
        detail = "Le coach de Caen n'avait pas prévu ça, revanche au prochain match !"
        bordure = "#E30613"
        fond = "#fdecee"
    else:
        emoji = "👏"
        titre = f"Bien joué {joueur} sur {id_m}{score_txt} !"
        detail = f"Tu marques <b>{pts} pts</b> sur ce match."
        bordure = "#002D62"
        fond = "#e8f1fb"

    st.markdown(
        f"""
        <div style="
            background-color: {fond};
            color: #002D62;
            border-left: 7px solid {bordure};
            border-radius: 14px;
            padding: 20px 22px;
            margin: 14px auto 22px auto;
            max-width: 860px;
            text-align: center;
            box-shadow: 0 4px 14px rgba(0, 45, 98, 0.12);
        ">
            <div style="font-size: 2.1rem; line-height: 1.2; margin-bottom: 6px;">{emoji}</div>
            <div style="font-size: 1.35rem; font-weight: 800; margin-bottom: 8px;">{titre}</div>
            <div style="font-size: 1.1rem; line-height: 1.4;">{detail}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    vus_session.add(cle_session)
    if jeton_res not in vus_joueur:
        vus_joueur.append(jeton_res)
        sauvegarder_donnees()


try:
    calculer_points(sauvegarder=False)
except Exception:
    pass

st.markdown(
    """
    <style>
        .stApp {
            background-color: #f4f6f9 !important;
            color: #002D62 !important;
        }
        h1, h2, h3, .stMarkdown p, .stMarkdown li, span {
            color: #002D62;
        }
        label, .stWidgetLabel, .stSelectbox label, .stTextInput label, .stMultiSelect label {
            color: #002D62 !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }
        .block-container {
            max-width: 1050px;
            padding-top: 2.75rem;
            padding-left: 1rem;
            padding-right: 1rem;
            margin: 0 auto !important;
        }
        .titre-smc {
            text-align: center;
            margin-top: 0.4rem;
            margin-bottom: 0.25rem;
            font-size: clamp(1.25rem, 4.2vw, 2.35rem);
            font-weight: 800;
            color: #002D62 !important;
            line-height: 1.25;
        }
        .saison-smc {
            text-align: center;
            color: #E30613 !important;
            font-weight: 800;
            font-size: 1.05rem;
            margin-bottom: 0.75rem;
        }
        @media (max-width: 640px) {
            .block-container {
                padding-top: 2.25rem !important;
                padding-left: 0.75rem !important;
                padding-right: 0.75rem !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

_afficher_logo_centre("logo.png")

st.markdown(
    "<div class='titre-smc'>🔴🔵 CONCOURS DE PRONOS - SMC 🔴🔵</div>",
    unsafe_allow_html=True,
)
st.markdown(
    "<div class='saison-smc'>Saison 2026-2027</div>",
    unsafe_allow_html=True,
)

afficher_bandeau_saison_2026_2027(st.session_state.get("joueur_actif", ""))
_afficher_ambiance_audio(FICHIER_AUDIO)
_afficher_animation_noel()

menu = st.sidebar.radio(
    "📌 Navigation",
    ["📝 Faire mon Prono", "🏆 Classement", "👥 Participants", "⚙️ Espace Admin"],
)


def get_participants():
    p_pronos = (
        st.session_state.pronos["Participant"].dropna().astype(str).str.strip().unique().tolist()
        if not st.session_state.pronos.empty
        and "Participant" in st.session_state.pronos.columns
        else []
    )
    df_b_clean = _nettoyer_df_bonus(st.session_state.bonus)
    p_bonus = df_b_clean["Participant"].unique().tolist() if not df_b_clean.empty else []

    tous = {
        p.strip()
        for p in (PARTICIPANTS_INITIAUX + p_pronos + p_bonus)
        if p and str(p).strip() != ""
    }
    return sorted(list(tous))


# --- 1. FAIRE MON PRONO ---
if menu == "📝 Faire mon Prono":
    st.header("✍️ Enregistrer ton Pronostic")

    if st.session_state.message_validation:
        st.success(st.session_state.message_validation)
        st.session_state.message_validation = ""

    if st.session_state.matchs.empty:
        st.warning("⚠️ Aucun match trouvé. Va dans l'Espace Admin pour créer un match !")
    else:
        matchs_ouverts = st.session_state.matchs[
            st.session_state.matchs.apply(est_match_ouvert, axis=1)
        ]
        matchs_visibles = matchs_ouverts["ID Match"].tolist()

        choix_p = st.selectbox("Pseudo", get_participants() + ["➕ Nouveau"])

        nom_u, acces = "", False
        if choix_p == "➕ Nouveau":
            st.session_state.joueur_actif = ""
            nom_u = st.text_input("Nouveau pseudo :").strip()
            mdp_n = st.text_input("Crée ton mot de passe :", type="password")
            if st.button("Valider la création"):
                if not nom_u:
                    st.error("Merci d'indiquer un pseudo.")
                elif nom_u in get_participants():
                    st.error("Ce pseudo existe déjà !")
                elif not mdp_n:
                    st.error("Mot de passe vide.")
                else:
                    st.session_state.passwords[nom_u] = mdp_n
                    st.session_state.joueur_actif = nom_u
                    ajouter_points_bonus(nom_u, 0)
                    st.session_state.message_validation = (
                        f"🎉 Bienvenue {nom_u} ! Ton profil a bien été créé."
                    )
                    st.rerun()
        else:
            nom_u = choix_p
            if nom_u not in st.session_state.passwords:
                st.session_state.joueur_actif = ""
                st.info(f"🔒 Première connexion pour {nom_u}. Crée ton mot de passe :")
                mdp_c = st.text_input("Mot de passe :", type="password")
                if st.button("Enregistrer"):
                    if mdp_c:
                        st.session_state.passwords[nom_u] = mdp_c
                        st.session_state.joueur_actif = nom_u
                        sauvegarder_donnees()
                        st.success("Mot de passe enregistré !")
                        st.rerun()
            else:
                mdp_s = st.text_input(f"Mot de passe pour {nom_u} :", type="password")
                if mdp_s == st.session_state.passwords[nom_u]:
                    acces = True
                    st.session_state.joueur_actif = nom_u
                else:
                    st.session_state.joueur_actif = ""
                    if mdp_s:
                        st.error("Incorrect.")

        if acces and nom_u:
            afficher_feedback_resultat_unique(nom_u)

            if not matchs_visibles:
                st.info(
                    "⏳ Aucun match ouvert aux pronostics pour le moment (matchs déjà clôturés ou coup d'envoi déjà donné)."
                )
            else:
                match_c = st.selectbox("Sélectionne le match", matchs_visibles)
                existing = st.session_state.pronos[
                    (st.session_state.pronos["Participant"] == nom_u)
                    & (st.session_state.pronos["Match"] == match_c)
                ]

                if not existing.empty:
                    r = existing.iloc[0]
                    st.info(
                        f"📌 Prono actuel — 1N2 : **{r['Prono (1N2)']}** | Score : **{r['Score']}** | Buteur : **{r['Buteur']}**"
                    )

                p_1n2 = st.selectbox("1N2", ["1 (Victoire Caen)", "N (Nul)", "2 (Défaite)"])
                p_score = st.text_input("Score exact (ex: 2-0)")
                buteurs_sel = st.multiselect("Buteurs", EFFECTIF_SMC)
                double_sel = st.selectbox("Doublé ?", ["Aucun"] + buteurs_sel)

                if st.button("Valider mon Prono 🚀"):
                    c_clean = p_1n2.split()[0]
                    b_str = ", ".join(buteurs_sel) if buteurs_sel else "Aucun"
                    score_clean = p_score.strip() if p_score.strip() else "-"
                    if not existing.empty:
                        idx = existing.index[0]
                        st.session_state.pronos.loc[
                            idx, ["Prono (1N2)", "Score", "Buteur", "Doublé ?"]
                        ] = [c_clean, score_clean, b_str, double_sel]
                    else:
                        new_r = pd.DataFrame(
                            {
                                "Participant": [nom_u],
                                "Match": [match_c],
                                "Prono (1N2)": [c_clean],
                                "Score": [score_clean],
                                "Buteur": [b_str],
                                "Doublé ?": [double_sel],
                                "Points": [0],
                            }
                        )
                        st.session_state.pronos = pd.concat(
                            [st.session_state.pronos, new_r], ignore_index=True
                        )
                    calculer_points(sauvegarder=True)
                    st.session_state.message_validation = (
                        f"✅ Pronostic validé pour **{nom_u}** sur **{match_c}** "
                        f"(1N2 : **{c_clean}**, Score : **{score_clean}**, Buteurs : **{b_str}**, Doublé : **{double_sel}**)."
                    )
                    st.rerun()

                st.markdown("---")
                st.subheader(f"📊 Suivi des validations pour le match : {match_c}")
                st.caption("Seul le statut de validation est visible ici ; les choix restent confidentiels.")
                tous_participants = get_participants()
                pronos_match = (
                    st.session_state.pronos[st.session_state.pronos["Match"] == match_c]
                    if not st.session_state.pronos.empty
                    and "Match" in st.session_state.pronos.columns
                    else pd.DataFrame()
                )
                ont_prono = (
                    pronos_match["Participant"].tolist()
                    if not pronos_match.empty
                    and "Participant" in pronos_match.columns
                    else []
                )
                suivi_rows = [
                    {
                        "Participant": p,
                        "Statut": "✅ A pronostiqué 🎯" if p in ont_prono else "❌ En attente ⏳",
                    }
                    for p in tous_participants
                ]
                st.dataframe(pd.DataFrame(suivi_rows), use_container_width=True)

# --- 2. CLASSEMENT ---
elif menu == "🏆 Classement":
    st.header("🏆 Classement Général")
    try:
        calculer_points(sauvegarder=False)
    except Exception:
        pass

    if (
        not st.session_state.pronos.empty
        and "Participant" in st.session_state.pronos.columns
        and "Points" in st.session_state.pronos.columns
    ):
        p_clean = st.session_state.pronos.copy()
        p_clean["Participant"] = p_clean["Participant"].fillna("").astype(str).str.strip()
        p_clean = p_clean[p_clean["Participant"] != ""]
        p_clean["Points"] = pd.to_numeric(p_clean["Points"], errors="coerce").fillna(0)
        df_p = p_clean.groupby("Participant", as_index=False)["Points"].sum()
    else:
        df_p = pd.DataFrame(columns=["Participant", "Points"])

    df_b = _nettoyer_df_bonus(st.session_state.bonus)

    if not df_p.empty or not df_b.empty:
        comp = pd.merge(df_p, df_b, on="Participant", how="outer").fillna(0)
        comp["Participant"] = comp["Participant"].astype(str).str.strip()
        comp = comp[comp["Participant"] != ""]
        comp["Points Pronos"] = pd.to_numeric(comp["Points"], errors="coerce").fillna(0).astype(int)
        comp["Points Bonus"] = pd.to_numeric(comp["Points Bonus"], errors="coerce").fillna(0).astype(int)
        comp["Points Total"] = comp["Points Pronos"] + comp["Points Bonus"]
        final = (
            comp[["Participant", "Points Pronos", "Points Bonus", "Points Total"]]
            .sort_values(by="Points Total", ascending=False)
            .reset_index(drop=True)
        )
        final.index += 1
        st.dataframe(final, use_container_width=True)
    else:
        st.info("Classement vide.")

# --- 3. PARTICIPANTS ---
elif menu == "👥 Participants":
    st.header("👥 Participants")
    st.write(", ".join(get_participants()))

# --- 4. ESPACE ADMIN ---
elif menu == "⚙️ Espace Admin":
    st.header("⚙️ Espace Organisateur")
    mdp_adm = st.text_input("Mot de passe admin :", type="password")
    if mdp_adm == MOT_DE_PASSE_ADMIN:
        st.success("Autorisé !")
        t1, t2, t3 = st.tabs(["➕ Ajouter Match", "🎯 Résultats", "➕ Bonus"])
        with t1:
            with st.form("f_m"):
                id_m = st.text_input("Nom du Match")
                adv = st.text_input("Adversaire")
                d_m = st.date_input("Date")
                h_m = st.time_input("Heure")
                if st.form_submit_button("Créer"):
                    if id_m:
                        new_m = pd.DataFrame(
                            {
                                "ID Match": [id_m],
                                "Adversaire": [adv],
                                "Date": [str(d_m)],
                                "Heure": [h_m.strftime("%H:%M")],
                                "Résultat": [""],
                                "Score Réel": [""],
                                "Buteurs": [""],
                            }
                        )
                        st.session_state.matchs = pd.concat(
                            [st.session_state.matchs, new_m], ignore_index=True
                        )
                        sauvegarder_donnees()
                        st.success("Créé !")
                        st.rerun()
        with t2:
            if not st.session_state.matchs.empty:
                m_sel = st.selectbox("Match", st.session_state.matchs["ID Match"].tolist())
                with st.form("f_res"):
                    r_form = st.selectbox("Vainqueur", ["", "1", "N", "2"])
                    s_reel = st.text_input("Score (ex: 2-1)")
                    b_reel = st.text_input("Buteurs (séparés par des virgules)")
                    if st.form_submit_button("Enregistrer"):
                        idx_m = st.session_state.matchs[
                            st.session_state.matchs["ID Match"] == m_sel
                        ].index[0]
                        st.session_state.matchs.loc[
                            idx_m, ["Résultat", "Score Réel", "Buteurs"]
                        ] = [r_form, s_reel, b_reel]
                        calculer_points(sauvegarder=True)
                        st.success("Enregistré !")
                        st.rerun()
        with t3:
            with st.form("f_pts"):
                p_c = st.selectbox("Participant", get_participants())
                pts_add = st.number_input("Points bonus", value=0, step=1)
                if st.form_submit_button("Ajouter"):
                    ajouter_points_bonus(p_c, int(pts_add))
                    st.success("Ajouté !")
                    st.rerun()
    elif mdp_adm != "":
        st.error("Incorrect.")
