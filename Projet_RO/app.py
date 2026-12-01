from itertools import combinations

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import pulp

st.set_page_config(
    page_title="LineaVision · PL",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------------------------
# Palette (thème "Emerald Night")
# ----------------------------------------------------------------------
FOND = "#0B1120"
PANNEAU = "#111A2E"
BORD = "#1F2D4A"
TEXTE = "#E5E7EB"
GRIS = "#94A3B8"
VERT = "#10B981"
AMBRE = "#F59E0B"
COULEURS_DROITES = ["#38BDF8", "#F472B6", "#A78BFA", "#FB923C",
                    "#FACC15", "#22D3EE", "#F87171", "#4ADE80"]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
    --bg: #0B1120;
    --panel: #111A2E;
    --panel2: #16213A;
    --border: #1F2D4A;
    --text: #E5E7EB;
    --muted: #94A3B8;
    --accent: #10B981;
    --accent2: #F59E0B;
    --danger: #F43F5E;
}

/* ---------- Fond et typographie ---------- */
.stApp {
    background: radial-gradient(circle at 10% 0%, #0F2A2A 0%, #0B1120 45%) fixed;
    color: var(--text);
}
.stApp p, .stApp label, .stApp li, .stApp input, .stApp button,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp td, .stApp th {
    font-family: 'Space Grotesk', sans-serif;
}
.stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3 {
    color: var(--text);
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 1200px; }
.katex { color: var(--text) !important; font-size: 1.12em; }

/* ---------- Barre latérale ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1526, #0B1120);
    border-right: 1px solid var(--border);
}
.side-logo { font-size: 1.5rem; font-weight: 700; color: var(--text); }
.side-sub { color: var(--muted); font-size: .85rem; margin-bottom: 1rem; }
.side-titre {
    color: var(--accent2); font-size: .75rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: .12em;
    margin: 1.2rem 0 .3rem; padding-bottom: .3rem;
    border-bottom: 1px dashed var(--border);
}
.side-note {
    margin-top: 1.2rem; padding: .7rem .9rem; border-radius: 10px;
    background: rgba(16,185,129,.08); border: 1px dashed rgba(16,185,129,.4);
    color: var(--muted); font-size: .85rem;
}

/* ---------- Labels des widgets ---------- */
[data-testid="stWidgetLabel"] p {
    color: var(--muted) !important; font-size: .78rem !important;
    text-transform: uppercase; letter-spacing: .08em; font-weight: 600;
}

/* ---------- Champs de saisie ---------- */
div[data-baseweb="input"], div[data-baseweb="base-input"] {
    background: transparent !important; border: none !important;
}
[data-testid="stNumberInputContainer"], div[data-baseweb="select"] > div {
    background: var(--panel2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    transition: border-color .2s, box-shadow .2s;
}
[data-testid="stNumberInputContainer"]:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(16,185,129,.2);
}
.stApp input {
    background: transparent !important; color: var(--text) !important;
    caret-color: var(--accent); font-family: 'JetBrains Mono', monospace !important;
}
div[data-baseweb="select"] * { color: var(--text) !important; }
div[data-baseweb="select"] svg { fill: var(--accent) !important; }

/* Boutons +/- des nombres */
[data-testid="stNumberInput"] button {
    background: transparent !important; color: var(--accent) !important;
    border: none !important; border-left: 1px solid var(--border) !important;
}
[data-testid="stNumberInput"] button:hover {
    background: var(--accent) !important; color: var(--bg) !important;
}

/* Menu déroulant */
div[data-baseweb="popover"] > div, ul[role="listbox"] {
    background: var(--panel2) !important; border: 1px solid var(--border);
    border-radius: 10px;
}
li[role="option"] { color: var(--text) !important; background: transparent !important; }
li[role="option"]:hover, li[aria-selected="true"] {
    background: rgba(16,185,129,.18) !important;
}

/* ---------- Bouton principal ---------- */
.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #10B981, #F59E0B) !important;
    color: var(--bg) !important; border: none !important;
    border-radius: 999px !important; padding: .85rem 1.5rem !important;
    font-weight: 700 !important; letter-spacing: .05em;
    box-shadow: 0 8px 24px rgba(16,185,129,.25);
    transition: transform .15s ease, box-shadow .15s ease;
}
.stButton > button p { color: var(--bg) !important; font-size: 1.05rem; font-weight: 700; }
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(245,158,11,.35);
}
.stButton > button:active { transform: translateY(0); }

/* ---------- Onglets ---------- */
.stTabs [data-baseweb="tab-list"] { gap: .5rem; background: transparent; }
.stTabs [data-baseweb="tab"] {
    background: var(--panel); border-radius: 10px 10px 0 0;
    padding: .5rem 1.2rem;
}
.stTabs [data-baseweb="tab"] p { color: var(--muted); }
.stTabs [aria-selected="true"] p { color: var(--accent) !important; font-weight: 700; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--accent) !important; }
.stTabs [data-baseweb="tab-border"] { background: var(--border) !important; }

/* ---------- En-tête ---------- */
.hero {
    position: relative; overflow: hidden;
    background: linear-gradient(120deg, rgba(16,185,129,.12), rgba(245,158,11,.06));
    border: 1px solid var(--border); border-radius: 20px;
    padding: 2rem 2.2rem; margin-bottom: 1.5rem;
}
.hero::after {
    content: ""; position: absolute; right: -60px; top: -60px;
    width: 230px; height: 230px; border-radius: 50%;
    background: radial-gradient(circle, rgba(245,158,11,.35), transparent 70%);
}
.hero-badge {
    display: inline-block; font-size: .72rem; letter-spacing: .14em;
    text-transform: uppercase; color: var(--accent2);
    border: 1px solid rgba(245,158,11,.4); padding: .25rem .75rem;
    border-radius: 999px; margin-bottom: .8rem;
}
.hero-titre { font-size: 2.6rem; font-weight: 700; color: var(--text); line-height: 1.1; }
.hero-titre span { color: var(--accent); }
.hero-texte { color: var(--muted); margin-top: .5rem; font-size: 1.05rem; }

/* ---------- Titres d'étapes ---------- */
.etape {
    display: flex; align-items: center; gap: .8rem;
    font-size: 1.3rem; font-weight: 700; color: var(--text);
    margin: 1.6rem 0 .9rem;
}
.etape-num {
    font-family: 'JetBrains Mono', monospace; font-size: .85rem;
    color: var(--bg); background: var(--accent);
    padding: .2rem .55rem; border-radius: 8px;
}
.etape::after {
    content: ""; flex: 1; height: 1px;
    background: linear-gradient(90deg, var(--border), transparent);
}

/* ---------- Badge des contraintes ---------- */
.badge-c {
    height: 40px; display: flex; align-items: center; justify-content: center;
    border-radius: 10px; background: rgba(16,185,129,.12);
    border: 1px solid rgba(16,185,129,.35); color: var(--accent);
    font-family: 'JetBrains Mono', monospace; font-weight: 600;
}
.badge-c.premiere { margin-top: 29px; }

/* ---------- Cartes de résultats ---------- */
.cartes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin: .6rem 0 1rem; }
.carte {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 16px; padding: 1.1rem 1.3rem;
}
.carte-label { color: var(--muted); font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; }
.carte-val {
    font-family: 'JetBrains Mono', monospace; font-size: 1.8rem;
    font-weight: 600; color: var(--text); margin-top: .3rem;
}
.carte-z {
    border-color: rgba(245,158,11,.5);
    background: linear-gradient(135deg, rgba(245,158,11,.14), var(--panel));
}
.carte-z .carte-val { color: var(--accent2); }
@media (max-width: 640px) { .cartes { grid-template-columns: 1fr; } }

/* ---------- Alertes ---------- */
.alerte {
    padding: .85rem 1.1rem; border-radius: 12px; margin: .6rem 0;
    border-left: 4px solid; background: var(--panel);
}
.alerte-succes { border-color: var(--accent); color: #A7F3D0; }
.alerte-erreur { border-color: var(--danger); color: #FECDD3; }
.alerte-attention { border-color: var(--accent2); color: #FDE68A; }

/* ---------- Tableau des sommets ---------- */
.tab-sommets {
    width: 100%; border-collapse: separate; border-spacing: 0;
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 14px; overflow: hidden; font-size: .92rem;
}
.tab-sommets th {
    background: #0D1526; color: var(--muted); text-align: left;
    padding: .7rem 1rem; font-size: .74rem; text-transform: uppercase;
    letter-spacing: .08em; border: none;
}
.tab-sommets td {
    padding: .6rem 1rem; border: none; border-top: 1px solid var(--border);
    color: var(--text); font-family: 'JetBrains Mono', monospace;
}
.tab-sommets tr.ligne-opt td {
    background: rgba(245,158,11,.12); color: var(--accent2); font-weight: 700;
}
"""

st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Fonctions pour la méthode graphique
# ----------------------------------------------------------------------
def est_admissible(x, y, contraintes, tol=1e-7):
    """Vérifie x>=0, y>=0 et toutes les contraintes."""
    if x < -tol or y < -tol:
        return False
    for a, b, signe, d in contraintes:
        v = a * x + b * y
        if signe == "<=" and v > d + tol:
            return False
        if signe == ">=" and v < d - tol:
            return False
        if signe == "=" and abs(v - d) > tol:
            return False
    return True


def calculer_sommets(contraintes):
    """Sommets du domaine admissible (intersections de droites filtrées)."""
    droites = [(a, b, d) for a, b, _, d in contraintes]
    droites += [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]  # x = 0 et y = 0

    sommets = []
    for (a1, b1, d1), (a2, b2, d2) in combinations(droites, 2):
        det = a1 * b2 - a2 * b1
        if abs(det) < 1e-12:
            continue  # droites parallèles
        x = (d1 * b2 - d2 * b1) / det
        y = (a1 * d2 - a2 * d1) / det
        if est_admissible(x, y, contraintes):
            if not any(abs(x - sx) < 1e-6 and abs(y - sy) < 1e-6
                       for sx, sy in sommets):
                sommets.append((x, y))
    return sommets


def tracer_graphique(contraintes, c1, c2, solution=None):
    """Retourne (figure matplotlib, liste des sommets admissibles)."""
    sommets = calculer_sommets(contraintes)

    xs = [s[0] for s in sommets]
    ys = [s[1] for s in sommets]
    for a, b, _, d in contraintes:
        if a != 0 and d / a > 0:
            xs.append(d / a)
        if b != 0 and d / b > 0:
            ys.append(d / b)
    xmax = max(xs + [5.0]) * 1.2
    ymax = max(ys + [5.0]) * 1.2

    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor(PANNEAU)
    ax.set_facecolor(FOND)
    x_vals = np.linspace(0, xmax, 400)

    # Droites des contraintes
    for i, (a, b, signe, d) in enumerate(contraintes):
        couleur = COULEURS_DROITES[i % len(COULEURS_DROITES)]
        label = f"C{i+1} : {a:g}x + {b:g}y {signe} {d:g}"
        if b != 0:
            ax.plot(x_vals, (d - a * x_vals) / b, color=couleur,
                    linewidth=2, label=label)
        elif a != 0:
            ax.axvline(d / a, color=couleur, linewidth=2, label=label)

    # Domaine admissible
    if len(sommets) >= 3:
        cx = sum(s[0] for s in sommets) / len(sommets)
        cy = sum(s[1] for s in sommets) / len(sommets)
        tries = sorted(sommets,
                       key=lambda s: np.arctan2(s[1] - cy, s[0] - cx))
        px, py = zip(*tries)
        ax.fill(px, py, facecolor=VERT, alpha=0.22, edgecolor=VERT,
                linewidth=1.5, hatch="//", label="Domaine admissible")
    elif len(sommets) == 2:
        px, py = zip(*sommets)
        ax.plot(px, py, color=VERT, linewidth=5, alpha=0.6,
                label="Domaine admissible")

    # Sommets
    for i, (sx, sy) in enumerate(sommets):
        ax.scatter(sx, sy, s=45, color="white", edgecolor=VERT,
                   linewidth=1.5, zorder=5)
        ax.annotate(f"S{i+1}", (sx, sy), textcoords="offset points",
                    xytext=(7, 7), fontsize=9, color=TEXTE,
                    bbox=dict(boxstyle="round,pad=0.25", fc=PANNEAU,
                              ec=BORD))

    # Droite d'isovaleur et optimum
    if solution is not None:
        sx, sy = solution
        z = c1 * sx + c2 * sy
        if c2 != 0:
            ax.plot(x_vals, (z - c1 * x_vals) / c2, color=AMBRE,
                    linestyle="--", linewidth=2, label=f"Z = {z:.2f}")
        elif c1 != 0:
            ax.axvline(z / c1, color=AMBRE, linestyle="--", linewidth=2,
                       label=f"Z = {z:.2f}")
        ax.plot(sx, sy, marker="*", color=AMBRE, markersize=22,
                markeredgecolor="white", linestyle="none",
                label="Optimum", zorder=6)

    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.set_xlabel("x", color=GRIS)
    ax.set_ylabel("y", color=GRIS)
    ax.set_title("Méthode graphique", color=TEXTE, fontsize=13,
                 fontweight="bold", loc="left")
    ax.tick_params(colors=GRIS)
    for spine in ax.spines.values():
        spine.set_color(BORD)
    ax.grid(True, color=BORD, linewidth=0.8)
    ax.legend(loc="upper right", fontsize=8, facecolor=PANNEAU,
              edgecolor=BORD, labelcolor=TEXTE)

    return fig, sommets


# ----------------------------------------------------------------------
# Petits composants d'interface
# ----------------------------------------------------------------------
def fmt(v):
    """Arrondi à 4 décimales sans afficher -0.0000."""
    return f"{round(float(v), 4) + 0.0:.4f}"


def etape(numero, titre):
    st.markdown(
        f'<div class="etape"><span class="etape-num">{numero}</span>'
        f'<span>{titre}</span></div>',
        unsafe_allow_html=True
    )


def alerte(message, genre="succes"):
    icones = {"succes": "✔", "erreur": "✖", "attention": "⚠"}
    st.markdown(
        f'<div class="alerte alerte-{genre}"><b>{icones[genre]}</b> '
        f'{message}</div>',
        unsafe_allow_html=True
    )


def cartes_resultats(vx, vy, vz, mode):
    html = (
        '<div class="cartes">'
        f'<div class="carte"><div class="carte-label">x*</div>'
        f'<div class="carte-val">{fmt(vx)}</div></div>'
        f'<div class="carte"><div class="carte-label">y*</div>'
        f'<div class="carte-val">{fmt(vy)}</div></div>'
        f'<div class="carte carte-z"><div class="carte-label">'
        f'Z* · {mode}</div><div class="carte-val">{fmt(vz)}</div></div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def tableau_sommets(sommets, c1, c2, solution):
    lignes = ""
    for i, (sx, sy) in enumerate(sommets):
        z = c1 * sx + c2 * sy
        opt = (solution is not None
               and abs(sx - solution[0]) < 1e-5
               and abs(sy - solution[1]) < 1e-5)
        classe = ' class="ligne-opt"' if opt else ""
        marque = " ★" if opt else ""
        lignes += (f"<tr{classe}><td>S{i+1}{marque}</td><td>{fmt(sx)}</td>"
                   f"<td>{fmt(sy)}</td><td>{fmt(z)}</td></tr>")
    return ('<table class="tab-sommets"><thead><tr><th>Sommet</th>'
            '<th>x</th><th>y</th><th>Z</th></tr></thead><tbody>'
            + lignes + "</tbody></table>")


def expr_latex(a, b):
    """Écrit a·x + b·y proprement en LaTeX."""
    morceaux = []
    for coef, var in ((a, "x"), (b, "y")):
        if coef == 0:
            continue
        signe = "-" if coef < 0 else "+"
        val = abs(coef)
        morceaux.append((signe, var if val == 1 else f"{val:g}{var}"))
    if not morceaux:
        return "0"
    texte = ("-" if morceaux[0][0] == "-" else "") + morceaux[0][1]
    for signe, terme in morceaux[1:]:
        texte += f" {signe} {terme}"
    return texte


def modele_latex(mode, c1, c2, contraintes):
    op = r"\max" if mode == "Maximisation" else r"\min"
    symboles = {"<=": r"\leq", ">=": r"\geq", "=": "="}
    lignes = [f"{expr_latex(a, b)} {symboles[s]} {d:g}"
              for a, b, s, d in contraintes]
    lignes.append(r"x,\ y \geq 0")
    return (op + r"\ Z = " + expr_latex(c1, c2)
            + r"\qquad \text{s.c.}\ \begin{cases}"
            + r" \\ ".join(lignes) + r"\end{cases}")


# ----------------------------------------------------------------------
# Barre latérale : paramètres du problème
# ----------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div class="side-logo">🧭 LineaVision</div>'
        '<div class="side-sub">Panneau de configuration</div>',
        unsafe_allow_html=True
    )

    mode = st.selectbox(
        "Type d'optimisation",
        ["Maximisation", "Minimisation"]
    )

    st.markdown('<div class="side-titre">Fonction objectif</div>',
                unsafe_allow_html=True)
    st.latex("Z = c_1x + c_2y")
    c1 = st.number_input("Coefficient c₁ (x)", value=3.0)
    c2 = st.number_input("Coefficient c₂ (y)", value=2.0)

    st.markdown('<div class="side-titre">Dimensions</div>',
                unsafe_allow_html=True)
    n = st.number_input(
        "Nombre de contraintes",
        min_value=1,
        max_value=15,
        value=3,
        step=1
    )

    st.markdown(
        '<div class="side-note">Variables de décision : '
        'x ≥ 0 et y ≥ 0</div>',
        unsafe_allow_html=True
    )


# ----------------------------------------------------------------------
# En-tête
# ----------------------------------------------------------------------
st.markdown(
    '<div class="hero">'
    '<div class="hero-badge">◆ Recherche opérationnelle</div>'
    '<div class="hero-titre">Linea<span>Vision</span></div>'
    '<div class="hero-texte">Modélise, résous et visualise tes programmes '
    'linéaires à deux variables — méthode graphique &amp; solveur CBC.</div>'
    '</div>',
    unsafe_allow_html=True
)

# ----------------------------------------------------------------------
# Saisie des contraintes
# ----------------------------------------------------------------------
etape("01", "Contraintes du modèle")

contraintes = []

exemples = [
    (1.0, 1.0, 4.0),
    (1.0, 0.0, 2.0),
    (0.0, 1.0, 3.0)
]

for i in range(int(n)):
    a0, b0, d0 = exemples[i] if i < 3 else (1.0, 1.0, 5.0)
    visibilite = "visible" if i == 0 else "collapsed"
    classe_badge = "badge-c premiere" if i == 0 else "badge-c"

    col0, col1, col2, col3, col4 = st.columns([0.7, 2, 2, 1.5, 2])

    col0.markdown(f'<div class="{classe_badge}">C{i+1}</div>',
                  unsafe_allow_html=True)
    a = col1.number_input("Coef. x", value=a0, key=f"a{i}",
                          label_visibility=visibilite)
    b = col2.number_input("Coef. y", value=b0, key=f"b{i}",
                          label_visibility=visibilite)
    signe = col3.selectbox("Signe", ["<=", ">=", "="], key=f"s{i}",
                           label_visibility=visibilite)
    d = col4.number_input("Second membre", value=d0, key=f"d{i}",
                          label_visibility=visibilite)

    contraintes.append((a, b, signe, d))

etape("02", "Aperçu du modèle")
st.latex(modele_latex(mode, c1, c2, contraintes))

st.write("")
lancer = st.button("⚡ Lancer l'optimisation", type="primary")

# ----------------------------------------------------------------------
# Résolution
# ----------------------------------------------------------------------
if lancer:

    sens = (
        pulp.LpMaximize
        if mode == "Maximisation"
        else pulp.LpMinimize
    )

    probleme = pulp.LpProblem("Optimisation", sens)

    # PuLP 4+ : variables créées via le problème ; PuLP 2/3 : LpVariable
    if hasattr(probleme, "add_variable"):
        x = probleme.add_variable("x", lowBound=0)
        y = probleme.add_variable("y", lowBound=0)
    else:
        x = pulp.LpVariable("x", lowBound=0)
        y = pulp.LpVariable("y", lowBound=0)

    probleme += c1 * x + c2 * y

    for a, b, signe, d in contraintes:
        if signe == "<=":
            probleme += a * x + b * y <= d
        elif signe == ">=":
            probleme += a * x + b * y >= d
        else:
            probleme += a * x + b * y == d

    try:
        if hasattr(pulp, "PULP_CBC_CMD"):
            probleme.solve(pulp.PULP_CBC_CMD(msg=False))
        else:
            probleme.solve()  # solveur par défaut (PuLP 4+)
    except Exception as e:
        alerte(f"Erreur du solveur CBC : {e}", "erreur")
        st.stop()

    # Résultats
    etape("03", "Résultats")

    statut = pulp.LpStatus[probleme.status]
    solution = None

    if statut == "Optimal":
        alerte("Solution optimale trouvée !", "succes")
        cartes_resultats(pulp.value(x), pulp.value(y),
                         pulp.value(probleme.objective), mode)
        solution = (pulp.value(x), pulp.value(y))

    elif statut == "Infeasible":
        alerte("Problème infaisable : aucune solution ne vérifie "
               "toutes les contraintes.", "erreur")
    elif statut == "Unbounded":
        alerte("Problème non borné : la fonction objectif peut "
               "s'améliorer indéfiniment.", "attention")
    else:
        alerte(f"Statut : {statut}", "attention")

    # Approche graphique
    etape("04", "Approche graphique")

    try:
        fig, sommets = tracer_graphique(contraintes, c1, c2, solution)

        onglet_graphe, onglet_sommets = st.tabs(
            ["📈 Graphique", "📋 Tableau des sommets"]
        )

        with onglet_graphe:
            st.pyplot(fig)
            plt.close(fig)

        with onglet_sommets:
            if sommets:
                st.markdown(tableau_sommets(sommets, c1, c2, solution),
                            unsafe_allow_html=True)
            else:
                alerte("Aucun sommet admissible.", "attention")

        if solution is not None:
            alerte(f"Valeur optimale : "
                   f"{pulp.value(probleme.objective):.4f}", "succes")

    except Exception as e:
        alerte(f"Erreur graphique : {e}", "erreur")
