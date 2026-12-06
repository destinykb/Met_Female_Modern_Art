import base64
import html
from pathlib import Path
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

# Page config
st.set_page_config(
    page_title="Do Women Still Have To Be Naked?",
    page_icon="🦍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        /* Compact Streamlit viewport padding so hero + Then/Now fit above the fold */
        .block-container {
            padding-top: 1.25rem !important;
            padding-bottom: 1.5rem !important;
            padding-left: 2.3rem !important;
            padding-right: 2.3rem !important;
            max-width: 100% !important;
        }
        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 2rem !important;
        }

        /* Base page background: Yellow */
        .stApp {
            background-color: #FFE800 !important;
            color: #000000 !important;
            font-family: 'Helvetica Neue', 'Arial Black', sans-serif;
        }

        /* Poster Header typography */
        .poster-title {
            font-size: 2.85rem !important;
            font-weight: 900 !important;
            line-height: 0.98 !important;
            letter-spacing: -1.4px;
            color: #000000;
            margin-bottom: 0.25rem;
            text-transform: lowercase;
        }
        .poster-title span.italic-sub {
            font-style: italic;
            text-decoration: underline;
            text-underline-offset: 5px;
        }
        .poster-subtitle {
            font-size: 1.05rem !important;
            font-weight: 900;
            text-transform: uppercase;
            letter-spacing: 0.9px;
            color: #000000;
            border-bottom: 4px solid #000000;
            padding-bottom: 5px;
            margin-bottom: 0.75rem;
        }

        /* Red Callout Metrics matching original poster colorway */
        .stat-card {
            background-color: #FFE800;
            border: 2.5px solid #000000;
            padding: 9px 11px;
            box-shadow: 3px 3px 0px #000000;
            height: 100%;
        }
        .stat-number-red {
            font-size: 2.65rem;
            font-weight: 900;
            line-height: 0.95;
            color: #E00000 !important;
            letter-spacing: -1px;
        }
        .stat-label {
            font-size: 0.84rem;
            font-weight: 900;
            line-height: 1.16;
            margin-top: 6px;
            color: #000000;
            text-transform: uppercase;
        }
        .stat-subtext {
            font-size: 0.74rem;
            font-weight: 700;
            margin-top: 4px;
            color: #111111;
            line-height: 1.2;
        }

        /* Sub-headers inside Hero */
        .mini-chart-header {
            font-size: 1.0rem;
            font-weight: 900;
            text-transform: uppercase;
            border-bottom: 3.5px solid #000000;
            padding-bottom: 3px;
            margin-top: 0.75rem;
            margin-bottom: 0.4rem;
            color: #000000;
            letter-spacing: 0.3px;
        }

        /* Right-column Figure Illustration sized to align bottom with left charts */
        .hero-figure-wrap {
            display: flex;
            justify-content: center;
            align-items: flex-end;
            height: 100%;
            padding-top: 4px;
        }
        .hero-figure-wrap img {
            max-height: 485px;
            width: auto;
            max-width: 100%;
            object-fit: contain;
            display: block;
        }

        /* Full-width Horizontal Then vs. Now Strip under both Graphs and Drawing */
        .then-now-strip {
            background-color: #000000;
            color: #FFE800;
            border: 2.5px solid #000000;
            padding: 10px 16px;
            margin-top: 0.55rem;
            box-shadow: 3.5px 3.5px 0px #000000;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 22px;
            font-size: 0.8rem;
            line-height: 1.35;
        }
        .then-now-col {
            border-left: 3.5px solid #FFE800;
            padding-left: 11px;
        }
        .then-now-col.now-col {
            border-left: 3.5px solid #E00000;
        }
        .then-now-tag {
            font-weight: 900;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            color: #FFFFFF;
            font-size: 0.78rem;
            margin-bottom: 2px;
        }
        .then-now-tag span {
            color: #FF5555;
        }

        /* Gallery & Lower Section Headers */
        .section-header {
            font-size: 1.6rem;
            font-weight: 900;
            text-transform: uppercase;
            border-bottom: 4px solid #000000;
            padding-bottom: 4px;
            margin-top: 1.5rem;
            margin-bottom: 0.9rem;
            color: #000000;
        }

        /* Expander styling */
        details {
            background-color: #FFE800 !important;
            border: 2.5px solid #000000 !important;
            border-radius: 0px !important;
            box-shadow: 3px 3px 0px #000000;
            margin-top: 1.5rem;
        }
        details summary {
            font-weight: 900 !important;
            text-transform: uppercase;
            color: #000000 !important;
        }

        /* Gallery Grid & Hover Tooltip Styling */
        .gallery-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
            gap: 18px;
            margin-top: 15px;
        }
        .artwork-container {
            position: relative;
            background-color: #000000;
            border: 3px solid #000000;
            box-shadow: 4px 4px 0px #000000;
            overflow: visible;
        }
        .artwork-container img {
            width: 100%;
            height: 270px;
            object-fit: cover;
            display: block;
            transition: transform 0.2s ease-in-out, opacity 0.2s;
        }
        .artwork-container:hover img {
            opacity: 0.85;
            transform: scale(1.02);
        }

        /* Text-Only Black Card for works without photography */
        .no-photo-card {
            width: 100%;
            height: 270px;
            background: #000000;
            color: #FFE800;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            align-items: flex-start;
            text-align: left;
            padding: 16px;
            box-sizing: border-box;
            border: 1px solid #222222;
            overflow: hidden;
        }
        .no-photo-title {
            font-size: 0.95rem;
            font-weight: 900;
            color: #FFFFFF;
            line-height: 1.2;
            margin-top: 8px;
            margin-bottom: 6px;
        }
        .no-photo-body {
            font-size: 0.82rem;
            line-height: 1.4;
            color: #FFE800;
        }
        .no-photo-badge {
            font-size: 0.7rem;
            font-weight: 900;
            background: #222222;
            color: #FFE800;
            padding: 3px 8px;
            border-radius: 2px;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        /* Edge-safe CSS Tooltip on Hover */
        .artwork-tooltip {
            visibility: hidden;
            opacity: 0;
            position: absolute;
            bottom: 103%;
            left: 0;
            right: 0;
            background-color: #000000;
            color: #FFE800;
            border: 2px solid #FFE800;
            padding: 10px;
            border-radius: 2px;
            font-size: 0.78rem;
            font-weight: 600;
            line-height: 1.35;
            z-index: 1000;
            box-shadow: 4px 4px 0px rgba(0,0,0,0.6);
            transition: opacity 0.2s, visibility 0.2s;
            pointer-events: none;
        }
        .artwork-container:hover .artwork-tooltip {
            visibility: visible;
            opacity: 1;
        }
        .badge-female {
            color: #FFE800;
            font-weight: 900;
        }
        .badge-subject-fem {
            color: #FF5555;
            font-weight: 900;
        }

        .poster-footer {
            margin-top: 28px;
            margin-bottom: 20px;
            padding: 14px 18px;
            border-top: 3.5px solid #000000;
            border-bottom: 3.5px solid #000000;
            background-color: #FFE800;
            color: #000000;
            font-size: 0.82rem;
            font-weight: 700;
            line-height: 1.5;
            text-transform: uppercase;
            letter-spacing: 0.3px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
        }
        .poster-footer a {
            color: #000000 !important;
            font-weight: 900;
            text-decoration: underline;
            text-underline-offset: 3px;
            transition: color 0.15s ease-in-out;
        }
        .poster-footer a:hover {
            color: #E00000 !important;
        }
        .poster-footer .footer-tagline {
            font-weight: 900;
            letter-spacing: 0.5px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Load data
BASE_DIR = Path(__file__).resolve().parent

AUDIT_CSV = (
    BASE_DIR / "met_modern_art.csv"
    if (BASE_DIR / "met_modern_art.csv").exists()
    else BASE_DIR / "data" / "met_modern_art.csv"
)

NUDES_CSV = (
    BASE_DIR / "art_images.csv"
    if (BASE_DIR / "art_images.csv").exists()
    else BASE_DIR / "data" / "art_images.csv"
)


def clean_pipe_text(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "Unknown"
    parts = [p.strip() for p in str(val).split("|") if p.strip()]
    deduped = list(dict.fromkeys(parts))
    return " / ".join(deduped) if deduped else "Unknown"


@st.cache_data
def load_data():
    if not AUDIT_CSV.exists():
        st.error(
            f"Data file not found at: {AUDIT_CSV}. Ensure it is committed to GitHub."
        )
        st.stop()

    df_audit = pd.read_csv(AUDIT_CSV, low_memory=False)
    for col in ["Is_Female_Nude", "Is_Male_Nude", "Is_Nude"]:
        df_audit[col] = df_audit[col].fillna(False).astype(bool)

    df_audit["Artist_Clean"] = df_audit["Artist Display Name"].apply(clean_pipe_text)
    df_audit["Begin_Num"] = pd.to_numeric(df_audit["Object Begin Date"], errors="coerce")
    df_audit["End_Num"] = pd.to_numeric(df_audit["Object End Date"], errors="coerce")
    df_audit["Ref_Year"] = df_audit["Begin_Num"].where(
        df_audit["Begin_Num"] >= 1900, df_audit["End_Num"]
    )
    df_audit["Decade"] = (df_audit["Ref_Year"] // 10 * 10).astype("Int64")

    if NUDES_CSV.exists():
        df_nudes = pd.read_csv(NUDES_CSV, low_memory=False)
        for col in ["Is_Female_Nude", "Is_Male_Nude", "Is_Nude"]:
            df_nudes[col] = df_nudes[col].fillna(False).astype(bool)
        df_nudes["primaryImageSmall"] = (
            df_nudes["primaryImageSmall"].fillna("").astype(str)
        )
    else:
        df_nudes = df_audit[df_audit["Is_Nude"]].copy()
        df_nudes["primaryImageSmall"] = ""

    df_nudes["Artist_Clean"] = df_nudes["Artist Display Name"].apply(clean_pipe_text)
    return df_audit, df_nudes


df_audit, df_nudes = load_data()

# Compute Hero Metrics Upfront
named_works = df_audit[df_audit["Gender Category"].isin(["Female", "Male"])].copy()
total_named = len(named_works)
fem_works = len(named_works[named_works["Gender Category"] == "Female"])
pct_fem_works = (fem_works / total_named) * 100 if total_named else 0.0

unique_artists = named_works.drop_duplicates(subset=["Artist_Clean"]).copy()
total_artists = len(unique_artists)
fem_artists = len(unique_artists[unique_artists["Gender Category"] == "Female"])
pct_fem_artists = (fem_artists / total_artists) * 100 if total_artists else 0.0

nudes_all = df_audit[df_audit["Is_Nude"]]
total_nudes = len(nudes_all)
fem_nudes = int(nudes_all["Is_Female_Nude"].sum())
male_nudes = int(nudes_all["Is_Male_Nude"].sum())
pct_fem_nudes = (fem_nudes / total_nudes) * 100 if total_nudes else 0.0

# ==========================================
# TOP TIER: TITLE + KPIs + CHARTS | DRAWING
# ==========================================
col_header_left, col_header_right = st.columns([2.4, 1.1])

with col_header_left:
    st.markdown(
        '<div class="poster-title">Do women <span class="italic-sub">still</span> have to be naked to get into the Met. Museum?</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="poster-subtitle">Gender Disparities in the 20th & 21st Century Art of the Met Collection</div>',
        unsafe_allow_html=True,
    )

    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number-red">{pct_fem_works:.1f}%</div>
                <div class="stat-label">of attributed works on view are by women</div>
                <div class="stat-subtext">{fem_works:,} of {total_named:,} attributed ({len(df_audit):,} total on view)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with m_col2:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number-red">{pct_fem_artists:.1f}%</div>
                <div class="stat-label">of unique attributed artists are women</div>
                <div class="stat-subtext">{fem_artists:,} of {total_artists:,} unique creators on view</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with m_col3:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number-red">{pct_fem_nudes:.1f}%</div>
                <div class="stat-label">of nude artworks depict female subjects</div>
                <div class="stat-subtext">{fem_nudes} female vs. {male_nudes} male ({total_nudes} nude works)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Side-by-Side Analytical Charts
    chart_col1, chart_col2 = st.columns([1.35, 1.0])

    with chart_col1:
        st.markdown(
            '<div class="mini-chart-header">Female Creators vs. Female Nudes by Dept.</div>',
            unsafe_allow_html=True,
        )

        top_depts = df_audit["Department"].value_counts().head(7).index.tolist()
        dept_rows = []

        for dept in top_depts:
            sub = df_audit[df_audit["Department"] == dept]
            sub_named = sub[sub["Gender Category"].isin(["Female", "Male"])]
            sub_nudes = sub[sub["Is_Nude"]]

            f_art_cnt = int((sub_named["Gender Category"] == "Female").sum())
            n_art_cnt = len(sub_named)
            pct_f_artists = (f_art_cnt / n_art_cnt) * 100 if n_art_cnt else 0.0

            f_nude_cnt = int(sub_nudes["Is_Female_Nude"].sum())
            n_nude_cnt = len(sub_nudes)
            pct_f_nudes = (f_nude_cnt / n_nude_cnt) * 100 if n_nude_cnt else 0.0

            dept_rows.append({
                "Department": dept,
                "Metric": "% Works by Women",
                "Percentage": round(pct_f_artists, 1),
                "Count_Detail": f"{f_art_cnt} of {n_art_cnt} attributed works",
            })
            dept_rows.append({
                "Department": dept,
                "Metric": "% Nudes Depicting Women",
                "Percentage": round(pct_f_nudes, 1),
                "Count_Detail": (
                    f"{f_nude_cnt} of {n_nude_cnt} nude works"
                    if n_nude_cnt > 0
                    else "0 nude works on view"
                ),
            })

        chart_df = pd.DataFrame(dept_rows)

        dept_chart = (
            alt.Chart(chart_df)
            .mark_bar(stroke="#000000", strokeWidth=1.3)
            .encode(
                x=alt.X(
                    "Percentage:Q",
                    title="Percentage (%)",
                    scale=alt.Scale(domain=[0, 100]),
                    axis=alt.Axis(
                        tickColor="#000",
                        labelColor="#000",
                        titleColor="#000",
                        titleFontSize=11,
                        titleFontWeight="bold",
                        labelFontSize=10.5,
                        grid=True,
                        gridColor="#d4c000",
                    ),
                ),
                y=alt.Y(
                    "Department:N",
                    title=None,
                    sort="-x",
                    axis=alt.Axis(
                        labelColor="#000",
                        labelFontSize=11,
                        labelFontWeight="bold",
                        labelLimit=225,
                        tickColor="#000",
                    ),
                ),
                yOffset="Metric:N",
                color=alt.Color(
                    "Metric:N",
                    scale=alt.Scale(
                        domain=["% Works by Women", "% Nudes Depicting Women"],
                        range=["#000000", "#E00000"],
                    ),
                    legend=alt.Legend(
                        title=None,
                        orient="bottom",
                        direction="horizontal",
                        labelColor="#000000",
                        labelFontSize=11,
                        labelFontWeight="bold",
                        offset=2,
                    ),
                ),
                tooltip=[
                    alt.Tooltip("Department:N", title="Department"),
                    alt.Tooltip("Metric:N", title="Metric"),
                    alt.Tooltip("Percentage:Q", format=".1f", title="% Share"),
                    alt.Tooltip("Count_Detail:N", title="Sample Size (n)"),
                ],
            )
            .properties(height=245, background="#FFE800")
            .configure_view(strokeOpacity=0)
        )
        st.altair_chart(dept_chart, use_container_width=True)

    with chart_col2:
        st.markdown(
            '<div class="mini-chart-header">Works by Women Over Time (1900s–2020s)</div>',
            unsafe_allow_html=True,
        )

        decade_named = df_audit[
            (df_audit["Gender Category"].isin(["Female", "Male"]))
            & (df_audit["Decade"].notna())
            & (df_audit["Decade"] >= 1900)
            & (df_audit["Decade"] <= 2020)
        ].copy()

        decade_summary = (
            decade_named.groupby("Decade")
            .agg(
                Total_Attributed=("Object ID", "count"),
                Female_Works=("Gender Category", lambda s: (s == "Female").sum()),
            )
            .reset_index()
        )
        decade_summary["Pct_Female"] = (
            decade_summary["Female_Works"] / decade_summary["Total_Attributed"] * 100
        ).round(1)
        decade_summary["Decade_Short"] = "'" + (
            decade_summary["Decade"] % 100
        ).astype(str).str.zfill(2)
        decade_summary["Decade_Full"] = decade_summary["Decade"].astype(str) + "s"
        decade_summary["Sample_Info"] = (
            decade_summary["Female_Works"].astype(str)
            + " of "
            + decade_summary["Total_Attributed"].astype(str)
            + " attributed works"
        )

        decade_bars = (
            alt.Chart(decade_summary)
            .mark_bar(color="#000000", stroke="#000000", strokeWidth=1.3)
            .encode(
                x=alt.X(
                    "Decade_Short:N",
                    title="Creation Decade",
                    sort=list(decade_summary["Decade_Short"]),
                    axis=alt.Axis(
                        labelColor="#000",
                        labelFontWeight="bold",
                        labelFontSize=10,
                        titleColor="#000",
                        titleFontSize=11,
                        titleFontWeight="bold",
                        labelAngle=0,
                    ),
                ),
                y=alt.Y(
                    "Pct_Female:Q",
                    title="% by Women",
                    scale=alt.Scale(domain=[0, 50]),
                    axis=alt.Axis(
                        labelColor="#000",
                        labelFontSize=10.5,
                        titleColor="#000",
                        titleFontSize=11,
                        titleFontWeight="bold",
                        grid=True,
                        gridColor="#d4c000",
                    ),
                ),
                tooltip=[
                    alt.Tooltip("Decade_Full:N", title="Decade"),
                    alt.Tooltip("Pct_Female:Q", format=".1f", title="% by Women"),
                    alt.Tooltip("Sample_Info:N", title="Sample Size (n)"),
                ],
            )
        )

        decade_labels = decade_bars.mark_text(
            align="center",
            baseline="bottom",
            dy=-3,
            fontWeight="bold",
            color="#E00000",
            fontSize=10,
        ).encode(text=alt.Text("Pct_Female:Q", format=".0f"))

        decade_chart = (
            (decade_bars + decade_labels)
            .properties(height=245, background="#FFE800")
            .configure_view(strokeOpacity=0)
        )
        st.altair_chart(decade_chart, use_container_width=True)

with col_header_right:
    local_img_candidates = [
        BASE_DIR / "figure_sketch2.PNG",
        BASE_DIR / "figure_sketch2.png",
        BASE_DIR / "assets" / "figure_sketch2.PNG",
        BASE_DIR / "assets" / "figure_sketch2.png",
    ]
    found_img = next((p for p in local_img_candidates if p.exists()), None)

    if found_img:
        img_b64 = base64.b64encode(found_img.read_bytes()).decode("utf-8")
        st.markdown(
            f'<div class="hero-figure-wrap"><img src="data:image/png;base64,{img_b64}" alt="Figure Study" /></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="border: 4px solid #000; padding: 30px; background: #000; color: #FFE800; text-align: center; margin-top: 10px;">
                <h1 style="font-size: 3rem; margin: 0;">🦍</h1>
                <p style="font-weight: 900; margin: 5px 0 0 0; font-size: 0.8rem; text-transform: uppercase;">
                    Place figure_sketch2.PNG in root folder
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==========================================
# SECOND TIER: FULL-WIDTH HORIZONTAL THEN VS. NOW
# ==========================================
st.markdown(
    f"""
    <div class="then-now-strip">
        <div class="then-now-col">
            <div class="then-now-tag">THEN — 1989 GUERRILLA GIRLS POSTER</div>
            <div>In their landmark 1989 gallery count of The Met's Modern Art sections, fewer than <strong>5%</strong> of displayed artists were women, while <strong>85%</strong> of the nudes were female.</div>
        </div>
        <div class="then-now-col now-col">
            <div class="then-now-tag">NOW — <span>2026 OPEN ACCESS AUDIT</span></div>
            <div>Re-auditing all <strong>{len(df_audit):,}</strong> on-view 20th/21st-century works via Python &amp; The Met API shows women represent <strong>{pct_fem_works:.1f}%</strong> of attributed works (<strong>{pct_fem_artists:.1f}%</strong> of unique creators), while <strong>{pct_fem_nudes:.1f}%</strong> of nudes remain female.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# GALLERY SECTION (BELOW THE FOLD)
# ==========================================
st.markdown(
    '<div class="section-header">On-View Nude Artworks</div>',
    unsafe_allow_html=True,
)

col_filt1, col_filt2 = st.columns([1.2, 1.8])
with col_filt1:
    subject_filter = st.radio(
        "Filter Gallery by Subject:",
        ["All Nudes (115)", "Female Nude Subjects (89)", "Male Nude Subjects (29)"],
        horizontal=True,
    )

gallery_items = df_nudes.copy()
if subject_filter.startswith("Female Nude"):
    gallery_items = gallery_items[gallery_items["Is_Female_Nude"] == True]
elif subject_filter.startswith("Male Nude"):
    gallery_items = gallery_items[gallery_items["Is_Male_Nude"] == True]

gallery_items["has_photo"] = (
    gallery_items["primaryImageSmall"].fillna("").astype(str).str.startswith("http")
)
gallery_items = gallery_items.sort_values(
    by="has_photo", ascending=False
).reset_index(drop=True)

with col_filt2:
    with_img_count = int(gallery_items["has_photo"].sum())
    st.markdown(
        f"<div style='font-weight: 800; padding-top: 10px; color: #000;'>"
        f"Displaying {len(gallery_items)} works ({with_img_count} public-domain photos up top, "
        f"{len(gallery_items) - with_img_count} rights-restricted text cards below). "
        f"Note: 3 works depict both female and male nudes.</div>",
        unsafe_allow_html=True,
    )

# Render Gallery Cards
cards_html = ['<div class="gallery-grid">']

for _, item in gallery_items.iterrows():
    title_raw = str(item.get("Title", "Untitled"))
    title_esc = html.escape(title_raw)
    artist_esc = html.escape(str(item.get("Artist_Clean", "Unknown")))
    dept_esc = html.escape(str(item.get("Department", "Unknown")))
    gender_esc = html.escape(str(item.get("Gender Category", "Unknown")))
    img_url = str(item.get("primaryImageSmall", ""))
    has_photo = item.get("has_photo", False)

    begin_d = item.get("Object Begin Date", "")
    end_d = item.get("Object End Date", "")
    try:
        b_val = (
            int(float(begin_d))
            if pd.notna(begin_d) and str(begin_d).strip() != ""
            else None
        )
        e_val = (
            int(float(end_d))
            if pd.notna(end_d) and str(end_d).strip() != ""
            else None
        )
        if b_val and e_val:
            date_str = f"{b_val}" if b_val == e_val else f"{b_val}–{e_val}"
        elif e_val:
            date_str = f"{e_val}"
        elif b_val:
            date_str = f"{b_val}"
        else:
            date_str = "Date n/a"
    except (ValueError, TypeError):
        date_str = "Date n/a"

    if item["Is_Female_Nude"] and item["Is_Male_Nude"]:
        subject_class = "Female & Male Nudes"
    elif item["Is_Female_Nude"]:
        subject_class = "Female Nude"
    elif item["Is_Male_Nude"]:
        subject_class = "Male Nude"
    else:
        subject_class = "Unspecified Nude"

    subject_badge = (
        f'<span class="badge-subject-fem">{subject_class}</span>'
        if item["Is_Female_Nude"]
        else f"<span>{subject_class}</span>"
    )

    if has_photo:
        media_block = f'<img src="{img_url}" loading="lazy" alt="{title_esc}" />'
    else:
        media_block = f"""
        <div class="no-photo-card">
            <div>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div class="no-photo-badge">Rights Restricted</div>
                    <span style="font-size: 0.75rem; font-weight: 800; color: #FFE800;">{date_str}</span>
                </div>
                <div class="no-photo-title">{title_esc[:55]}{'...' if len(title_raw) > 55 else ''}</div>
            </div>
            <div class="no-photo-body">
                <div><strong>By:</strong> {artist_esc} ({gender_esc})</div>
                <div><strong>Subject:</strong> {subject_badge}</div>
            </div>
        </div>
        """

    cards_html.append(
        f"""
        <div class="artwork-container">
            {media_block}
            <div class="artwork-tooltip">
                <div style="font-size: 0.88rem; font-weight: 900; margin-bottom: 4px; color: #FFF;">{title_esc}</div>
                <div><strong>Date:</strong> {date_str}</div>
                <div><strong>Artist:</strong> {artist_esc} (<span class="badge-female">{gender_esc}</span>)</div>
                <div><strong>Subject:</strong> {subject_badge}</div>
                <div><strong>Department:</strong> {dept_esc}</div>
            </div>
        </div>
    """
    )

cards_html.append("</div>")
st.html("".join(cards_html))

# Methodology & Limitations Expander
with st.expander("Methodology, Data Pipeline & Analytical Limitations"):
    st.markdown(
        """
        **1. Data Ingestion & Cohort Definition (`ingestion.py`)**
        * **Source:** Streamed in 2,500-row chunks directly from The Met's Open Access `MetObjects.csv` (~480,000+ records) via Git LFS.
        * **On-View Filter:** Restricted to objects with an active `Gallery Number` at the time of extraction.
        * **Era Filter:** Filtered to 20th- and 21st-century works (`Object Begin Date >= 1900` or `Object End Date >= 1900`), yielding **2,888 on-view artworks**.

        **2. Creator Gender & Subject Classification**
        * **Artist Gender Schema:** The Met's Open Access dataset explicitly populates `Artist Gender` only for `"Female"` creators (including pipe-delimited slots such as `"|Female"` for collaborative works) and leaves male creators blank. Records matching `"unknown"`, `"anonymous"`, `"unidentified"`, `"workshop"`, or `"school of"` were separated into **Unknown / Unattributed (627 works)**; remaining attributed records (**2,261 works**) were classified as **Female (182)** or **Male (2,079)**.
        * **Nude Subject Detection:** Parsed curated Met subject `Tags` using word-boundary regular expressions (`\\bfemale nudes?\\b`, `\\bmale nudes?\\b`, `\\bnudes?\\b`), identifying **115 on-view nude artworks** (**89** depicting female nudes, **29** depicting male nudes, including **3** works tagged with both).

        **3. Image Retrieval & Limitations (`pull_images.py`)**
        * **Public Domain vs. Copyright:** Queried the Met Collection REST API (`/public/collection/v1/objects/{id}`) for all 115 nude works. Because 20th/21st-century works frequently remain under copyright, **54** returned open-access photography while **61** are rendered as metadata cards.
        * **Multi-Party Metadata Limitation:** Pipe-delimited attributions (e.g., `"Edgar Degas|A.-A. Hébrard et Cie"` or design studios/collectives where `Artist Gender` is unpopulated) default to `"Male"` under the Met's sparse gender schema rather than being parsed into individual vs. corporate entities.
        """
    )

# Footer
st.markdown(
    """
    <div class="poster-footer">
        <div>
            <strong>DATA SOURCE:</strong> <a href="https://github.com/metmuseum/openaccess" target="_blank">The Metropolitan Museum of Art Open Access CSV</a> &amp; <a href="https://metmuseum.github.io/" target="_blank">REST Collection API</a>
            &nbsp;|&nbsp;
            <strong>ILLUSTRATION &amp; CODE:</strong> Destiny Brewington (<a href="https://github.com/destinykb" target="_blank">GitHub</a>)
            &nbsp;|&nbsp;
            <strong>AESTHETIC INSPIRATION:</strong> Guerrilla Girls, <em>Do women have to be naked to get into the Met. Museum?</em> (1989)
        </div>
        <div class="footer-tagline">
            Destiny Brewington, Updated 2026
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)