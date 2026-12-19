import base64
import html
import json
import math
import streamlit as st

# ---------------------------------------------------------------------------
# 1. CONFIGURATION & STYLE (masquer Deploy et garder le bouton sidebar visible)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SolarLab Maroc - Étude Photovoltaïque",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
.stDeployButton,
[data-testid="stDeployButton"],
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"] {display: none !important;}
[data-testid="stToolbarActions"],
[data-testid="stActionButton"],
[data-testid="stStatusWidget"] {
    display: none !important;
    visibility: hidden !important;
}
.block-container {
    padding-top: 3.4rem !important;
    padding-bottom: 4rem !important;
}
@media (max-width: 768px) {
    .block-container {
        padding-top: 3.2rem !important;
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
    }
}
div[data-testid="stDecoration"] {display: none !important;}
header[data-testid="stHeader"] {
    background: transparent !important;
    visibility: visible !important;
    pointer-events: none !important;
    z-index: 999990 !important;
}
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"],
header[data-testid="stHeader"] button[aria-label*="sidebar" i] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
    z-index: 1000000 !important;
}
[data-testid="collapsedControl"] button,
[data-testid="stSidebarCollapsedControl"] button,
button[data-testid="stExpandSidebarButton"],
header[data-testid="stHeader"] button[aria-label*="sidebar" i] {
    background: #0f2744 !important;
    border: 1.5px solid #fbbf24 !important;
    border-radius: 8px !important;
    color: #fbbf24 !important;
    width: 38px !important;
    height: 38px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.30) !important;
}
[data-testid="collapsedControl"] svg,
[data-testid="stSidebarCollapsedControl"] svg,
button[data-testid="stExpandSidebarButton"] svg,
button[data-testid="stExpandSidebarButton"] span {
    color: #fbbf24 !important;
    fill: #fbbf24 !important;
}
.kpi-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-top: 4px solid #0284c7;
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 10px;
}
.kpi-card-amber {border-top-color: #f59e0b;}
.kpi-card-green {border-top-color: #059669;}
.kpi-card-navy {border-top-color: #0f2744;}
.kpi-label {font-size: 0.80rem; color: #64748b; font-weight: 600; margin-bottom: 2px;}
.kpi-value {font-size: 1.35rem; color: #0f172a; font-weight: 700;}
.kpi-sub {font-size: 0.75rem; color: #475569; margin-top: 2px;}
.mod-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 14px 16px;
    min-height: 125px;
    margin-bottom: 8px;
}
.mod-title {font-size: 1.02rem; font-weight: 700; color: #0f2744; margin-bottom: 6px;}
.mod-desc {font-size: 0.87rem; color: #475569; line-height: 1.4;}
html, body, .stApp,
[data-testid="stSlider"],
[data-testid="stSlider"] *,
[data-baseweb="slider"],
[data-baseweb="slider"] * {
    direction: ltr !important;
}
[data-baseweb="slider"] {
    text-align: left !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 2. DONNÉES TECHNIQUES (Villes Maroc, Modules STC, Batteries, Appareils)
# ---------------------------------------------------------------------------
PAGES = [
    "🏠 Accueil",
    "📈 1. Courbes I-V & P-V",
    "🔋 2. Profil 24h & SOC",
    "📐 3. Inclinaison & Saisons",
    "⚡ 4. Dimensionnement & Câblage",
]

VILLES = {
    "Agadir": {"psh": 5.5, "lat": 30.4},
    "Marrakech": {"psh": 5.6, "lat": 31.6},
    "Ouarzazate": {"psh": 6.2, "lat": 30.9},
    "Laâyoune": {"psh": 6.0, "lat": 27.1},
    "Fès": {"psh": 5.1, "lat": 34.0},
    "Casablanca": {"psh": 4.9, "lat": 33.6},
    "Rabat": {"psh": 4.8, "lat": 34.0},
    "Tanger": {"psh": 4.6, "lat": 35.8},
}

# Paramètres typiques monocristallin PERC en conditions STC (1000 W/m², 25 °C)
PANNEAUX = {
    "400 W": {
        "pmp": 400.0, "voc": 37.2, "isc": 13.75, "vmp": 31.0, "imp": 12.90,
        "ns": 54, "surface": 1.95, "prix": 950,
    },
    "450 W": {
        "pmp": 450.0, "voc": 41.5, "isc": 13.85, "vmp": 34.5, "imp": 13.05,
        "ns": 60, "surface": 2.16, "prix": 1050,
    },
    "550 W": {
        "pmp": 550.0, "voc": 49.8, "isc": 13.98, "vmp": 41.9, "imp": 13.13,
        "ns": 72, "surface": 2.58, "prix": 1300,
    },
    "600 W": {
        "pmp": 600.0, "voc": 41.7, "isc": 18.42, "vmp": 34.6, "imp": 17.34,
        "ns": 60, "surface": 2.83, "prix": 1450,
    },
}

BATTERIES = {
    "GEL 12V 200Ah": {
        "dod": 0.50, "cap_ah": 200, "v_unit": 12, "v_ch_unit": 14.4,
        "eta_ch": 0.88, "eta_dech": 0.92, "prix": 3000,
    },
    "Lithium LiFePO4 12V 100Ah": {
        "dod": 0.80, "cap_ah": 100, "v_unit": 12, "v_ch_unit": 14.2,
        "eta_ch": 0.95, "eta_dech": 0.96, "prix": 4200,
    },
}

DEFAULT_APPAREILS = {
    "Ampoules LED": {"nb": 5, "w": 10, "h": 5.0, "profil": "soir"},
    "Réfrigérateur": {"nb": 1, "w": 150, "h": 8.0, "profil": "continu"},
    "Télévision": {"nb": 1, "w": 80, "h": 4.0, "profil": "soir"},
    "Routeur Wi-Fi": {"nb": 1, "w": 15, "h": 24.0, "profil": "continu"},
    "Ordinateur": {"nb": 0, "w": 65, "h": 4.0, "profil": "jour_soir"},
    "Pompe à eau": {"nb": 0, "w": 750, "h": 2.0, "profil": "jour"},
}

MOIS_NOMS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Jun", "Jul", "Aoû", "Sep", "Oct", "Nov", "Déc"]
MOIS_JOURS = [17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344]
MOIS_COEFF_H = [0.64, 0.78, 0.98, 1.15, 1.27, 1.35, 1.36, 1.27, 1.10, 0.91, 0.70, 0.59]
SECTIONS_STD = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240]

ALPHA_ISC = 0.0005   # +0.05 %/°C
BETA_VOC = -0.0028   # -0.28 %/°C
BETA_VMP = -0.0040   # -0.40 %/°C
GAMMA_PMP = -0.0035  # -0.35 %/°C
RHO_CU = 0.021       # Résistivité cuivre chaud (Ω·mm²/m)
ETA_HACH = 0.96      # Rendement typique du hacheur DC-DC (MPPT)

# ---------------------------------------------------------------------------
# 3. OUTILS DE RENDU (SVG STATIQUES VIA DATA-URI — 0 MOUVEMENT, 0 LIB EXTERNE)
# ---------------------------------------------------------------------------
def trigger_rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def render_html(markup):
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def render_svg(svg_str, alt="Graphique solaire"):
    compact = svg_str.strip()
    b64 = base64.b64encode(compact.encode("utf-8")).decode("ascii")
    safe_alt = html.escape(alt)
    st.markdown(
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{safe_alt}" '
        f'style="width:100%;height:auto;display:block;border-radius:10px;" />',
        unsafe_allow_html=True,
    )


def kpi_card(label, value, sub="", color="blue"):
    cls_map = {
        "blue": "kpi-card",
        "amber": "kpi-card kpi-card-amber",
        "green": "kpi-card kpi-card-green",
        "navy": "kpi-card kpi-card-navy",
    }
    cls = cls_map.get(color, "kpi-card")
    sub_html = f'<div class="kpi-sub">{html.escape(sub)}</div>' if sub else ""
    render_html(
        f'<div class="{cls}">'
        f'<div class="kpi-label">{html.escape(label)}</div>'
        f'<div class="kpi-value">{html.escape(value)}</div>'
        f'{sub_html}</div>'
    )


def svg_logo_emblem(x=42, y=38, scale=1.0):
    return (
        f'<g transform="translate({x},{y}) scale({scale})">'
        f'<circle cx="32" cy="24" r="14" fill="#f59e0b" />'
        f'<line x1="32" y1="2" x2="32" y2="7" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/>'
        f'<line x1="12" y1="10" x2="16" y2="14" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/>'
        f'<line x1="52" y1="10" x2="48" y2="14" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/>'
        f'<line x1="6" y1="24" x2="12" y2="24" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/>'
        f'<line x1="58" y1="24" x2="52" y2="24" stroke="#fbbf24" stroke-width="3" stroke-linecap="round"/>'
        f'<polygon points="10,48 54,48 48,29 16,29" fill="#0284c7" stroke="#e0f2fe" stroke-width="2"/>'
        f'<line x1="13" y1="38.5" x2="51" y2="38.5" stroke="#e0f2fe" stroke-width="1.3"/>'
        f'<line x1="26" y1="29" x2="23" y2="48" stroke="#e0f2fe" stroke-width="1.3"/>'
        f'<line x1="38" y1="29" x2="41" y2="48" stroke="#e0f2fe" stroke-width="1.3"/>'
        f'</g>'
    )


def make_page_banner_svg(title, subtitle, tag):
    t = html.escape(title)
    s = html.escape(subtitle)
    g = html.escape(tag)
    logo = svg_logo_emblem(26, 28, 0.92)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 116">'
        '<defs>'
        '<linearGradient id="hbg" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#0b1f3a"/>'
        '<stop offset="72%" stop-color="#153e6f"/>'
        '<stop offset="100%" stop-color="#0284c7"/>'
        '</linearGradient>'
        '</defs>'
        '<rect width="1000" height="116" rx="12" fill="url(#hbg)"/>'
        '<circle cx="945" cy="18" r="54" fill="#fbbf24" opacity="0.16"/>'
        f'{logo}'
        f'<text x="102" y="54" font-family="Segoe UI, Arial, sans-serif" font-size="27" font-weight="700" fill="#ffffff">{t}</text>'
        f'<text x="102" y="83" font-family="Segoe UI, Arial, sans-serif" font-size="14" fill="#dbeafe">{s}</text>'
        '<rect x="780" y="38" width="192" height="36" rx="18" fill="#0f2744" stroke="#fbbf24" stroke-width="1.3" opacity="0.92"/>'
        f'<text x="876" y="61" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="600" fill="#fde68a">{g}</text>'
        '</svg>'
    )


# ---------------------------------------------------------------------------
# 4. MODÈLES DE CALCUL SCIENTIFIQUES & GESTION D'ÉTAT (KEYS STABLES)
# ---------------------------------------------------------------------------
def init_state():
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = PAGES[0]
    if "cfg" not in st.session_state:
        st.session_state.cfg = {
            "ville": "Agadir",
            "jours_autonomie": 1,
            "panneau": "550 W",
            "batterie": "GEL 12V 200Ah",
            "appareils": {k: dict(v) for k, v in DEFAULT_APPAREILS.items()},
            "custom": {"nom": "", "nb": 0, "w": 0, "h": 0.0, "profil": "jour_soir"},
            "longueur_pv": 10.0,
            "longueur_mppt_batt": 1.5,
            "longueur_batt": 2.0,
            "chute_pct": 2.5,
        }
    if "longueur_mppt_batt" not in st.session_state.cfg:
        st.session_state.cfg["longueur_mppt_batt"] = 1.5
    if "last_import_sig" not in st.session_state:
        st.session_state.last_import_sig = None

    cfg = st.session_state.cfg

    # Appliquer un fichier JSON importé avant la création des widgets
    pending = st.session_state.pop("_pending_import", None)
    if isinstance(pending, dict):
        if pending.get("ville") in VILLES:
            cfg["ville"] = pending["ville"]
        if pending.get("panneau") in PANNEAUX:
            cfg["panneau"] = pending["panneau"]
        if pending.get("batterie") in BATTERIES:
            cfg["batterie"] = pending["batterie"]
        if "jours_autonomie" in pending:
            cfg["jours_autonomie"] = max(1, min(3, int(pending["jours_autonomie"])))
        if isinstance(pending.get("appareils"), dict):
            for k, d in DEFAULT_APPAREILS.items():
                if k in pending["appareils"] and isinstance(pending["appareils"][k], dict):
                    src = pending["appareils"][k]
                    cfg["appareils"][k] = {
                        "nb": max(0, int(src.get("nb", d["nb"]))),
                        "w": max(0, int(src.get("w", d["w"]))),
                        "h": max(0.0, min(24.0, float(src.get("h", d["h"])))),
                        "profil": d["profil"],
                    }
        if isinstance(pending.get("custom"), dict):
            c = pending["custom"]
            cfg["custom"] = {
                "nom": str(c.get("nom", "")),
                "nb": max(0, int(c.get("nb", 0))),
                "w": max(0, int(c.get("w", 0))),
                "h": max(0.0, min(24.0, float(c.get("h", 0.0)))),
                "profil": c.get("profil", "jour_soir"),
            }
        if "longueur_pv" in pending:
            cfg["longueur_pv"] = max(1.0, min(100.0, float(pending["longueur_pv"])))
        if "longueur_mppt_batt" in pending:
            cfg["longueur_mppt_batt"] = max(0.5, min(20.0, float(pending["longueur_mppt_batt"])))
        if "longueur_batt" in pending:
            cfg["longueur_batt"] = max(0.5, min(20.0, float(pending["longueur_batt"])))
        if "chute_pct" in pending:
            cfg["chute_pct"] = max(1.0, min(4.0, float(pending["chute_pct"])))

        # Synchroniser les clés de la barre latérale (toujours affichées)
        st.session_state["sb_ville"] = cfg["ville"]
        st.session_state["sb_panneau"] = cfg["panneau"]
        st.session_state["sb_batterie"] = cfg["batterie"]
        st.session_state["sb_autonomie"] = int(cfg["jours_autonomie"])

        # Réinitialiser les clés de la page 4 pour qu'elles relisent cfg
        for p4_key in ("len_pv", "len_mppt_batt", "len_batt", "chute_pct", "c_nom", "c_nb", "c_w", "c_h"):
            st.session_state.pop(p4_key, None)
        for k in DEFAULT_APPAREILS:
            for pfx in ("nb_", "w_", "h_"):
                st.session_state.pop(f"{pfx}{k}", None)

    # Initialiser les clés fixes de la barre latérale une seule fois
    sidebar_defaults = {
        "sb_ville": cfg["ville"] if cfg["ville"] in VILLES else "Agadir",
        "sb_panneau": cfg["panneau"] if cfg["panneau"] in PANNEAUX else "550 W",
        "sb_batterie": cfg["batterie"] if cfg["batterie"] in BATTERIES else "GEL 12V 200Ah",
        "sb_autonomie": max(1, min(3, int(cfg["jours_autonomie"]))),
    }
    for key, val in sidebar_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def round_section_std(s_mm2):
    for sec in SECTIONS_STD:
        if s_mm2 <= sec:
            return f"{sec:g}"
    return f">{SECTIONS_STD[-1]} (doubler)"


def calculer_dimensionnement(cfg):
    ville = cfg["ville"]
    psh = VILLES[ville]["psh"]
    pan = PANNEAUX[cfg["panneau"]]
    bat = BATTERIES[cfg["batterie"]]
    jours = int(cfg["jours_autonomie"])

    conso_totale = 0.0
    puissance_totale = 0.0
    consos_appareils = {}

    for nom, d in cfg["appareils"].items():
        c = d["nb"] * d["w"] * d["h"]
        conso_totale += c
        puissance_totale += d["nb"] * d["w"]
        if c > 0:
            consos_appareils[nom] = c

    cust = cfg["custom"]
    c_cust = cust["nb"] * cust["w"] * cust["h"]
    if c_cust > 0:
        nom_c = cust["nom"].strip() if cust["nom"].strip() else "Autre appareil"
        if nom_c in consos_appareils:
            nom_c = f"{nom_c} (pers.)"
        consos_appareils[nom_c] = c_cust
        conso_totale += c_cust
        puissance_totale += cust["nb"] * cust["w"]

    if conso_totale <= 0:
        return {
            "valide": False,
            "conso_totale": 0.0,
            "puissance_totale": 0.0,
            "consos_appareils": {},
        }

    # Panneaux (pertes globales 25% pour le dimensionnement initial)
    energie_prod = conso_totale / 0.75
    nb_pan_min = max(1, math.ceil(energie_prod / (pan["pmp"] * psh)))

    # Batterie & tension bus DC
    cap_batt_wh_brute = (conso_totale * jours) / bat["dod"]
    if cap_batt_wh_brute <= 4800:
        tension_sys = 12
    elif cap_batt_wh_brute <= 14400:
        tension_sys = 24
    else:
        tension_sys = 48

    cap_ah_req = math.ceil(cap_batt_wh_brute / tension_sys)
    nb_batt_s = tension_sys // bat["v_unit"]
    nb_batt_p = max(1, math.ceil(cap_ah_req / bat["cap_ah"]))
    nb_batt = nb_batt_s * nb_batt_p
    cap_nom_wh = nb_batt * bat["v_unit"] * bat["cap_ah"]
    cap_utile_wh = cap_nom_wh * bat["dod"]
    v_batt_ch = nb_batt_s * bat["v_ch_unit"]

    # Topologie PV série / parallèle (contrainte MPPT ≤ 150 V avec marge froid +15%)
    max_s_mppt = max(1, int(150.0 // (pan["voc"] * 1.15)))
    if tension_sys == 12:
        n_s_pv = 1
    elif tension_sys == 24:
        n_s_pv = 2 if (nb_pan_min >= 2 and max_s_mppt >= 2) else 1
    else:
        n_s_pv = min(max_s_mppt, 3 if nb_pan_min >= 3 and max_s_mppt >= 3 else 2 if nb_pan_min >= 2 else 1)

    n_p_pv = math.ceil(nb_pan_min / n_s_pv)
    nb_pan = n_s_pv * n_p_pv
    p_champ_wc = nb_pan * pan["pmp"]

    voc_tot = n_s_pv * pan["voc"]
    vmp_tot = n_s_pv * pan["vmp"]
    isc_tot = n_p_pv * pan["isc"]
    imp_tot = n_p_pv * pan["imp"]

    # Hacheur DC-DC (MPPT) : rapport cyclique α et courants d'entrée/sortie
    if vmp_tot >= v_batt_ch:
        type_hacheur = "Buck (abaisseur)"
        hach_short = "Buck"
        is_buck = True
        alpha_nom = tension_sys / vmp_tot
        alpha_ch = v_batt_ch / vmp_tot
    elif vmp_tot >= tension_sys:
        type_hacheur = "Buck-Boost (mixte)"
        hach_short = "Buck-Boost"
        is_buck = False
        alpha_nom = tension_sys / vmp_tot
        alpha_ch = v_batt_ch / (vmp_tot + v_batt_ch)
    else:
        type_hacheur = "Boost (élévateur)"
        hach_short = "Boost"
        is_buck = False
        alpha_nom = 1.0 - (vmp_tot / tension_sys)
        alpha_ch = 1.0 - (vmp_tot / v_batt_ch)

    i_mppt_out_ideal = p_champ_wc / tension_sys
    i_mppt_out_reel = (p_champ_wc * ETA_HACH) / tension_sys
    i_mppt_out_ch = (p_champ_wc * ETA_HACH) / v_batt_ch

    # Régulateur MPPT & Onduleur
    i_mppt = max(10, math.ceil((i_mppt_out_ideal * 1.25) / 10.0) * 10)
    v_mppt_min = voc_tot * 1.15
    puissance_ond = max(300, math.ceil((puissance_totale * 1.5) / 100.0) * 100)

    # Sections de câbles cuivre (ρ = 0.021 Ω·mm²/m) — 3 liaisons complètes
    chute = max(0.5, float(cfg["chute_pct"])) / 100.0
    l_pv = float(cfg["longueur_pv"])
    l_mppt_bat = float(cfg.get("longueur_mppt_batt", 1.5))
    l_bat = float(cfg["longueur_batt"])

    i_cable_pv = imp_tot * 1.25
    du_pv = vmp_tot * chute
    s_pv_calc = (2.0 * RHO_CU * l_pv * i_cable_pv) / du_pv if du_pv > 0 else 0.0

    i_cable_mppt_bat = i_mppt_out_ideal * 1.25
    du_bat = tension_sys * chute
    s_mppt_bat_calc = (2.0 * RHO_CU * l_mppt_bat * i_cable_mppt_bat) / du_bat if du_bat > 0 else 0.0

    i_cable_bat = puissance_ond / (tension_sys * 0.90)
    s_bat_calc = (2.0 * RHO_CU * l_bat * i_cable_bat) / du_bat if du_bat > 0 else 0.0

    # Perte thermique estivale estimée (Tamb = 35°C, NOCT = 45°C, G = 1000 W/m²)
    t_cell_ete = 35.0 + (45.0 - 20.0) * (1000.0 / 800.0)
    perte_therm_pct = abs(GAMMA_PMP * (t_cell_ete - 25.0)) * 100.0

    # Budget indicatif (secondaire)
    prix_pan = nb_pan * pan["prix"]
    prix_bat = nb_batt * bat["prix"]
    prix_ond = max(1200, int(puissance_ond * 1.5))
    prix_acc = round((prix_pan + prix_bat + prix_ond) * 0.15)
    budget_total = prix_pan + prix_bat + prix_ond + prix_acc

    return {
        "valide": True,
        "ville": ville,
        "psh": psh,
        "jours": jours,
        "conso_totale": conso_totale,
        "puissance_totale": puissance_totale,
        "consos_appareils": consos_appareils,
        "nb_pan_min": nb_pan_min,
        "nb_pan": nb_pan,
        "n_s_pv": n_s_pv,
        "n_p_pv": n_p_pv,
        "p_champ_wc": p_champ_wc,
        "voc_tot": voc_tot,
        "vmp_tot": vmp_tot,
        "isc_tot": isc_tot,
        "imp_tot": imp_tot,
        "surface_tot": nb_pan * pan["surface"],
        "tension_sys": tension_sys,
        "v_batt_ch": v_batt_ch,
        "cap_ah_req": cap_ah_req,
        "nb_batt_s": nb_batt_s,
        "nb_batt_p": nb_batt_p,
        "nb_batt": nb_batt,
        "cap_nom_wh": cap_nom_wh,
        "cap_utile_wh": cap_utile_wh,
        "type_hacheur": type_hacheur,
        "hach_short": hach_short,
        "is_buck": is_buck,
        "alpha_nom": alpha_nom,
        "alpha_ch": alpha_ch,
        "i_mppt_out_ideal": i_mppt_out_ideal,
        "i_mppt_out_reel": i_mppt_out_reel,
        "i_mppt_out_ch": i_mppt_out_ch,
        "i_mppt": i_mppt,
        "v_mppt_min": v_mppt_min,
        "puissance_ond": puissance_ond,
        "du_pv": du_pv,
        "du_bat": du_bat,
        "s_pv_calc": s_pv_calc,
        "s_pv_std": round_section_std(s_pv_calc),
        "i_cable_pv": i_cable_pv,
        "s_mppt_bat_calc": s_mppt_bat_calc,
        "s_mppt_bat_std": round_section_std(s_mppt_bat_calc),
        "i_cable_mppt_bat": i_cable_mppt_bat,
        "s_bat_calc": s_bat_calc,
        "s_bat_std": round_section_std(s_bat_calc),
        "i_cable_bat": i_cable_bat,
        "t_cell_ete": t_cell_ete,
        "perte_therm_pct": perte_therm_pct,
        "prix_pan": prix_pan,
        "prix_bat": prix_bat,
        "prix_ond": prix_ond,
        "prix_acc": prix_acc,
        "budget_total": budget_total,
    }


def compute_pv_curve(panel, g_wm2, t_c, n_pts=100):
    g = max(0.05, g_wm2 / 1000.0)
    dt = t_c - 25.0
    vt = 1.3 * 0.02569 * ((t_c + 273.15) / 298.15)

    isc = panel["isc"] * g * (1.0 + ALPHA_ISC * dt)
    imp_est = panel["imp"] * g * (1.0 + ALPHA_ISC * dt)
    voc = max(2.0, panel["voc"] * (1.0 + BETA_VOC * dt) + panel["ns"] * vt * math.log(g))
    vmp_raw = panel["vmp"] * (1.0 + BETA_VMP * dt) + panel["ns"] * vt * math.log(g) * (panel["vmp"] / panel["voc"])
    vmp_est = max(0.45 * voc, min(0.92 * voc, vmp_raw))

    ratio_i = min(0.98, imp_est / isc)
    c2 = (vmp_est / voc - 1.0) / math.log(1.0 - ratio_i)
    c1 = (1.0 - ratio_i) * math.exp(-vmp_est / (c2 * voc))

    vs, cur_is, ps = [], [], []
    p_max, v_mpp, i_mpp = -1.0, 0.0, 0.0
    for k in range(n_pts + 1):
        v = voc * (k / n_pts)
        arg = min(50.0, v / (c2 * voc))
        i_val = max(0.0, isc * (1.0 - c1 * (math.exp(arg) - 1.0)))
        if k == n_pts:
            i_val = 0.0
        p_val = v * i_val
        vs.append(v)
        cur_is.append(i_val)
        ps.append(p_val)
        if p_val > p_max:
            p_max = p_val
            v_mpp = v
            i_mpp = i_val

    ff = p_max / (voc * isc) if (voc * isc) > 0 else 0.0
    eta = (p_max / (g_wm2 * panel["surface"])) * 100.0 if (g_wm2 * panel["surface"]) > 0 else 0.0
    return {
        "vs": vs, "is": cur_is, "ps": ps,
        "voc": voc, "isc": isc, "pmp": p_max,
        "vmp": v_mpp, "imp": i_mpp, "ff": ff, "eta": eta,
    }


def make_iv_pv_svg(curve, ref_curve, x_max, y_max, mode="iv"):
    w, h = 520, 320
    pl, pr, pt, pb = 62, 24, 34, 48
    pw, ph = w - pl - pr, h - pt - pb

    def sx(v):
        return pl + (v / x_max) * pw

    def sy(val):
        return pt + ph - (val / y_max) * ph

    vals = curve["is"] if mode == "iv" else curve["ps"]
    refs = ref_curve["is"] if mode == "iv" else ref_curve["ps"]
    y_mpp = curve["imp"] if mode == "iv" else curve["pmp"]
    color = "#0284c7" if mode == "iv" else "#f59e0b"
    title = "Caractéristique Courant-Tension : I = f(V)" if mode == "iv" else "Caractéristique Puissance-Tension : P = f(V)"
    y_label = "Courant I (A)" if mode == "iv" else "Puissance P (W)"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e8f0"/>',
        f'<text x="{w/2:.1f}" y="22" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f2744">{html.escape(title)}</text>',
    ]

    for j in range(6):
        yv = y_max * j / 5.0
        yy = sy(yv)
        parts.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{pl+pw}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        lbl = f"{yv:.1f}" if mode == "iv" else f"{yv:.0f}"
        parts.append(f'<text x="{pl-8}" y="{yy+4:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{lbl}</text>')

    for j in range(7):
        xv = x_max * j / 6.0
        xx = sx(xv)
        parts.append(f'<line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pt+ph}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{pt+ph+16}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{xv:.0f}</text>')

    parts.append(f'<line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<text x="{pl+pw/2:.1f}" y="{h-10}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Tension V (V)</text>')
    parts.append(f'<text x="16" y="{pt+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 16 {pt+ph/2:.1f})" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">{html.escape(y_label)}</text>')

    if ref_curve is not None:
        pts_ref = " ".join(f"{sx(v):.1f},{sy(rv):.1f}" for v, rv in zip(ref_curve["vs"], refs))
        parts.append(f'<polyline points="{pts_ref}" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5,4"/>')

    pts_main = " ".join(f"{sx(v):.1f},{sy(val):.1f}" for v, val in zip(curve["vs"], vals))
    if mode == "pv":
        pts_area = f"{sx(0):.1f},{sy(0):.1f} {pts_main} {sx(curve['voc']):.1f},{sy(0):.1f}"
        parts.append(f'<polygon points="{pts_area}" fill="#fef3c7" opacity="0.65"/>')
    parts.append(f'<polyline points="{pts_main}" fill="none" stroke="{color}" stroke-width="2.8"/>')

    mx, my = sx(curve["vmp"]), sy(y_mpp)
    parts.append(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx:.1f}" y2="{pt+ph}" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="3,3"/>')
    parts.append(f'<line x1="{pl}" y1="{my:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="3,3"/>')
    parts.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="5.5" fill="#dc2626" stroke="#ffffff" stroke-width="1.8"/>')
    mpp_txt = f"MPP ({curve['vmp']:.1f}V, {y_mpp:.1f}A)" if mode == "iv" else f"MPP ({curve['pmp']:.0f}W)"
    tx = mx - 8 if mx > pl + pw * 0.62 else mx + 8
    anch = "end" if mx > pl + pw * 0.62 else "start"
    ty = max(pt + 14, my - 10)
    parts.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anch}" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#b91c1c">{html.escape(mpp_txt)}</text>')

    lx, ly = pl + 10, pt + 12
    parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+18}" y2="{ly}" stroke="{color}" stroke-width="2.8"/>')
    parts.append(f'<text x="{lx+24}" y="{ly+4}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#0f172a">Courbe simulée (G, T)</text>')
    if ref_curve is not None:
        parts.append(f'<line x1="{lx}" y1="{ly+16}" x2="{lx+18}" y2="{ly+16}" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5,4"/>')
        parts.append(f'<text x="{lx+24}" y="{ly+20}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">Référence STC (1000 W/m², 25°C)</text>')

    parts.append("</svg>")
    return "".join(parts)


def profil_poids_24h(kind):
    if kind == "continu":
        w = [1.0] * 24
    elif kind == "jour":
        w = [0.0]*8 + [0.4, 1.0, 1.5, 1.5, 1.3, 1.0, 0.5] + [0.0]*9
    elif kind == "soir":
        w = [0.1, 0.0, 0.0, 0.0, 0.0, 0.2, 0.5, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.6, 1.4, 1.8, 1.8, 1.5, 1.0, 0.4]
    else:
        w = [0.0]*8 + [0.5, 0.8, 0.9, 0.9, 0.6, 0.6, 0.8, 0.8, 0.8, 0.8, 1.0, 1.1, 1.0, 0.8, 0.4, 0.1]
    s = sum(w)
    return [x / s for x in w]


def simuler_24h(cfg, dim, scenario, soc_init_pct):
    bat = BATTERIES[cfg["batterie"]]
    if scenario == "Journée claire (Été/Printemps)":
        coeff, lever, coucher = 1.10, 6.0, 19.0
    elif scenario == "Journée moyenne (Annuelle)":
        coeff, lever, coucher = 1.00, 6.5, 18.5
    else:
        coeff, lever, coucher = 0.55, 7.5, 17.5

    raw_sun = []
    for h in range(24):
        mid = h + 0.5
        if lever <= mid <= coucher:
            raw_sun.append(math.sin(math.pi * (mid - lever) / (coucher - lever)))
        else:
            raw_sun.append(0.0)
    sum_sun = sum(raw_sun) if sum(raw_sun) > 0 else 1.0
    psh_eff = dim["psh"] * coeff
    pv_w = [dim["p_champ_wc"] * (r / sum_sun) * psh_eff * 0.82 for r in raw_sun]

    load_w = [0.0] * 24
    for nom, d in cfg["appareils"].items():
        e_app = d["nb"] * d["w"] * d["h"]
        if e_app > 0:
            poids = profil_poids_24h(d.get("profil", "continu"))
            for h in range(24):
                load_w[h] += e_app * poids[h]

    cust = cfg["custom"]
    e_cust = cust["nb"] * cust["w"] * cust["h"]
    if e_cust > 0:
        poids_c = profil_poids_24h(cust.get("profil", "jour_soir"))
        for h in range(24):
            load_w[h] += e_cust * poids_c[h]

    cap_nom = dim["cap_nom_wh"]
    soc_min_pct = (1.0 - bat["dod"]) * 100.0
    e_batt = cap_nom * (soc_init_pct / 100.0)
    e_min = cap_nom * (soc_min_pct / 100.0)

    soc_trace = [soc_init_pct]
    surplus_wh = 0.0
    deficit_wh = 0.0
    direct_wh = 0.0

    for h in range(24):
        direct_wh += min(pv_w[h], load_w[h])
        net = pv_w[h] - load_w[h]
        if net >= 0:
            gain = net * bat["eta_ch"]
            nouveau = e_batt + gain
            if nouveau > cap_nom:
                surplus_wh += (nouveau - cap_nom) / bat["eta_ch"]
                e_batt = cap_nom
            else:
                e_batt = nouveau
        else:
            besoin = (-net) / bat["eta_dech"]
            nouveau = e_batt - besoin
            if nouveau < e_min:
                deficit_wh += (e_min - nouveau) * bat["eta_dech"]
                e_batt = e_min
            else:
                e_batt = nouveau
        soc_trace.append((e_batt / cap_nom) * 100.0)

    conso_tot = sum(load_w)
    autosuff = ((conso_tot - deficit_wh) / conso_tot * 100.0) if conso_tot > 0 else 100.0
    return {
        "pv_w": pv_w,
        "load_w": load_w,
        "soc": soc_trace,
        "soc_min_seuil": soc_min_pct,
        "soc_min_atteint": min(soc_trace),
        "surplus_wh": surplus_wh,
        "deficit_wh": deficit_wh,
        "pv_jour_wh": sum(pv_w),
        "autosuff_pct": max(0.0, autosuff),
        "direct_wh": direct_wh,
    }


def make_24h_power_svg(pv_w, load_w):
    w, h = 920, 290
    pl, pr, pt, pb = 62, 24, 34, 44
    pw, ph = w - pl - pr, h - pt - pb
    y_max = max(max(pv_w), max(load_w), 100.0) * 1.18

    def sx(hr):
        return pl + (hr / 23.0) * pw

    def sy(val):
        return pt + ph - (val / y_max) * ph

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e8f0"/>',
        f'<text x="{w/2:.1f}" y="22" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f2744">Bilan énergétique horaire : Production PV vs Consommation (W)</text>',
    ]
    for j in range(5):
        yv = y_max * j / 4.0
        yy = sy(yv)
        parts.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{pl+pw}" y2="{yy:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{pl-8}" y="{yy+4:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{yv:.0f}</text>')
    for hr in range(0, 24, 2):
        xx = sx(hr)
        parts.append(f'<text x="{xx:.1f}" y="{pt+ph+17}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{hr:02d}h</text>')

    bw = (pw / 24.0) * 0.62
    for hr in range(24):
        xx = sx(hr) - bw / 2.0
        yy = sy(load_w[hr])
        bh = pt + ph - yy
        parts.append(f'<rect x="{xx:.1f}" y="{yy:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="#0284c7" opacity="0.58"/>')

    pts_pv = " ".join(f"{sx(hr):.1f},{sy(pv_w[hr]):.1f}" for hr in range(24))
    area_pv = f"{sx(0):.1f},{sy(0):.1f} {pts_pv} {sx(23):.1f},{sy(0):.1f}"
    parts.append(f'<polygon points="{area_pv}" fill="#f59e0b" opacity="0.26"/>')
    parts.append(f'<polyline points="{pts_pv}" fill="none" stroke="#d97706" stroke-width="2.8"/>')

    parts.append(f'<line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<text x="16" y="{pt+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 16 {pt+ph/2:.1f})" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="600" fill="#334155">Puissance (W)</text>')

    lx = pl + 16
    parts.append(f'<line x1="{lx}" y1="{pt+12}" x2="{lx+20}" y2="{pt+12}" stroke="#d97706" stroke-width="3"/>')
    parts.append(f'<text x="{lx+26}" y="{pt+16}" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#0f172a">Production PV (W)</text>')
    parts.append(f'<rect x="{lx+150}" y="{pt+6}" width="14" height="12" rx="2" fill="#0284c7" opacity="0.65"/>')
    parts.append(f'<text x="{lx+170}" y="{pt+16}" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#0f172a">Consommation (W)</text>')
    parts.append("</svg>")
    return "".join(parts)


def make_soc_svg(soc, soc_min_seuil):
    w, h = 920, 260
    pl, pr, pt, pb = 62, 24, 34, 44
    pw, ph = w - pl - pr, h - pt - pb

    def sx(hr):
        return pl + (hr / 24.0) * pw

    def sy(pct):
        return pt + ph - (pct / 100.0) * ph

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e8f0"/>',
        f'<text x="{w/2:.1f}" y="22" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f2744">Évolution de l\'état de charge de la batterie : SOC (%)</text>',
    ]
    y_seuil = sy(soc_min_seuil)
    parts.append(f'<rect x="{pl}" y="{y_seuil:.1f}" width="{pw}" height="{pt+ph-y_seuil:.1f}" fill="#fee2e2" opacity="0.6"/>')
    for pct in [0, 20, 40, 60, 80, 100]:
        yy = sy(pct)
        parts.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{pl+pw}" y2="{yy:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{pl-8}" y="{yy+4:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{pct}%</text>')
    for hr in range(0, 25, 2):
        xx = sx(hr)
        parts.append(f'<text x="{xx:.1f}" y="{pt+ph+17}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{hr:02d}h</text>')

    parts.append(f'<line x1="{pl}" y1="{y_seuil:.1f}" x2="{pl+pw}" y2="{y_seuil:.1f}" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="6,4"/>')
    parts.append(f'<text x="{pl+pw-6}" y="{y_seuil-5:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#b91c1c">SOC min autorisé ({soc_min_seuil:.0f}%)</text>')

    pts_soc = " ".join(f"{sx(hr):.1f},{sy(soc[hr]):.1f}" for hr in range(25))
    area_soc = f"{sx(0):.1f},{sy(0):.1f} {pts_soc} {sx(24):.1f},{sy(0):.1f}"
    parts.append(f'<polygon points="{area_soc}" fill="#10b981" opacity="0.22"/>')
    parts.append(f'<polyline points="{pts_soc}" fill="none" stroke="#059669" stroke-width="3"/>')
    for hr in range(0, 25, 3):
        parts.append(f'<circle cx="{sx(hr):.1f}" cy="{sy(soc[hr]):.1f}" r="3.4" fill="#047857"/>')

    parts.append(f'<line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append("</svg>")
    return "".join(parts)


def irradiation_inclinee_mois(lat, psh_annuel, beta_deg, azimut_deg=0.0):
    mean_c = sum(MOIS_COEFF_H) / 12.0
    beta_r = math.radians(beta_deg)
    az_pen = 1.0 - 0.18 * (abs(azimut_deg) / 90.0) ** 1.7 * math.sin(beta_r)
    f_diff = (1.0 + math.cos(beta_r)) / 2.0

    psh_h_list, psh_t_list = [], []
    for n, c in zip(MOIS_JOURS, MOIS_COEFF_H):
        psh_h = psh_annuel * (c / mean_c)
        decl = 23.45 * math.sin(math.radians(360.0 * (284 + n) / 365.0))
        tz = max(1.0, abs(lat - decl))
        tt = abs(lat - decl - beta_deg)
        cos_z = max(0.20, math.cos(math.radians(tz)))
        cos_t = max(0.0, math.cos(math.radians(tt)))
        rb = max(0.05, min(2.15, cos_t / cos_z))
        facteur = (0.75 * rb + 0.25 * f_diff) * az_pen
        psh_h_list.append(psh_h)
        psh_t_list.append(psh_h * facteur)
    return psh_h_list, psh_t_list


def make_tilt_diagram_svg(beta_deg, lat_deg):
    w, h = 410, 230
    px1, py1, L = 245.0, 178.0, 130.0
    br = math.radians(beta_deg)
    px2 = px1 - L * math.cos(br)
    py2 = py1 - L * math.sin(br)

    alpha = math.radians(max(18.0, min(78.0, 90.0 - lat_deg)))
    mx, my = (px1 + px2) / 2.0, (py1 + py2) / 2.0
    sun_x, sun_y = 352.0, 48.0
    nx, ny = mx + 52.0 * math.sin(br), my - 52.0 * math.cos(br)

    r = 38.0
    ax1, ay1 = px1 - r, py1
    ax2, ay2 = px1 - r * math.cos(br), py1 - r * math.sin(br)
    arc_svg = ""
    if beta_deg >= 3:
        arc_svg = f'<path d="M {ax1:.1f} {ay1:.1f} A {r} {r} 0 0 1 {ax2:.1f} {ay2:.1f}" fill="none" stroke="#d97706" stroke-width="2.2"/>'

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#f0f9ff" stroke="#bae6fd"/>',
        f'<text x="{w/2:.1f}" y="22" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#0f2744">Géométrie d\'inclinaison (Orientation Sud)</text>',
        f'<line x1="25" y1="{py1}" x2="385" y2="{py1}" stroke="#64748b" stroke-width="3"/>',
        '<text x="34" y="198" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#475569">Nord</text>',
        '<text x="352" y="198" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0f2744">Sud</text>',
        f'<line x1="{px2:.1f}" y1="{py2:.1f}" x2="{px2:.1f}" y2="{py1}" stroke="#94a3b8" stroke-width="3" stroke-dasharray="4,3"/>',
        f'<line x1="{px1:.1f}" y1="{py1}" x2="{px2:.1f}" y2="{py2:.1f}" stroke="#0f2744" stroke-width="10" stroke-linecap="round"/>',
        f'<line x1="{px1:.1f}" y1="{py1}" x2="{px2:.1f}" y2="{py2:.1f}" stroke="#38bdf8" stroke-width="4" stroke-linecap="round"/>',
        f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#059669" stroke-width="2" stroke-dasharray="4,3"/>',
        f'<text x="{nx:.1f}" y="{ny-6:.1f}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#047857">Normale</text>',
        f'<circle cx="{sun_x}" cy="{sun_y}" r="18" fill="#fbbf24"/>',
        f'<line x1="{sun_x-16}" y1="{sun_y+14}" x2="{mx+12:.1f}" y2="{my-10:.1f}" stroke="#f59e0b" stroke-width="2.5" stroke-dasharray="6,4"/>',
        f'{arc_svg}',
        f'<text x="{px1-56:.1f}" y="{py1-12:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#b45309">β = {beta_deg}°</text>',
        f'<text x="205" y="218" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">Hauteur solaire moy. midi ≈ {math.degrees(alpha):.0f}° (φ = {lat_deg:.1f}°N)</text>',
        "</svg>",
    ]
    return "".join(parts)


def make_monthly_svg(psh_h, psh_t):
    w, h = 680, 290
    pl, pr, pt, pb = 54, 20, 34, 44
    pw, ph = w - pl - pr, h - pt - pb
    y_max = max(max(psh_h), max(psh_t), 6.0) * 1.18
    idx_min = psh_t.index(min(psh_t))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e8f0"/>',
        f'<text x="{w/2:.1f}" y="22" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f2744">Ensoleillement mensuel moyen (h/jour ou kWh/m²/jour)</text>',
    ]
    for j in range(5):
        yv = y_max * j / 4.0
        yy = pt + ph - (yv / y_max) * ph
        parts.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{pl+pw}" y2="{yy:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{pl-7}" y="{yy+4:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{yv:.1f}</text>')

    step = pw / 12.0
    bw = step * 0.34
    for i in range(12):
        cx = pl + step * (i + 0.5)
        yh = pt + ph - (psh_h[i] / y_max) * ph
        yt = pt + ph - (psh_t[i] / y_max) * ph
        parts.append(f'<rect x="{cx-bw-1:.1f}" y="{yh:.1f}" width="{bw:.1f}" height="{pt+ph-yh:.1f}" rx="2" fill="#94a3b8" opacity="0.72"/>')
        col = "#dc2626" if i == idx_min else "#f59e0b"
        parts.append(f'<rect x="{cx+1:.1f}" y="{yt:.1f}" width="{bw:.1f}" height="{pt+ph-yt:.1f}" rx="2" fill="{col}"/>')
        parts.append(f'<text x="{cx:.1f}" y="{pt+ph+16}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#334155">{MOIS_NOMS[i]}</text>')

    parts.append(f'<line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<rect x="{pl+12}" y="{pt+6}" width="12" height="10" rx="2" fill="#94a3b8"/>')
    parts.append(f'<text x="{pl+28}" y="{pt+15}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">Plan horizontal (0°)</text>')
    parts.append(f'<rect x="{pl+148}" y="{pt+6}" width="12" height="10" rx="2" fill="#f59e0b"/>')
    parts.append(f'<text x="{pl+164}" y="{pt+15}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">Plan incliné (β)</text>')
    parts.append(f'<rect x="{pl+268}" y="{pt+6}" width="12" height="10" rx="2" fill="#dc2626"/>')
    parts.append(f'<text x="{pl+284}" y="{pt+15}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">Mois critique</text>')
    parts.append("</svg>")
    return "".join(parts)


def make_beta_curve_svg(betas, yields, beta_user, beta_opt):
    w, h = 920, 230
    pl, pr, pt, pb = 62, 24, 34, 42
    pw, ph = w - pl - pr, h - pt - pb
    y_min = min(yields) * 0.90
    y_max = max(yields) * 1.08

    def sx(b):
        return pl + (b / 90.0) * pw

    def sy(y):
        return pt + ph - ((y - y_min) / max(0.1, y_max - y_min)) * ph

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e8f0"/>',
        f'<text x="{w/2:.1f}" y="22" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f2744">Rendement annuel moyen en fonction de l\'inclinaison β (h/jour)</text>',
    ]
    for b in range(0, 91, 15):
        xx = sx(b)
        parts.append(f'<line x1="{xx:.1f}" y1="{pt}" x2="{xx:.1f}" y2="{pt+ph}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{xx:.1f}" y="{pt+ph+17}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{b}°</text>')
    for j in range(4):
        yv = y_min + (y_max - y_min) * j / 3.0
        yy = sy(yv)
        parts.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{pl+pw}" y2="{yy:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{pl-8}" y="{yy+4:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">{yv:.2f}</text>')

    pts = " ".join(f"{sx(b):.1f},{sy(y):.1f}" for b, y in zip(betas, yields))
    parts.append(f'<polyline points="{pts}" fill="none" stroke="#0284c7" stroke-width="2.8"/>')

    y_opt = yields[betas.index(beta_opt)]
    parts.append(f'<circle cx="{sx(beta_opt):.1f}" cy="{sy(y_opt):.1f}" r="5.5" fill="#059669" stroke="#fff" stroke-width="1.5"/>')
    parts.append(f'<text x="{sx(beta_opt):.1f}" y="{sy(y_opt)-10:.1f}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#047857">Opt: {beta_opt}°</text>')

    y_usr = yields[betas.index(beta_user)]
    parts.append(f'<circle cx="{sx(beta_user):.1f}" cy="{sy(y_usr):.1f}" r="5.5" fill="#f59e0b" stroke="#fff" stroke-width="1.5"/>')
    parts.append(f'<line x1="{sx(beta_user):.1f}" y1="{sy(y_usr):.1f}" x2="{sx(beta_user):.1f}" y2="{pt+ph}" stroke="#f59e0b" stroke-width="1.4" stroke-dasharray="4,3"/>')

    parts.append(f'<line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<line x1="{pl}" y1="{pt+ph}" x2="{pl+pw}" y2="{pt+ph}" stroke="#334155" stroke-width="1.5"/>')
    parts.append("</svg>")
    return "".join(parts)


def make_synoptic_svg(dim):
    boxes = [
        (
            16, 154, "Champ PV",
            f"{dim['n_s_pv']}S × {dim['n_p_pv']}P",
            f"{dim['p_champ_wc']:.0f} Wc | Vmp {dim['vmp_tot']:.1f} V",
            f"Imp {dim['imp_tot']:.1f} A (DC)",
            "#f59e0b", "#fffbeb",
        ),
        (
            208, 182, "Hacheur + MPPT",
            f"{dim['hach_short']} (DC/DC)",
            f"α ≈ {dim['alpha_nom']*100:.1f}% | Iout {dim['i_mppt_out_reel']:.1f} A",
            f"Cal. {dim['i_mppt']} A | Umax ≥ {dim['v_mppt_min']:.0f} V",
            "#0284c7", "#f0f9ff",
        ),
        (
            428, 158, "Parc Batteries",
            f"{dim['nb_batt_s']}S × {dim['nb_batt_p']}P",
            f"{dim['tension_sys']} V | {dim['cap_utile_wh']/1000:.1f} kWh util.",
            f"Charge {dim['v_batt_ch']:.1f} V",
            "#059669", "#ecfdf5",
        ),
        (
            624, 158, "Onduleur",
            f"{dim['puissance_ond']} W",
            f"DC {dim['tension_sys']}V → AC 230V",
            "Pur sinus (DC/AC)",
            "#6366f1", "#eef2ff",
        ),
        (
            820, 164, "Charges AC",
            f"{dim['conso_totale']/1000:.2f} kWh/j",
            f"Pmax {dim['puissance_totale']:.0f} W",
            f"Autonomie {dim['jours']} j",
            "#0f2744", "#f1f5f9",
        ),
    ]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 206">',
        '<rect width="1000" height="206" rx="12" fill="#ffffff" stroke="#e2e8f0"/>',
        '<text x="500" y="26" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f2744">Schéma synoptique électrique de l\'installation (Chaîne DC/DC → DC/AC)</text>',
    ]
    by, bh = 48, 108
    for i, (x, bw, titre, l1, l2, l3, bord, bg) in enumerate(boxes):
        cx = x + bw / 2.0
        parts.append(f'<rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{bg}" stroke="{bord}" stroke-width="2.2"/>')
        parts.append(f'<text x="{cx:.1f}" y="{by+24}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12.2" font-weight="700" fill="#0f172a">{html.escape(titre)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{by+45}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.4" font-weight="700" fill="{bord}">{html.escape(l1)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{by+66}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" fill="#0f2744">{html.escape(l2)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{by+86}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="9.8" fill="#475569">{html.escape(l3)}</text>')
        if i < len(boxes) - 1:
            ax1 = x + bw + 3
            ax2 = boxes[i + 1][0] - 4
            ay = by + bh / 2.0
            parts.append(f'<line x1="{ax1}" y1="{ay:.1f}" x2="{ax2-6}" y2="{ay:.1f}" stroke="#475569" stroke-width="2.4"/>')
            parts.append(f'<polygon points="{ax2},{ay:.1f} {ax2-8},{ay-5:.1f} {ax2-8},{ay+5:.1f}" fill="#475569"/>')

    labels_liens = [
        (189, f"{dim['s_pv_std']} mm²", "PV→MPPT", "#b45309"),
        (409, f"{dim['s_mppt_bat_std']} mm²", "MPPT→Batt", "#0284c7"),
        (605, f"{dim['s_bat_std']} mm²", "Batt→Ond.", "#047857"),
        (801, "AC 230V", "50 Hz", "#475569"),
    ]
    for lx, l_top, l_sub, col in labels_liens:
        parts.append(f'<text x="{lx}" y="176" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.8" font-weight="700" fill="{col}">{html.escape(l_top)}</text>')
        parts.append(f'<text x="{lx}" y="191" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" fill="#64748b">{html.escape(l_sub)}</text>')

    parts.append("</svg>")
    return "".join(parts)


def make_buck_svg(dim):
    if dim["is_buck"]:
        parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 250">',
            '<rect width="760" height="250" rx="12" fill="#f8fafc" stroke="#cbd5e1"/>',
            '<text x="380" y="24" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f2744">Schéma de principe : Hacheur Buck (abaisseur) + Commande MPPT</text>',
            '<rect x="150" y="42" width="146" height="40" rx="8" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="5,3"/>',
            '<text x="223" y="59" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0369a1">Commande MPPT (PWM)</text>',
            f'<text x="223" y="75" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#0f2744">α ≈ {dim["alpha_nom"]*100:.1f}% ({dim["alpha_ch"]*100:.1f}% ch.)</text>',
            '<line x1="223" y1="82" x2="223" y2="104" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="4,3"/>',
            '<polygon points="223,108 219,101 227,101" fill="#0284c7"/>',
            '<line x1="86" y1="114" x2="188" y2="114" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="252" y1="114" x2="344" y2="114" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="456" y1="114" x2="656" y2="114" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="86" y1="204" x2="656" y2="204" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="86" y1="114" x2="86" y2="136" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="86" y1="182" x2="86" y2="204" stroke="#0f2744" stroke-width="2.5"/>',
            '<circle cx="86" cy="159" r="23" fill="#fffbeb" stroke="#f59e0b" stroke-width="2.5"/>',
            '<text x="86" y="156" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#b45309">PV</text>',
            '<text x="86" y="170" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" font-weight="700" fill="#b45309">+</text>',
            '<text x="52" y="154" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#0f2744">Vmp</text>',
            f'<text x="52" y="169" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#b45309">{dim["vmp_tot"]:.1f} V</text>',
            '<polygon points="154,114 146,109 146,119" fill="#d97706"/>',
            f'<text x="130" y="102" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" font-weight="700" fill="#b45309">Imp {dim["imp_tot"]:.1f} A</text>',
            '<circle cx="188" cy="114" r="3.8" fill="#0f2744"/>',
            '<circle cx="252" cy="114" r="3.8" fill="#0f2744"/>',
            '<line x1="188" y1="114" x2="246" y2="96" stroke="#dc2626" stroke-width="3" stroke-linecap="round"/>',
            '<text x="220" y="132" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#b91c1c">K (MOSFET)</text>',
            '<circle cx="296" cy="114" r="3.2" fill="#0f2744"/>',
            '<circle cx="296" cy="204" r="3.2" fill="#0f2744"/>',
            '<line x1="296" y1="114" x2="296" y2="144" stroke="#0f2744" stroke-width="2.2"/>',
            '<line x1="296" y1="174" x2="296" y2="204" stroke="#0f2744" stroke-width="2.2"/>',
            '<line x1="278" y1="144" x2="314" y2="144" stroke="#0f2744" stroke-width="2.6"/>',
            '<polygon points="296,144 278,174 314,174" fill="#e2e8f0" stroke="#0f2744" stroke-width="2.2"/>',
            '<text x="266" y="164" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0f2744">D</text>',
            '<path d="M 344 114 A 14 14 0 0 1 372 114 A 14 14 0 0 1 400 114 A 14 14 0 0 1 428 114 A 14 14 0 0 1 456 114" fill="none" stroke="#0f2744" stroke-width="2.6"/>',
            '<text x="400" y="92" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0f2744">Inductance L</text>',
            '<circle cx="524" cy="114" r="3.2" fill="#0f2744"/>',
            '<circle cx="524" cy="204" r="3.2" fill="#0f2744"/>',
            '<line x1="524" y1="114" x2="524" y2="152" stroke="#0f2744" stroke-width="2.2"/>',
            '<line x1="524" y1="164" x2="524" y2="204" stroke="#0f2744" stroke-width="2.2"/>',
            '<line x1="502" y1="152" x2="546" y2="152" stroke="#0f2744" stroke-width="2.8"/>',
            '<line x1="502" y1="164" x2="546" y2="164" stroke="#0f2744" stroke-width="2.8"/>',
            '<text x="490" y="163" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0f2744">C</text>',
            '<polygon points="614,114 606,109 606,119" fill="#059669"/>',
            f'<text x="588" y="102" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" font-weight="700" fill="#047857">Iout ≈ {dim["i_mppt_out_reel"]:.1f} A</text>',
            '<line x1="656" y1="114" x2="656" y2="146" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="656" y1="173" x2="656" y2="204" stroke="#0f2744" stroke-width="2.5"/>',
            '<line x1="636" y1="146" x2="676" y2="146" stroke="#059669" stroke-width="2.4"/>',
            '<line x1="646" y1="155" x2="666" y2="155" stroke="#059669" stroke-width="4"/>',
            '<line x1="636" y1="164" x2="676" y2="164" stroke="#059669" stroke-width="2.4"/>',
            '<line x1="646" y1="173" x2="666" y2="173" stroke="#059669" stroke-width="4"/>',
            '<text x="688" y="152" text-anchor="start" font-family="Segoe UI, Arial, sans-serif" font-size="10.8" font-weight="700" fill="#047857">Batterie</text>',
            f'<text x="688" y="167" text-anchor="start" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#0f2744">{dim["tension_sys"]} V nom.</text>',
            f'<text x="688" y="181" text-anchor="start" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" fill="#475569">({dim["v_batt_ch"]:.1f} V ch.)</text>',
            f'<text x="380" y="236" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">Modèle idéal : Ubat = α · Vmp   |   Iout = Imp / α   (avec η = {int(ETA_HACH*100)}% : Iout réel = {dim["i_mppt_out_reel"]:.1f} A)</text>',
            '</svg>',
        ]
    else:
        hach_type_safe = html.escape(dim["type_hacheur"])
        hach_short_safe = html.escape(dim["hach_short"])
        parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 170">',
            '<rect width="760" height="170" rx="12" fill="#f8fafc" stroke="#cbd5e1"/>',
            f'<text x="380" y="26" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f2744">Convertisseur DC-DC {hach_type_safe} + Commande MPPT</text>',
            '<rect x="275" y="50" width="210" height="72" rx="10" fill="#e0f2fe" stroke="#0284c7" stroke-width="2.2"/>',
            f'<text x="380" y="76" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="700" fill="#0369a1">{hach_short_safe} DC-DC</text>',
            f'<text x="380" y="96" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#0f2744">α ≈ {dim["alpha_nom"]*100:.1f}% (ch. {dim["alpha_ch"]*100:.1f}%)</text>',
            f'<text x="380" y="113" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#475569">η = {int(ETA_HACH*100)}%</text>',
            '<line x1="90" y1="86" x2="270" y2="86" stroke="#d97706" stroke-width="3"/>',
            '<polygon points="274,86 266,81 266,91" fill="#d97706"/>',
            f'<text x="180" y="76" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#b45309">Vmp {dim["vmp_tot"]:.1f} V | Imp {dim["imp_tot"]:.1f} A</text>',
            '<line x1="485" y1="86" x2="665" y2="86" stroke="#059669" stroke-width="3"/>',
            '<polygon points="669,86 661,81 661,91" fill="#059669"/>',
            f'<text x="575" y="76" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#047857">{dim["tension_sys"]} V | Iout ≈ {dim["i_mppt_out_reel"]:.1f} A</text>',
            '<text x="380" y="150" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#475569">Remarque : lorsque Vmp ≥ Ucharge, le régulateur fonctionne en hacheur Buck (abaisseur).</text>',
            '</svg>',
        ]
    return "".join(parts)


def make_pwm_svg(dim, mode="nom"):
    if mode == "ch":
        alpha_raw = float(dim["alpha_ch"])
        u_val = float(dim["v_batt_ch"])
        etat_txt = f"Charge ({u_val:.1f} V)"
    else:
        alpha_raw = float(dim["alpha_nom"])
        u_val = float(dim["tension_sys"])
        etat_txt = f"Nominal ({u_val:.0f} V)"

    alpha_plot = max(0.05, min(0.95, alpha_raw))
    hach_safe = html.escape(dim["hach_short"])
    etat_safe = html.escape(etat_txt)
    off_safe = html.escape("K ouvert, D libre" if dim["is_buck"] else "K ouvert")

    w, h = 760, 235
    pl, pr = 86, 48
    pw = w - pl - pr
    period_w = pw / 2.0
    ton_w = period_w * alpha_plot
    toff_w = period_w - ton_w

    y_hi, y_lo = 102, 166
    y_ax_top = 88
    x_t1 = pl + period_w
    x_t2 = pl + 2.0 * period_w

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" rx="12" fill="#f8fafc" stroke="#cbd5e1"/>',
        f'<text x="{w/2:.1f}" y="26" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f2744">Signal de commande PWM — {hach_safe} ({etat_safe})</text>',
        f'<text x="{w/2:.1f}" y="46" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#475569">Rapport cyclique α = {alpha_raw*100:.1f}%  |  tON = {alpha_raw:.3f}·T  |  tOFF = {1.0-alpha_raw:.3f}·T</text>',
    ]

    # Zones ON colorées (2 périodes)
    for k in range(2):
        x0 = pl + k * period_w
        parts.append(f'<rect x="{x0:.1f}" y="{y_hi:.1f}" width="{ton_w:.1f}" height="{y_lo-y_hi:.1f}" fill="#bae6fd" opacity="0.58"/>')
        if ton_w >= 64:
            parts.append(
                f'<text x="{x0+ton_w/2:.1f}" y="{(y_hi+y_lo)/2+4:.1f}" text-anchor="middle" '
                f'font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0369a1">'
                f'{alpha_raw*100:.1f}%</text>'
            )

    # Séparateurs de période
    for k in range(3):
        xp = pl + k * period_w
        parts.append(f'<line x1="{xp:.1f}" y1="78" x2="{xp:.1f}" y2="{y_lo:.1f}" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,4"/>')

    # Repères tON / tOFF (période 1) et Période T (période 2)
    if ton_w >= 62:
        parts.append(f'<text x="{pl+ton_w/2:.1f}" y="75" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" font-weight="700" fill="#0369a1">tON = α·T</text>')
    elif ton_w >= 28:
        parts.append(f'<text x="{pl+ton_w/2:.1f}" y="75" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" font-weight="700" fill="#0369a1">tON</text>')
    parts.append(f'<line x1="{pl:.1f}" y1="82" x2="{pl+ton_w:.1f}" y2="82" stroke="#0284c7" stroke-width="2.2"/>')

    if toff_w >= 88:
        parts.append(f'<text x="{pl+ton_w+toff_w/2:.1f}" y="75" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" font-weight="700" fill="#475569">tOFF = (1−α)·T</text>')
    elif toff_w >= 34:
        parts.append(f'<text x="{pl+ton_w+toff_w/2:.1f}" y="75" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" font-weight="700" fill="#475569">tOFF</text>')
    parts.append(f'<line x1="{pl+ton_w:.1f}" y1="82" x2="{x_t1:.1f}" y2="82" stroke="#64748b" stroke-width="1.8"/>')

    parts.append(f'<text x="{(x_t1+x_t2)/2:.1f}" y="75" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" font-weight="700" fill="#0f2744">Période T</text>')
    parts.append(f'<line x1="{x_t1+2:.1f}" y1="82" x2="{x_t2-2:.1f}" y2="82" stroke="#0f2744" stroke-width="1.6"/>')
    parts.append(f'<polygon points="{x_t1:.1f},82 {x_t1+6:.1f},79 {x_t1+6:.1f},85" fill="#0f2744"/>')
    parts.append(f'<polygon points="{x_t2:.1f},82 {x_t2-6:.1f},79 {x_t2-6:.1f},85" fill="#0f2744"/>')

    # Axes PWM
    parts.append(f'<line x1="{pl}" y1="{y_ax_top}" x2="{pl}" y2="{y_lo+4}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<line x1="{pl}" y1="{y_lo}" x2="{x_t2+12:.1f}" y2="{y_lo}" stroke="#334155" stroke-width="1.5"/>')
    parts.append(f'<polygon points="{x_t2+16:.1f},{y_lo} {x_t2+8:.1f},{y_lo-4} {x_t2+8:.1f},{y_lo+4}" fill="#334155"/>')
    parts.append(f'<text x="{x_t2+24:.1f}" y="{y_lo+4}" text-anchor="start" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="600" fill="#334155">t</text>')
    parts.append(f'<text x="{pl-10}" y="{y_hi+4}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" font-weight="700" fill="#0369a1">1 (ON)</text>')
    parts.append(f'<text x="{pl-10}" y="{y_lo+4}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" fill="#64748b">0 (OFF)</text>')
    parts.append(f'<text x="22" y="{(y_hi+y_lo)/2:.1f}" text-anchor="middle" transform="rotate(-90 22 {(y_hi+y_lo)/2:.1f})" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="700" fill="#0369a1">PWM</text>')

    # Tracé carré PWM
    pwm_pts = [f"{pl:.1f},{y_lo:.1f}"]
    for k in range(2):
        x0 = pl + k * period_w
        x1 = x0 + ton_w
        x2 = x0 + period_w
        pwm_pts.extend([
            f"{x0:.1f},{y_hi:.1f}",
            f"{x1:.1f},{y_hi:.1f}",
            f"{x1:.1f},{y_lo:.1f}",
            f"{x2:.1f},{y_lo:.1f}",
        ])
    pts_str = " ".join(pwm_pts)
    parts.append(f'<polyline points="{pts_str}" fill="none" stroke="#0284c7" stroke-width="3.2" stroke-linejoin="round"/>')

    # Graduations axe temps
    parts.append(f'<text x="{pl:.1f}" y="{y_lo+19}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" fill="#475569">0</text>')
    if ton_w >= 28 and toff_w >= 28:
        parts.append(f'<text x="{pl+ton_w:.1f}" y="{y_lo+19}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" fill="#0369a1">αT</text>')
    parts.append(f'<text x="{x_t1:.1f}" y="{y_lo+19}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" font-weight="600" fill="#0f2744">T</text>')
    if ton_w >= 40 and toff_w >= 40:
        parts.append(f'<text x="{x_t1+ton_w:.1f}" y="{y_lo+19}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" fill="#0369a1">(1+α)T</text>')
    parts.append(f'<text x="{x_t2:.1f}" y="{y_lo+19}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.4" font-weight="600" fill="#0f2744">2T</text>')

    # Légende bas de graphe
    parts.append(
        f'<text x="{w/2:.1f}" y="216" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.2" fill="#475569">'
        f'ON (1) : K fermé  |  OFF (0) : {off_safe}  |  α = tON / T  |  2 périodes (T)'
        f'</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. INITIALISATION & BARRE LATÉRALE (Navigation + Paramètres + JSON)
# ---------------------------------------------------------------------------
init_state()
cfg = st.session_state.cfg

with st.sidebar:
    render_html(
        f'<div style="text-align:center;padding:12px 0 6px 0;">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 54" width="62" height="50" style="display:block;margin:0 auto 4px auto;">'
        f'{svg_logo_emblem(0, 2, 0.95)}'
        f'</svg>'
        f'<span style="font-size:1.25rem;font-weight:800;color:#0f2744;display:block;line-height:1.2;margin-bottom:2px;">SolarLab Maroc</span>'
        f'<span style="font-size:0.78rem;color:#64748b;display:block;">Étude & Simulation PV</span>'
        f'</div>'
    )
    page = st.radio("Navigation", PAGES, key="nav_page", label_visibility="collapsed")
    st.markdown("---")

    st.subheader("⚙️ Contexte actif")
    v_sel = st.selectbox("Ville (Maroc) :", list(VILLES.keys()), key="sb_ville")
    cfg["ville"] = v_sel
    st.caption(f"Ensoleillement : **{VILLES[v_sel]['psh']} h/j** · Latitude : **{VILLES[v_sel]['lat']}°N**")

    cfg["panneau"] = st.selectbox("Module PV :", list(PANNEAUX.keys()), key="sb_panneau")
    cfg["batterie"] = st.selectbox("Batterie :", list(BATTERIES.keys()), key="sb_batterie")
    cfg["jours_autonomie"] = st.slider("Autonomie (sans soleil) :", 1, 3, key="sb_autonomie")

    st.markdown("---")
    with st.expander("💾 Sauvegarder / Importer (.json)", expanded=False):
        if st.session_state.pop("_import_ok", False):
            st.success("Configuration importée !")
        st.download_button(
            label="📥 Sauvegarder (.json)",
            data=json.dumps(cfg, indent=2, ensure_ascii=False),
            file_name="config_solarlab.json",
            mime="application/json",
            use_container_width=True,
        )
        uploaded = st.file_uploader("📤 Importer une config (.json)", type=["json"], key="json_importer")
        if uploaded is not None:
            raw_bytes = uploaded.getvalue()
            sig = (uploaded.name, raw_bytes)
            try:
                file_data = json.loads(raw_bytes.decode("utf-8"))
                if isinstance(file_data, dict):
                    if sig != st.session_state.last_import_sig:
                        st.session_state["_pending_import"] = file_data
                        st.session_state["_import_ok"] = True
                        st.session_state.last_import_sig = sig
                        trigger_rerun()
                    if st.button("🔄 Réappliquer ce fichier", use_container_width=True, key="btn_reapply_json"):
                        st.session_state["_pending_import"] = file_data
                        st.session_state["_import_ok"] = True
                        trigger_rerun()
                    if st.checkbox("👁️ Contenu du fichier (.json)", key="sb_show_json"):
                        st.json(file_data)
                else:
                    st.error("Fichier JSON invalide.")
            except Exception:
                st.error("Fichier JSON invalide.")
        else:
            st.session_state.last_import_sig = None

# Calcul global partagé
dim = calculer_dimensionnement(cfg)

# ---------------------------------------------------------------------------
# 6. PAGE 0 : ACCUEIL (Bannière plein écran sans marges blanches)
# ---------------------------------------------------------------------------
if page == PAGES[0]:
    logo_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 52">'
        f'{svg_logo_emblem(0, 0, 1.0)}'
        '</svg>'
    )
    panel_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 460">'
        '<circle cx="335" cy="70" r="54" fill="#fbbf24" opacity="0.96"/>'
        '<g opacity="0.96">'
        '<polygon points="25,440 465,440 405,240 105,240" fill="#0f2744" stroke="#7dd3fc" stroke-width="3.5"/>'
        '<line x1="85" y1="290" x2="420" y2="290" stroke="#38bdf8" stroke-width="2.2"/>'
        '<line x1="65" y1="340" x2="435" y2="340" stroke="#38bdf8" stroke-width="2.2"/>'
        '<line x1="45" y1="390" x2="450" y2="390" stroke="#38bdf8" stroke-width="2.2"/>'
        '<line x1="180" y1="240" x2="135" y2="440" stroke="#7dd3fc" stroke-width="2.2"/>'
        '<line x1="255" y1="240" x2="245" y2="440" stroke="#7dd3fc" stroke-width="2.2"/>'
        '<line x1="330" y1="240" x2="355" y2="440" stroke="#7dd3fc" stroke-width="2.2"/>'
        '<path d="M 75 180 Q 195 180 250 200 T 305 380" fill="none" stroke="#fbbf24" stroke-width="4" opacity="0.72" stroke-dasharray="10,7"/>'
        '</g>'
        '</svg>'
    )
    logo_b64 = base64.b64encode(logo_svg.encode("utf-8")).decode("ascii")
    panel_b64 = base64.b64encode(panel_svg.encode("utf-8")).decode("ascii")
    bg_css = (
        "background-color:#0b1f3a;"
        "background-image:radial-gradient(circle at 86% 22%, rgba(251,191,36,0.52) 0%, rgba(245,158,11,0.18) 25%, rgba(2,132,199,0) 52%),"
        "linear-gradient(135deg, #0b1f3a 0%, #12345d 56%, #0284c7 100%);"
    )
    hero_css = (
        '.stApp, [data-testid="stAppViewContainer"], section.main, section[data-testid="stMain"] {'
        + bg_css
        + ' min-height: 100vh !important; min-height: 100dvh !important; overflow-x: hidden !important;}'
        'section[data-testid="stSidebar"] {background: #f0f2f6 !important;}'
        'section.main > div, section[data-testid="stMain"] > div, .block-container, '
        '[data-testid="stMainBlockContainer"], [data-testid="stAppViewBlockContainer"] '
        '{padding: 0 !important; margin: 0 !important; max-width: 100% !important; width: 100% !important;}'
        'section.main [data-testid="stVerticalBlock"], section[data-testid="stMain"] [data-testid="stVerticalBlock"], '
        'section.main [data-testid="stMarkdownContainer"], section[data-testid="stMain"] [data-testid="stMarkdownContainer"] '
        '{gap: 0 !important; padding: 0 !important; margin: 0 !important;}'
        '.sl-hero {width:100%; min-height:100vh; min-height:100dvh; display:flex; align-items:center; justify-content:center; '
        'padding:56px 40px 36px 40px; box-sizing:border-box; font-family:"Segoe UI", system-ui, -apple-system, sans-serif;}'
        '.sl-hero-inner {width:100%; max-width:1180px; display:flex; align-items:center; justify-content:space-between; gap:44px;}'
        '.sl-hero-left {flex:1.25; min-width:0;}'
        '.sl-brand {display:flex; align-items:center; gap:18px; margin-bottom:16px;}'
        '.sl-logo {width:82px; height:auto; flex-shrink:0; display:block;}'
        '.sl-title {font-size:clamp(2.1rem, 4.4vw, 3.8rem); font-weight:800; color:#ffffff; line-height:1.08; margin:0;}'
        '.sl-sub {font-size:clamp(0.95rem, 1.45vw, 1.2rem); font-weight:500; color:#e0f2fe; margin-top:8px; line-height:1.35;}'
        '.sl-desc {font-size:clamp(0.96rem, 1.35vw, 1.15rem); color:#f1f5f9; line-height:1.6; max-width:560px; margin:18px 0 26px 0;}'
        '.sl-pills {display:flex; flex-wrap:wrap; gap:12px;}'
        '.sl-pill {display:inline-flex; align-items:center; justify-content:center; padding:10px 20px; border-radius:999px; '
        'background:rgba(15,39,68,0.88); font-size:0.95rem; font-weight:600; white-space:nowrap;}'
        '.sl-pill-amber {border:1.8px solid #fbbf24; color:#fef08a;}'
        '.sl-pill-blue {border:1.8px solid #38bdf8; color:#bae6fd;}'
        '.sl-pill-green {border:1.8px solid #34d399; color:#a7f3d0;}'
        '.sl-hero-right {flex:0.9; display:flex; align-items:center; justify-content:center;}'
        '.sl-panel-img {width:100%; max-width:440px; height:auto; display:block;}'
        '@media (max-width: 900px) {'
        '.sl-hero {padding:72px 20px 92px 20px; align-items:center;}'
        '.sl-hero-inner {flex-direction:column; text-align:center; gap:26px;}'
        '.sl-brand {flex-direction:column; gap:10px; margin-bottom:12px;}'
        '.sl-logo {width:66px;}'
        '.sl-desc {margin:14px auto 20px auto; max-width:440px;}'
        '.sl-pills {justify-content:center; gap:10px;}'
        '.sl-pill {padding:8px 16px; font-size:0.86rem;}'
        '.sl-panel-img {max-width:290px;}'
        '}'
    )
    hero_html = (
        '<div class="sl-hero">'
        '<div class="sl-hero-inner">'
        '<div class="sl-hero-left">'
        '<div class="sl-brand">'
        f'<img class="sl-logo" src="data:image/svg+xml;base64,{logo_b64}" alt="Logo SolarLab Maroc" />'
        '<div>'
        '<div class="sl-title">SolarLab Maroc</div>'
        '<div class="sl-sub">Plateforme interactive d\'étude et de simulation photovoltaïque</div>'
        '</div>'
        '</div>'
        '<div class="sl-desc">'
        'Analyse physique des modules (I-V, P-V), bilan horaire batterie (SOC), '
        'optimisation d\'inclinaison, hacheur DC-DC (MPPT) et câblage complet.'
        '</div>'
        '<div class="sl-pills">'
        '<span class="sl-pill sl-pill-amber">Courbes I-V et P-V</span>'
        '<span class="sl-pill sl-pill-blue">Simulation 24h</span>'
        '<span class="sl-pill sl-pill-green">Hacheur et Câblage</span>'
        '</div>'
        '</div>'
        '<div class="sl-hero-right">'
        f'<img class="sl-panel-img" src="data:image/svg+xml;base64,{panel_b64}" alt="Panneau solaire" />'
        '</div>'
        '</div>'
        '</div>'
    )
    render_html(f'<style>{hero_css}</style>{hero_html}')
# ---------------------------------------------------------------------------
# 7. PAGE 1 : COURBES CARACTÉRISTIQUES I-V & P-V
# ---------------------------------------------------------------------------
elif page == PAGES[1]:
    render_svg(
        make_page_banner_svg(
            "1. Courbes Caractéristiques I-V & P-V",
            f"Analyse physique du module {cfg['panneau']} monocristallin sous irradiance et température variables",
            "Module Physique PV",
        ),
        "Bannière courbes I-V et P-V",
    )
    st.write("")

    pan = PANNEAUX[cfg["panneau"]]
    c_ctrl1, c_ctrl2, c_ctrl3 = st.columns([2, 2, 1.3])
    with c_ctrl1:
        g_val = st.slider("Irradiance solaire G (W/m²) :", 200, 1200, 1000, step=50, key="iv_g")
    with c_ctrl2:
        t_val = st.slider("Température de la cellule T (°C) :", 0, 75, 25, step=5, key="iv_t")
    with c_ctrl3:
        st.write("")
        show_stc = st.checkbox("Afficher réf. STC", value=True, key="iv_stc")

    stc_curve = compute_pv_curve(pan, 1000.0, 25.0)
    cur_curve = compute_pv_curve(pan, float(g_val), float(t_val))
    ref_to_plot = stc_curve if show_stc else None

    x_max = pan["voc"] * 1.18
    y_max_i = pan["isc"] * 1.35
    y_max_p = pan["pmp"] * 1.40

    g1, g2 = st.columns(2)
    with g1:
        render_svg(make_iv_pv_svg(cur_curve, ref_to_plot, x_max, y_max_i, mode="iv"), "Courbe I-V statique")
    with g2:
        render_svg(make_iv_pv_svg(cur_curve, ref_to_plot, x_max, y_max_p, mode="pv"), "Courbe P-V statique")

    st.write("")
    delta_p = ((cur_curve["pmp"] - stc_curve["pmp"]) / stc_curve["pmp"]) * 100.0
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        kpi_card("Puissance max (Pmpp)", f"{cur_curve['pmp']:.1f} W", f"{delta_p:+.1f}% vs STC", "amber")
    with k2:
        kpi_card("Tension Voc / Vmp", f"{cur_curve['voc']:.1f} V", f"Vmp = {cur_curve['vmp']:.1f} V", "blue")
    with k3:
        kpi_card("Courant Isc / Imp", f"{cur_curve['isc']:.2f} A", f"Imp = {cur_curve['imp']:.2f} A", "blue")
    with k4:
        kpi_card("Facteur de forme (FF)", f"{cur_curve['ff']:.3f}", f"{cur_curve['ff']*100:.1f}%", "green")
    with k5:
        kpi_card("Rendement (η)", f"{cur_curve['eta']:.1f} %", f"Surface : {pan['surface']} m²", "navy")

    st.info(
        f"**Lecture physique :** À **G = {g_val} W/m²** et **T = {t_val} °C** : "
        f"le courant de court-circuit **Isc** varie presque proportionnellement à l'irradiance (ici **{cur_curve['isc']:.2f} A** contre {stc_curve['isc']:.2f} A en STC), "
        f"tandis que l'échauffement de la cellule fait chuter la tension à vide **Voc** (ici **{cur_curve['voc']:.1f} V** contre {stc_curve['voc']:.1f} V en STC)."
    )

# ---------------------------------------------------------------------------
# 8. PAGE 2 : PROFIL HORAIRE 24H & BATTERIE (SOC)
# ---------------------------------------------------------------------------
elif page == PAGES[2]:
    render_svg(
        make_page_banner_svg(
            "2. Simulation Horaire 24h & Stockage (SOC)",
            f"Équilibre production / consommation et état de charge batterie à {cfg['ville']}",
            "Stockage d'Énergie",
        ),
        "Bannière profil 24h",
    )
    st.write("")

    if not dim["valide"]:
        st.warning("Aucun appareil actif : ajoutez au moins un appareil dans la page **4. Dimensionnement & Câblage**.")
    else:
        s1, s2 = st.columns([2, 1.4])
        with s1:
            scenario = st.selectbox(
                "Scénario météorologique :",
                ["Journée claire (Été/Printemps)", "Journée moyenne (Annuelle)", "Journée nuageuse / Hiver"],
                index=1,
                key="p2_scenario",
            )
        with s2:
            soc_init = st.slider("SOC initial à 00h00 (%) :", 30, 100, 75, step=5, key="p2_soc_init")

        sim = simuler_24h(cfg, dim, scenario, soc_init)

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            kpi_card("Production PV (jour)", f"{sim['pv_jour_wh']/1000:.2f} kWh", f"Conso : {dim['conso_totale']/1000:.2f} kWh", "amber")
        with k2:
            kpi_card("Autosuffisance", f"{sim['autosuff_pct']:.1f} %", f"Déficit : {sim['deficit_wh']:.0f} Wh", "green" if sim["autosuff_pct"] >= 99 else "amber")
        with k3:
            kpi_card("SOC minimal atteint", f"{sim['soc_min_atteint']:.1f} %", f"Seuil autorisé : {sim['soc_min_seuil']:.0f}%", "blue")
        with k4:
            kpi_card("Surplus écrêté", f"{sim['surplus_wh']/1000:.2f} kWh", "Énergie non stockée", "navy")

        st.write("")
        render_svg(make_24h_power_svg(sim["pv_w"], sim["load_w"]), "Bilan énergétique 24h")
        st.write("")
        render_svg(make_soc_svg(sim["soc"], sim["soc_min_seuil"]), "Courbe SOC batterie 24h")

        st.write("")
        if sim["deficit_wh"] > 1.0:
            st.warning(
                f"⚠️ Dans ce scénario (**{scenario}**), la batterie atteint son seuil minimal ({sim['soc_min_seuil']:.0f}%) "
                f"avec un déficit de **{sim['deficit_wh']:.0f} Wh**. Augmentez les jours d'autonomie ou la puissance PV pour le couvrir."
            )
        else:
            st.success(
                f"✅ Le système assure **100%** de la charge sur 24h sans descendre sous le seuil de sécurité ({sim['soc_min_seuil']:.0f}%)."
            )

# ---------------------------------------------------------------------------
# 9. PAGE 3 : INCLINAISON & SAISONS
# ---------------------------------------------------------------------------
elif page == PAGES[3]:
    render_svg(
        make_page_banner_svg(
            "3. Étude d'Inclinaison (β) & Variations Saisonnières",
            f"Optimisation géométrique pour {cfg['ville']} (Latitude {VILLES[cfg['ville']]['lat']}°N)",
            "Géométrie Solaire",
        ),
        "Bannière inclinaison et saisons",
    )
    st.write("")

    lat = VILLES[cfg["ville"]]["lat"]
    psh_ann = VILLES[cfg["ville"]]["psh"]

    c_b1, c_b2 = st.columns(2)
    with c_b1:
        beta_usr = st.slider(
            "Angle d'inclinaison β (°) :",
            0, 90, int(round(lat)), step=1,
            key=f"p3_beta_{cfg['ville']}",
        )
    with c_b2:
        azimut_usr = st.slider(
            "Azimut (°) — 0° Sud · -90° Est · +90° Ouest",
            -90, 90, 0, step=5,
            key="p3_azimut",
        )

    betas_all = list(range(0, 91))
    yields_ann = []
    yields_dec = []
    for b in betas_all:
        _, t_list = irradiation_inclinee_mois(lat, psh_ann, b, azimut_usr)
        yields_ann.append(sum(t_list) / 12.0)
        yields_dec.append(t_list[11])

    beta_opt_ann = betas_all[yields_ann.index(max(yields_ann))]
    beta_opt_hiv = betas_all[yields_dec.index(max(yields_dec))]
    psh_h, psh_t = irradiation_inclinee_mois(lat, psh_ann, beta_usr, azimut_usr)
    moy_usr = sum(psh_t) / 12.0
    moy_opt = max(yields_ann)
    ecart_opt = ((moy_usr - moy_opt) / moy_opt) * 100.0
    idx_crit = psh_t.index(min(psh_t))

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Angle optimal annuel", f"{beta_opt_ann}°", f"Moyen : {moy_opt:.2f} h/j", "green")
    with k2:
        kpi_card("Angle optimal hiver", f"{beta_opt_hiv}°", "Maximise décembre", "blue")
    with k3:
        kpi_card("Moyenne à β choisi", f"{moy_usr:.2f} h/j", f"{ecart_opt:+.1f}% vs optimal", "amber")
    with k4:
        kpi_card(f"Mois critique ({MOIS_NOMS[idx_crit]})", f"{psh_t[idx_crit]:.2f} h/j", f"Plan 0° : {psh_h[idx_crit]:.2f} h/j", "navy")

    st.write("")
    d1, d2 = st.columns([1.15, 1.85])
    with d1:
        render_svg(make_tilt_diagram_svg(beta_usr, lat), "Schéma inclinaison panneau")
    with d2:
        render_svg(make_monthly_svg(psh_h, psh_t), "Graphique mensuel ensoleillement")

    st.write("")
    render_svg(make_beta_curve_svg(betas_all, yields_ann, beta_usr, beta_opt_ann), "Courbe rendement annuel selon β")

    if dim["valide"]:
        prod_crit_kwh = dim["p_champ_wc"] * psh_t[idx_crit] * 0.75 / 1000.0
        st.caption(
            f"Note technique : avec le champ actuel (**{dim['p_champ_wc']:.0f} Wc**), la production estimée au mois le plus défavorable "
            f"(**{MOIS_NOMS[idx_crit]}**) est d'environ **{prod_crit_kwh:.2f} kWh/j** contre **{dim['conso_totale']/1000:.2f} kWh/j** consommés."
        )

# ---------------------------------------------------------------------------
# 10. PAGE 4 : DIMENSIONNEMENT ÉLECTRIQUE, HACHEUR DC-DC, PWM & CÂBLAGE
# ---------------------------------------------------------------------------
elif page == PAGES[4]:
    render_svg(
        make_page_banner_svg(
            "4. Dimensionnement, Hacheur DC-DC & Câblage",
            "Charges, hacheur Buck/MPPT (rapport cyclique α & signal PWM), topologie et câblage",
            "Étude Électrique",
        ),
        "Bannière dimensionnement et câblage",
    )
    st.write("")

    st.subheader("A. Charges électriques journalières")
    for nom in DEFAULT_APPAREILS:
        d = cfg["appareils"][nom]
        if f"nb_{nom}" not in st.session_state:
            st.session_state[f"nb_{nom}"] = int(d["nb"])
        if f"w_{nom}" not in st.session_state:
            st.session_state[f"w_{nom}"] = int(d["w"])
        if f"h_{nom}" not in st.session_state:
            st.session_state[f"h_{nom}"] = float(d["h"])

        col_lbl, col_nb, col_w, col_h = st.columns([1.6, 1, 1, 1])
        col_lbl.markdown(f"<div style='padding-top:28px;font-weight:700;color:#0f2744;'>{html.escape(nom)}</div>", unsafe_allow_html=True)
        d["nb"] = col_nb.number_input("Quantité", min_value=0, step=1, key=f"nb_{nom}")
        d["w"] = col_w.number_input("Puissance (W)", min_value=0, step=5, key=f"w_{nom}")
        d["h"] = col_h.number_input("Heures/jour", min_value=0.0, max_value=24.0, step=0.5, key=f"h_{nom}")

    st.markdown("**Autre appareil (personnalisé)**")
    cu = cfg["custom"]
    if "c_nom" not in st.session_state:
        st.session_state["c_nom"] = str(cu["nom"])
    if "c_nb" not in st.session_state:
        st.session_state["c_nb"] = int(cu["nb"])
    if "c_w" not in st.session_state:
        st.session_state["c_w"] = int(cu["w"])
    if "c_h" not in st.session_state:
        st.session_state["c_h"] = float(cu["h"])

    cc1, cc2, cc3, cc4 = st.columns([1.6, 1, 1, 1])
    cu["nom"] = cc1.text_input("Nom", placeholder="Ex: Climatiseur", key="c_nom")
    cu["nb"] = cc2.number_input("Quantité", min_value=0, step=1, key="c_nb")
    cu["w"] = cc3.number_input("Puissance (W)", min_value=0, step=10, key="c_w")
    cu["h"] = cc4.number_input("Heures/jour", min_value=0.0, max_value=24.0, step=0.5, key="c_h")

    st.subheader("B. Paramètres de câblage cuivre (3 liaisons DC)")
    if "len_pv" not in st.session_state:
        st.session_state["len_pv"] = float(cfg["longueur_pv"])
    if "len_mppt_batt" not in st.session_state:
        st.session_state["len_mppt_batt"] = float(cfg.get("longueur_mppt_batt", 1.5))
    if "len_batt" not in st.session_state:
        st.session_state["len_batt"] = float(cfg["longueur_batt"])
    if "chute_pct" not in st.session_state:
        st.session_state["chute_pct"] = float(cfg["chute_pct"])

    lc1, lc2, lc3, lc4 = st.columns(4)
    cfg["longueur_pv"] = lc1.number_input("PV → MPPT (m, aller) :", min_value=1.0, max_value=100.0, step=1.0, key="len_pv")
    cfg["longueur_mppt_batt"] = lc2.number_input("MPPT → Batterie (m, aller) :", min_value=0.5, max_value=20.0, step=0.5, key="len_mppt_batt")
    cfg["longueur_batt"] = lc3.number_input("Batterie → Onduleur (m, aller) :", min_value=0.5, max_value=20.0, step=0.5, key="len_batt")
    cfg["chute_pct"] = lc4.slider("Chute max ΔU (%) :", 1.0, 4.0, step=0.5, key="chute_pct")

    dim = calculer_dimensionnement(cfg)
    st.markdown("---")

    if not dim["valide"]:
        st.warning("Veuillez ajouter au moins un appareil électrique pour lancer l'étude.")
    else:
        st.subheader("C. Schéma synoptique et résultats électriques")
        render_svg(make_synoptic_svg(dim), "Schéma synoptique de l'installation")
        st.write("")

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            kpi_card("Champ photovoltaïque", f"{dim['nb_pan']} × {cfg['panneau']}", f"{dim['n_s_pv']}S × {dim['n_p_pv']}P ({dim['surface_tot']:.1f} m²)", "amber")
        with k2:
            kpi_card("Tension / Courant PV", f"Vmp {dim['vmp_tot']:.1f} V", f"Voc {dim['voc_tot']:.1f} V · Imp {dim['imp_tot']:.2f} A", "blue")
        with k3:
            kpi_card("Parc batteries", f"{dim['nb_batt']} pcs ({dim['tension_sys']} V)", f"{dim['nb_batt_s']}S × {dim['nb_batt_p']}P · {dim['cap_utile_wh']/1000:.2f} kWh utiles", "green")
        with k4:
            kpi_card("MPPT & Onduleur", f"{dim['i_mppt']} A / {dim['puissance_ond']} W", f"MPPT ≥ {dim['v_mppt_min']:.0f} V (marge froid)", "navy")

        st.table([
            {
                "Liaison": "Champ PV → MPPT (Hacheur)",
                "Longueur (aller)": f"{cfg['longueur_pv']:.1f} m",
                "Courant calcul (I)": f"{dim['i_cable_pv']:.1f} A",
                "ΔU admise": f"{dim['du_pv']:.2f} V",
                "Section calculée": f"{dim['s_pv_calc']:.2f} mm²",
                "Section normalisée": f"{dim['s_pv_std']} mm²",
            },
            {
                "Liaison": "MPPT (Hacheur) → Batterie",
                "Longueur (aller)": f"{cfg['longueur_mppt_batt']:.1f} m",
                "Courant calcul (I)": f"{dim['i_cable_mppt_bat']:.1f} A",
                "ΔU admise": f"{dim['du_bat']:.2f} V",
                "Section calculée": f"{dim['s_mppt_bat_calc']:.2f} mm²",
                "Section normalisée": f"{dim['s_mppt_bat_std']} mm²",
            },
            {
                "Liaison": "Batterie → Onduleur",
                "Longueur (aller)": f"{cfg['longueur_batt']:.1f} m",
                "Courant calcul (I)": f"{dim['i_cable_bat']:.1f} A",
                "ΔU admise": f"{dim['du_bat']:.2f} V",
                "Section calculée": f"{dim['s_bat_calc']:.2f} mm²",
                "Section normalisée": f"{dim['s_bat_std']} mm²",
            },
        ])
        st.caption(
            f"Perte thermique estivale estimée à **Tcell ≈ {dim['t_cell_ete']:.0f} °C** (Tamb = 35 °C) : "
            f"**-{dim['perte_therm_pct']:.1f} %** sur la puissance nominale des modules."
        )

        st.subheader("D. Étude du Hacheur DC-DC (Régulateur MPPT)")
        h1, h2, h3, h4 = st.columns(4)
        with h1:
            kpi_card("Topologie", dim["type_hacheur"], f"Vmp {dim['vmp_tot']:.1f} V → Bus {dim['tension_sys']} V", "blue")
        with h2:
            kpi_card("Rapport cyclique α", f"{dim['alpha_nom']*100:.1f} %", f"En charge ({dim['v_batt_ch']:.1f} V) : {dim['alpha_ch']*100:.1f}%", "amber")
        with h3:
            kpi_card("Courant sortie Iout", f"{dim['i_mppt_out_reel']:.1f} A", f"Idéal : {dim['i_mppt_out_ideal']:.1f} A · Charge : {dim['i_mppt_out_ch']:.1f} A", "green")
        with h4:
            kpi_card("Rendement / Calibre", f"η = {int(ETA_HACH*100)} %", f"Calibre MPPT : {dim['i_mppt']} A (≥ {dim['v_mppt_min']:.0f} V)", "navy")

        render_svg(make_buck_svg(dim), "Schéma du hacheur DC-DC MPPT")
        pwm_mode = st.radio(
            "Point de fonctionnement PWM :",
            ["Nominal (Ubat)", "Charge (Ucharge)"],
            horizontal=True,
            key="p4_pwm_mode",
        )
        render_svg(
            make_pwm_svg(dim, mode="ch" if pwm_mode.startswith("Charge") else "nom"),
            "Signal PWM et rapport cyclique alpha",
        )
        st.write("")

        st.subheader("E. Répartition de la consommation (Wh/jour)")
        triees = sorted(dim["consos_appareils"].items(), key=lambda x: x[1], reverse=True)
        max_wh = max(v for _, v in triees) if triees else 1.0
        for nom_a, val_wh in triees:
            pct = (val_wh / max_wh) * 100.0
            part = (val_wh / dim["conso_totale"]) * 100.0
            render_html(
                f'<div style="margin-bottom:10px;">'
                f'<div style="display:flex;justify-content:space-between;font-size:0.9rem;font-weight:600;color:#0f2744;margin-bottom:3px;">'
                f'<span>{html.escape(nom_a)}</span>'
                f'<span>{val_wh:.0f} Wh/j ({part:.1f}%)</span></div>'
                f'<div style="background:#e2e8f0;border-radius:4px;height:14px;width:100%;overflow:hidden;">'
                f'<div style="background:#f59e0b;width:{pct:.1f}%;height:100%;border-radius:4px;"></div>'
                f'</div></div>'
            )

        with st.expander("💰 Estimation budgétaire indicative (optionnel — en DH)", expanded=False):
            st.table([
                {"Élément": f"Panneaux {cfg['panneau']} (x{dim['nb_pan']})", "Coût estimé": f"{dim['prix_pan']:,} DH".replace(",", " ")},
                {"Élément": f"Batteries {cfg['batterie']} (x{dim['nb_batt']})", "Coût estimé": f"{dim['prix_bat']:,} DH".replace(",", " ")},
                {"Élément": f"Onduleur {dim['puissance_ond']} W + MPPT {dim['i_mppt']} A", "Coût estimé": f"{dim['prix_ond']:,} DH".replace(",", " ")},
                {"Élément": "Câbles, protections et structure (~15%)", "Coût estimé": f"{dim['prix_acc']:,} DH".replace(",", " ")},
            ])
            st.info(f"**Total estimé (indicatif) : {dim['budget_total']:,} DH**".replace(",", " "))

        lignes_rapport = [
            "SOLARLAB MAROC - RAPPORT D'ETUDE PHOTOVOLTAIQUE",
            "===============================================",
            f"Ville : {dim['ville']} (Lat {VILLES[dim['ville']]['lat']} N | {dim['psh']} h/j)",
            f"Consommation journaliere : {dim['conso_totale']/1000:.2f} kWh/jour",
            f"Puissance max appelee : {dim['puissance_totale']:.0f} W",
            f"Autonomie retenue : {dim['jours']} jour(s)",
            "",
            "1. TOPOLOGIE ELECTRIQUE",
            "-----------------------",
            f"- Champ PV : {dim['nb_pan']} x {cfg['panneau']} ({dim['n_s_pv']}S x {dim['n_p_pv']}P = {dim['p_champ_wc']:.0f} Wc)",
            f"- Tension PV : Vmp = {dim['vmp_tot']:.1f} V | Voc = {dim['voc_tot']:.1f} V",
            f"- Courant PV : Imp = {dim['imp_tot']:.2f} A | Isc = {dim['isc_tot']:.2f} A",
            f"- Batteries : {dim['nb_batt']} x {cfg['batterie']} ({dim['nb_batt_s']}S x {dim['nb_batt_p']}P | bus {dim['tension_sys']} V)",
            f"- Capacite utile batterie : {dim['cap_utile_wh']/1000:.2f} kWh",
            f"- Onduleur : {dim['puissance_ond']} W",
            "",
            "2. HACHEUR DC-DC (REGULATEUR MPPT)",
            "----------------------------------",
            f"- Topologie : {dim['type_hacheur']}",
            f"- Rapport cyclique alpha (nominal {dim['tension_sys']} V) : {dim['alpha_nom']*100:.1f} %",
            f"- Rapport cyclique alpha (charge {dim['v_batt_ch']:.1f} V) : {dim['alpha_ch']*100:.1f} %",
            f"- Courant entree Imp : {dim['imp_tot']:.2f} A",
            f"- Courant sortie ideal (sans pertes) : {dim['i_mppt_out_ideal']:.1f} A",
            f"- Courant sortie reel (eta = {int(ETA_HACH*100)}%) : {dim['i_mppt_out_reel']:.1f} A (en charge : {dim['i_mppt_out_ch']:.1f} A)",
            f"- Calibre MPPT recommande : {dim['i_mppt']} A | U_max >= {dim['v_mppt_min']:.0f} V",
            "",
            "3. CABLAGE CUIVRE (rho = 0.021 Ohm.mm2/m)",
            "-----------------------------------------",
            f"- PV -> MPPT ({cfg['longueur_pv']:.1f} m) : I={dim['i_cable_pv']:.1f} A | {dim['s_pv_calc']:.2f} mm2 -> normalise {dim['s_pv_std']} mm2",
            f"- MPPT -> Batterie ({cfg['longueur_mppt_batt']:.1f} m) : I={dim['i_cable_mppt_bat']:.1f} A | {dim['s_mppt_bat_calc']:.2f} mm2 -> normalise {dim['s_mppt_bat_std']} mm2",
            f"- Batterie -> Onduleur ({cfg['longueur_batt']:.1f} m) : I={dim['i_cable_bat']:.1f} A | {dim['s_bat_calc']:.2f} mm2 -> normalise {dim['s_bat_std']} mm2",
            f"- Chute de tension max autorisee : {cfg['chute_pct']:.1f} %",
            f"- Perte thermique estivale (Tcell ~ {dim['t_cell_ete']:.0f} C) : -{dim['perte_therm_pct']:.1f} %",
        ]
        st.download_button(
            label="📥 Télécharger le rapport technique (.txt)",
            data="\n".join(lignes_rapport),
            file_name="rapport_etude_solaire.txt",
            mime="text/plain",
            use_container_width=True,
        )
