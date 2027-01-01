import base64
import html
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

PINK = "#FF2E93"
DEPT = "Modern and Contemporary Art"

st.set_page_config(
    page_title="Do Women Still Have To Be Naked?",
    page_icon="🦍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@500;700;900&display=swap');
.block-container { padding: 1.25rem 2.3rem 1.5rem !important; max-width: 100% !important; }
header[data-testid="stHeader"] { background: transparent !important; height: 2rem !important; }
.stApp { background-color: #FFE800 !important; color: #000; font-family: Archivo, Arial, sans-serif; }
.section-header { font-size: 1.6rem; font-weight: 900; border-bottom: 4px solid #000; padding-bottom: 4px; margin: 2.5rem 0 .9rem; color: #000; }
details { background: #FFE800 !important; border: 2.5px solid #000 !important; border-radius: 0 !important; margin-top: 1.5rem; }
details summary { font-weight: 900 !important; color: #000 !important; }
.gallery-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 18px; margin-top: 15px; }
.artwork-container { position: relative; background: #000; border: 3px solid #000; }
.artwork-container img { width: 100%; height: 270px; object-fit: contain; display: block; transition: opacity .2s; }
.artwork-container:hover img { opacity: .85; }
.no-photo-card { width: 100%; height: 270px; background: #000; color: #FFE800; display: flex; flex-direction: column; justify-content: space-between; padding: 16px; box-sizing: border-box; overflow: hidden; }
.no-photo-title { font-size: .95rem; font-weight: 900; color: #FFF; line-height: 1.2; margin: 8px 0 6px; }
.no-photo-body { font-size: .82rem; line-height: 1.4; }
.no-photo-badge { font-size: .7rem; font-weight: 900; background: #222; padding: 3px 8px; }
.artwork-tooltip { visibility: hidden; opacity: 0; position: absolute; bottom: 103%; left: 0; right: 0; background: #000; color: #FFE800; border: 2px solid #FFE800; padding: 10px; font-size: .78rem; line-height: 1.35; z-index: 1000; transition: opacity .2s; pointer-events: none; }
.artwork-container:hover .artwork-tooltip { visibility: visible; opacity: 1; }
.badge-subject-fem { color: #FF6BB0; font-weight: 900; }
.poster-footer { margin: 28px 0 20px; padding: 14px 18px; background: #FF2E93; color: #000; font-size: .85rem; font-weight: 700; }
.poster-footer a { color: #000 !important; font-weight: 900; text-decoration: underline; }
</style>
""",
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent


def find_file(name):
    path = BASE_DIR / name
    return path if path.exists() else BASE_DIR / "data" / name


AUDIT_CSV = find_file("met_modern_art.csv")
NUDES_CSV = find_file("art_images.csv")


def clean_pipe_text(val) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "Unknown"
    parts = [p.strip() for p in str(val).split("|") if p.strip()]
    return " / ".join(dict.fromkeys(parts)) if parts else "Unknown"


@st.cache_data
def load_data():
    if not AUDIT_CSV.exists():
        st.error(f"Data file not found at: {AUDIT_CSV}. Ensure it is committed to GitHub.")
        st.stop()

    flags = ["Is_Female_Nude", "Is_Male_Nude", "Is_Nude"]
    df_audit = pd.read_csv(AUDIT_CSV, low_memory=False)
    for col in flags:
        df_audit[col] = df_audit[col].fillna(False).astype(bool)
    df_audit["Artist_Clean"] = df_audit["Artist Display Name"].apply(clean_pipe_text)

    if NUDES_CSV.exists():
        df_nudes = pd.read_csv(NUDES_CSV, low_memory=False)
        for col in flags:
            df_nudes[col] = df_nudes[col].fillna(False).astype(bool)
        df_nudes["primaryImageSmall"] = df_nudes["primaryImageSmall"].fillna("").astype(str)
    else:
        df_nudes = df_audit[df_audit["Is_Nude"]].copy()
        df_nudes["primaryImageSmall"] = ""

    df_nudes["Artist_Clean"] = df_nudes["Artist Display Name"].apply(clean_pipe_text)
    return df_audit, df_nudes


df_audit, df_nudes = load_data()


def attributed(frame):
    return frame[frame["Gender Category"].isin(["Female", "Male"])]


def shares(frame):
    artists = attributed(frame).drop_duplicates("Artist_Clean")
    nudes = frame[frame["Is_Nude"]]
    pct_artists = 100 * (artists["Gender Category"] == "Female").mean() if len(artists) else 0
    pct_nudes = 100 * nudes["Is_Female_Nude"].mean() if len(nudes) else 0
    return pct_artists, pct_nudes


mod_artists, mod_nudes = shares(df_audit[df_audit["Department"] == DEPT])
named_works = attributed(df_audit)
pct_fem_works = 100 * (named_works["Gender Category"] == "Female").mean() if len(named_works) else 0

# ---------- Poster ----------
candidates = [
    BASE_DIR / folder / name
    for folder in ["", "assets"]
    for name in ["figure_sketch2.PNG", "figure_sketch2.png"]
]
found = next((p for p in candidates if p.exists()), None)
figure = ""
if found:
    from io import BytesIO
    from PIL import Image

    img = Image.open(found).convert("RGBA")
    box = img.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    buf = BytesIO()
    img.crop(box).save(buf, format="PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    figure = f'<img src="data:image/png;base64,{data}" alt="Sketch of a nude woman, her face covered by a black circle">'

st.html(f"""
<style>
.poster {{ font-family: Archivo, 'Arial Black', sans-serif; color: #000; }}
.poster-main {{ display: flex; flex-wrap: wrap; gap: 24px; }}
.poster-words {{ flex: 1 1 420px; padding: 12px 0 24px; }}
.poster h1 {{ font-family: inherit; font-weight: 900; color: #000; font-size: clamp(2.4rem, 5.2vw, 5.4rem); line-height: .98; letter-spacing: -.03em; margin: 0; padding: 0; }}
.poster .claim {{ font-weight: 900; font-size: clamp(1.5rem, 2.8vw, 2.8rem); line-height: 1.15; margin: 48px 0; }}
.poster .claim b {{ background: {PINK}; padding: 0 .12em; }}
.poster .context {{ font-weight: 500; line-height: 1.5; max-width: 60ch; }}
.poster-figure {{ flex: 0 0 45%; position: relative; }}
.poster-figure img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; object-position: bottom; }}
.poster .context {{ margin-bottom: 0; }}
.poster-words {{ padding-bottom: 0 !important; }}
@media (max-width: 800px) {{
  .poster-figure {{ flex-basis: 100%; height: 90vh; }}
}}
</style>
<div class="poster">
  <div class="poster-main">
    <div class="poster-words">
      <h1>Do women still have to be naked to get into the Met. Museum?</h1>
      <div class="claim">In Modern and Contemporary Art, <b>{mod_artists:.0f}%</b> of artists on view are women, but <b>{mod_nudes:.0f}%</b> of nudes are female.</div>
      <p class="context">In 1989, the Guerrilla Girls reported that fewer than 5% of artists in the Met’s Modern Art sections were women, but 85% of the nudes were female. Across all departments today, women made {pct_fem_works:.0f}% of attributed 20th and 21st century works on view.</p>
    </div>
    <div class="poster-figure">{figure}</div>
</div>
""")

# ---------- Chart ----------
st.markdown('<div class="section-header">Women as artists and as nudes, by department</div>', unsafe_allow_html=True)

rows = []
for dept, sub in df_audit.groupby("Department"):
    nudes = sub[sub["Is_Nude"]]
    if nudes.empty:
        continue
    named = attributed(sub)
    for metric, count, total in [
        ("Works by women", int((named["Gender Category"] == "Female").sum()), len(named)),
        ("Female nudes", int(nudes["Is_Female_Nude"].sum()), len(nudes)),
    ]:
        rows.append({"Department": dept, "Metric": metric,
                     "Percentage": 100 * count / total if total else 0,
                     "Label": f"{count} of {total}"})

order = ["Works by women", "Female nudes"]
base = alt.Chart(pd.DataFrame(rows)).encode(
    y=alt.Y("Department:N", title=None, axis=alt.Axis(labelLimit=320, labelColor="#000", labelFontSize=12)),
    yOffset=alt.YOffset("Metric:N", sort=order),
    x=alt.X("Percentage:Q", title="Percent", scale=alt.Scale(domain=[0, 115]),
            axis=alt.Axis(values=[0, 25, 50, 75, 100], grid=False, labelColor="#000", titleColor="#000")),
)
bars = base.mark_bar().encode(
    color=alt.Color("Metric:N", scale=alt.Scale(domain=order, range=["#000000", PINK]),
                    legend=alt.Legend(title=None, orient="top", labelColor="#000")),
)
labels = base.mark_text(align="left", dx=4, color="#000").encode(text="Label:N")
st.altair_chart(
    (bars + labels).properties(height=alt.Step(18), background="#FFE800").configure_view(strokeOpacity=0),
    use_container_width=True,
)

# ---------- Gallery ----------
st.markdown('<div class="section-header">Nude artworks on view</div>', unsafe_allow_html=True)

col_filt1, col_filt2 = st.columns([1.2, 1.8])
with col_filt1:
    subject_filter = st.radio(
        "Filter Gallery by Subject:",
        ["All Nudes (115)", "Female Nude Subjects (89)", "Male Nude Subjects (29)"],
        horizontal=True,
    )

gallery_items = df_nudes.copy()
if subject_filter.startswith("Female Nude"):
    gallery_items = gallery_items[gallery_items["Is_Female_Nude"]]
elif subject_filter.startswith("Male Nude"):
    gallery_items = gallery_items[gallery_items["Is_Male_Nude"]]

gallery_items["has_photo"] = gallery_items["primaryImageSmall"].fillna("").astype(str).str.startswith("http")
gallery_items = gallery_items.sort_values(by="has_photo", ascending=False).reset_index(drop=True)

with col_filt2:
    with_img = int(gallery_items["has_photo"].sum())
    st.markdown(
        f"<div style='font-weight:800;padding-top:10px;color:#000'>Displaying {len(gallery_items)} works "
        f"({with_img} public-domain photos first, then {len(gallery_items) - with_img} without photos). "
        f"3 works depict both female and male nudes.</div>",
        unsafe_allow_html=True,
    )

cards = ['<div class="gallery-grid">']
for _, item in gallery_items.iterrows():
    title_raw = str(item.get("Title", "Untitled"))
    title = html.escape(title_raw)
    artist = html.escape(str(item.get("Artist_Clean", "Unknown")))
    dept = html.escape(str(item.get("Department", "Unknown")))
    gender = html.escape(str(item.get("Gender Category", "Unknown")))

    years = []
    for col in ["Object Begin Date", "Object End Date"]:
        try:
            year = int(float(item.get(col)))
            if year and year not in years:
                years.append(year)
        except (ValueError, TypeError):
            pass
    date_str = "–".join(map(str, years)) or "Date n/a"

    if item["Is_Female_Nude"] and item["Is_Male_Nude"]:
        subject = "Female & Male Nudes"
    elif item["Is_Female_Nude"]:
        subject = "Female Nude"
    elif item["Is_Male_Nude"]:
        subject = "Male Nude"
    else:
        subject = "Unspecified Nude"
    badge_class = "badge-subject-fem" if item["Is_Female_Nude"] else ""
    badge = f'<span class="{badge_class}">{subject}</span>'

    if item["has_photo"]:
        url = html.escape(str(item["primaryImageSmall"]))
        media = f'<img src="{url}" loading="lazy" alt="{title}">'
    elif item.get("Gender Category") == "Unknown":
        media = ('<div class="no-photo-card" style="background:#FFE800;align-items:center;justify-content:center">'
                 '<div style="width:150px;height:150px;border-radius:50%;background:#000"></div></div>')
    else:
        short = html.escape(title_raw[:55]) + ("..." if len(title_raw) > 55 else "")
        media = (f'<div class="no-photo-card"><div><span class="no-photo-badge">No public photo</span> {date_str}'
                 f'<div class="no-photo-title">{short}</div></div>'
                 f'<div class="no-photo-body"><b>By:</b> {artist} ({gender})<br><b>Subject:</b> {badge}</div></div>')

    cards.append(
        f'<div class="artwork-container">{media}<div class="artwork-tooltip">'
        f'<b style="color:#FFF">{title}</b><br><b>Date:</b> {date_str}<br><b>Artist:</b> {artist} ({gender})<br>'
        f'<b>Subject:</b> {badge}<br><b>Department:</b> {dept}</div></div>'
    )
cards.append("</div>")
st.html("".join(cards))

# ---------- Methodology ----------
with st.expander("Methodology, Data Pipeline & Analytical Limitations"):
    st.markdown(
        r"""
**1. Data Ingestion & Cohort Definition (`ingestion.py`)**
* **Source:** Streamed in 2,500-row chunks directly from The Met's Open Access `MetObjects.csv` (~480,000+ records) via Git LFS.
* **On-View Filter:** Restricted to objects with an active `Gallery Number` at the time of extraction.
* **Era Filter:** Filtered to 20th- and 21st-century works (`Object Begin Date >= 1900` or `Object End Date >= 1900`), yielding **2,888 on-view artworks**.

**2. Creator Gender & Subject Classification**
* **Artist Gender Schema:** The Met's Open Access dataset explicitly populates `Artist Gender` only for `"Female"` creators (including pipe-delimited slots such as `"|Female"` for collaborative works) and leaves male creators blank. Records matching `"unknown"`, `"anonymous"`, `"unidentified"`, `"workshop"`, or `"school of"` were separated into **Unknown / Unattributed (627 works)**; remaining attributed records (**2,261 works**) were classified as **Female (182)** or **Male (2,079)**.
* **Nude Subject Detection:** Parsed curated Met subject `Tags` using word-boundary regular expressions (`\bfemale nudes?\b`, `\bmale nudes?\b`, `\bnudes?\b`), identifying **115 on-view nude artworks** (**89** depicting female nudes, **29** depicting male nudes, including **3** works tagged with both).
* **1989 Comparison:** The headline uses unique artists and nude works in Modern and Contemporary Art. The Guerrilla Girls counted by hand in the galleries, so the methods are not identical.

**3. Image Retrieval & Limitations (`pull_images.py`)**
* **Public Domain vs. Copyright:** Queried the Met Collection REST API (`/public/collection/v1/objects/{id}`) for all 115 nude works. **54** returned open-access photography; the other **61** are shown without photos.
* **Multi-Party Metadata Limitation:** Pipe-delimited attributions (e.g., `"Edgar Degas|A.-A. Hébrard et Cie"` or design studios and collectives where `Artist Gender` is unpopulated) default to `"Male"` under the Met's sparse gender schema.
"""
    )

st.markdown(
    '<div class="poster-footer">Data: <a href="https://github.com/metmuseum/openaccess" target="_blank">The Met Open Access CSV</a> '
    'and <a href="https://metmuseum.github.io/" target="_blank">Collection API</a>. '
    'Illustration and code: Destiny Brewington (<a href="https://github.com/destinykb" target="_blank">GitHub</a>), 2026. '
    'Inspired by the Guerrilla Girls, <em>Do women have to be naked to get into the Met. Museum?</em> (1989).</div>',
    unsafe_allow_html=True,
)