from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "analysis_work"


st.set_page_config(
    page_title="Sephora Nickname Gap",
    page_icon="💄",
    layout="wide",
)

st.markdown(
    """
    <style>
        :root {color-scheme: dark;}
        html, body, .stApp, [data-testid="stAppViewContainer"] {
            background-color: #0e1117 !important;
            color: #fafafa !important;
        }
        #MainMenu {display: none !important;}
        .block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;}
        [data-testid="stMetric"] {
            background: var(--secondary-background-color);
            border: 1px solid color-mix(in srgb, var(--primary-color) 38%, transparent);
            border-radius: 14px;
            padding: 14px 16px;
            color: var(--text-color);
        }
        .finding {
            background: color-mix(
                in srgb,
                var(--secondary-background-color) 86%,
                var(--primary-color) 14%
            );
            border-left: 4px solid var(--primary-color);
            border-radius: 10px;
            padding: 0.7rem 1rem;
            margin: 0.4rem 0 1rem 0;
            font-size: 0.94rem;
            color: var(--text-color);
        }
        .project-subtitle {
            color: var(--text-color);
            margin-top: -0.75rem;
            margin-bottom: 1rem;
        }
        .small-note {
            color: color-mix(in srgb, var(--text-color) 76%, transparent);
            font-size: 0.9rem;
        }
        .stTabs [data-baseweb="tab-highlight"],
        .stTabs [role="tablist"] [data-baseweb="tab-highlight"] {
            background: #ec4899 !important;
            background-color: #ec4899 !important;
        }
        .stTabs [role="tab"][aria-selected="true"],
        .stTabs [role="tab"][aria-selected="true"] *,
        .stTabs button[aria-selected="true"],
        .stTabs button[aria-selected="true"] * {
            color: #ec4899 !important;
        }
        .stTabs [role="tab"][aria-selected="true"] {
            border-bottom: 3px solid #ec4899 !important;
            box-shadow: inset 0 -3px 0 #ec4899 !important;
        }
        [data-testid="stMultiSelect"] [data-tag],
        .stMultiSelect [data-tag] {
            background: #ec4899 !important;
            background-color: #ec4899 !important;
            color: #ffffff !important;
        }
        [data-testid="stMultiSelect"] [data-tag] span,
        [data-testid="stMultiSelect"] [data-tag] button,
        [data-testid="stMultiSelect"] [data-tag] svg {
            color: #ffffff !important;
            fill: #ffffff !important;
        }
        .market-takeaway {
            color: #ec4899;
            background: color-mix(
                in srgb,
                var(--secondary-background-color) 86%,
                #ec4899 14%
            );
            border: 1px solid color-mix(in srgb, #ec4899 55%, transparent);
            border-left: 4px solid #ec4899;
            border-radius: 8px;
            padding: 0.85rem 1rem;
            margin-top: 1rem;
            font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    products = pd.read_csv(DATA_DIR / "searchability_gap_product_results.csv")
    keywords = pd.read_csv(DATA_DIR / "searchability_gap_keyword_results.csv")
    variants = pd.read_csv(DATA_DIR / "searchability_gap_variant_summary.csv")
    return products, keywords, variants


products, keywords, variants = load_data()
chart_text_color = "#ffffff"
chart_grid_color = "#6b7280"
chart_background_color = "#111827"
recovered = products[products["recovery_status"].eq("Estimate recovered")].copy()
nickname_recovery_rate = variants.loc[
    variants["variant_type"].eq("Nickname"), "search_recovery_rate"
].iloc[0]
measurable_alternate_searches = int(variants["searches_with_estimate"].sum())
nickname_searches_with_estimate = int(
    variants.loc[
        variants["variant_type"].eq("Nickname"), "searches_with_estimate"
    ].iloc[0]
)
nickname_share_of_measurable = (
    nickname_searches_with_estimate / measurable_alternate_searches
)
recovered_loves = int(recovered["loves_count"].sum())
recovered_brand_count = recovered["brand_name"].nunique()
top_search_midpoint = recovered["search_midpoint"].max()

st.title("The Sephora Nickname Gap")
st.markdown(
    '<p class="project-subtitle">How customer wording affects measured product search interest</p>',
    unsafe_allow_html=True,
)

metric_1, metric_2, metric_3, metric_4 = st.columns(4)
metric_1.metric(
    "Nickname share",
    "33/34",
    help=(
        "Of the 34 searches that returned a measurable estimate, 33 were nicknames, "
        "1 used consumer language, and 0 used official product names."
    ),
)
metric_2.metric(
    "Total Product Likes",
    f"{recovered_loves / 1_000_000:.1f}M",
    help="Combined Sephora Loves for the products whose demand became measurable.",
)
metric_3.metric(
    "Brands Represented",
    f"{recovered_brand_count:,}",
    help="Distinct brands represented among the recovered products.",
)
metric_4.metric(
    "Product Searches",
    f"{top_search_midpoint / 1_000:.1f}K",
    help="Midpoint of TikTok's largest estimated monthly search range in this test.",
)

st.markdown(
    f"""
    <div class="finding">
      <strong>🔎 Main finding:</strong> Searching by nickname raises measurable product discoverability up to
      <strong>{nickname_recovery_rate:.1%}</strong>.
    </div>
    """,
    unsafe_allow_html=True,
)

explore_tab, meaning_tab, method_tab, cases_tab = st.tabs(
    ["📊 Explore", "💡 Why it matters", "🧪 Method", "🔎 Product Explorer"]
)

with explore_tab:
    st.subheader("Which product wording worked?")
    st.markdown("**Product wording**")
    wording_results = pd.concat(
        [
            pd.DataFrame(
                {
                    "variant_type": ["Official product name"],
                    "search_recovery_rate": [0.0],
                    "products_recovered": [0],
                }
            ),
            variants.loc[
                ~variants["variant_type"].eq("Abbreviated"),
                ["variant_type", "search_recovery_rate", "products_recovered"],
            ],
        ],
        ignore_index=True,
    )
    wording_results["rate_label"] = wording_results["search_recovery_rate"].map(
        lambda value: f"{value:.1%}"
    )
    wording_bars = (
        alt.Chart(wording_results)
        .mark_bar(color="#ec4899", cornerRadiusEnd=5, size=34)
        .encode(
            x=alt.X(
                "search_recovery_rate:Q",
                title="Share of 204 products with a measurable TikTok estimate",
                axis=alt.Axis(
                    format=".0%",
                    grid=True,
                    labelFontSize=14,
                    labelFontWeight="bold",
                    labelPadding=8,
                    labelColor=chart_text_color,
                    titleFontSize=15,
                    titleFontWeight="bold",
                    titlePadding=16,
                    titleColor=chart_text_color,
                    gridColor=chart_grid_color,
                    domainColor=chart_grid_color,
                    tickColor=chart_grid_color,
                ),
                scale=alt.Scale(domain=[0, 0.2]),
            ),
            y=alt.Y(
                "variant_type:N",
                title=None,
                sort="-x",
                axis=alt.Axis(
                    labelLimit=260,
                    labelFontSize=14,
                    labelFontWeight="bold",
                    labelPadding=10,
                    labelColor=chart_text_color,
                    domainColor=chart_grid_color,
                    tickColor=chart_grid_color,
                ),
            ),
            tooltip=[
                alt.Tooltip("variant_type:N", title="Wording"),
                alt.Tooltip("products_recovered:Q", title="Products recovered", format=","),
                alt.Tooltip("search_recovery_rate:Q", title="Recovery rate", format=".1%"),
            ],
        )
    )
    wording_labels = (
        alt.Chart(wording_results)
        .mark_text(
            align="left",
            baseline="middle",
            dx=7,
            fontSize=14,
            fontWeight="bold",
            color=chart_text_color,
        )
        .encode(
            x="search_recovery_rate:Q",
            y=alt.Y("variant_type:N", sort="-x"),
            text="rate_label:N",
        )
    )
    wording_chart = (
        (wording_bars + wording_labels)
        .properties(
            height=260,
            background=chart_background_color,
            padding={"left": 16, "right": 16, "top": 16, "bottom": 16},
        )
        .configure_axis(
            labelColor=chart_text_color,
            titleColor=chart_text_color,
            gridColor=chart_grid_color,
            domainColor=chart_grid_color,
            tickColor=chart_grid_color,
        )
        .configure_view(strokeOpacity=0)
    )
    st.altair_chart(wording_chart, width="stretch", theme=None)
    st.caption(
        "Nickname searches recovered 33 products while consumer language searches recovered "
        "only 1 and official product names recovered 0."
    )

    st.subheader("Largest recovered search estimates")
    top_search = recovered.nlargest(10, "search_midpoint").assign(
        label=lambda frame: frame["brand_name"] + " — " + frame["best_keyword"],
        search_label=lambda frame: frame["search_midpoint"].map(
            lambda value: f"{value / 1_000:.1f}K"
        ),
    )
    st.markdown("**Brand, product, and successful search wording**")
    search_bars = (
        alt.Chart(top_search)
        .mark_bar(color="#ec4899", cornerRadiusEnd=5, size=25)
        .encode(
            x=alt.X(
                "search_midpoint:Q",
                title="Estimated monthly searches (range midpoint)",
                axis=alt.Axis(
                    format="~s",
                    grid=True,
                    labelFontSize=14,
                    labelFontWeight="bold",
                    labelPadding=8,
                    labelColor=chart_text_color,
                    titleFontSize=15,
                    titleFontWeight="bold",
                    titlePadding=16,
                    titleColor=chart_text_color,
                    gridColor=chart_grid_color,
                    domainColor=chart_grid_color,
                    tickColor=chart_grid_color,
                ),
            ),
            y=alt.Y(
                "label:N",
                title=None,
                sort="-x",
                axis=alt.Axis(
                    labelLimit=500,
                    labelFontSize=13,
                    labelFontWeight="bold",
                    labelPadding=12,
                    labelColor=chart_text_color,
                    domainColor=chart_grid_color,
                    tickColor=chart_grid_color,
                ),
            ),
            tooltip=[
                alt.Tooltip("brand_name:N", title="Brand"),
                alt.Tooltip("product_name:N", title="Official product name"),
                alt.Tooltip("best_keyword:N", title="Successful wording"),
                alt.Tooltip("search_midpoint:Q", title="Monthly search midpoint", format=","),
            ],
        )
    )
    search_labels = (
        alt.Chart(top_search)
        .mark_text(
            align="left",
            baseline="middle",
            dx=7,
            fontSize=13,
            fontWeight="bold",
            color=chart_text_color,
        )
        .encode(
            x="search_midpoint:Q",
            y=alt.Y("label:N", sort="-x"),
            text="search_label:N",
        )
    )
    search_chart = (
        (search_bars + search_labels)
        .properties(
            height=440,
            background=chart_background_color,
            padding={"left": 16, "right": 16, "top": 16, "bottom": 16},
        )
        .configure_axis(
            labelColor=chart_text_color,
            titleColor=chart_text_color,
            gridColor=chart_grid_color,
            domainColor=chart_grid_color,
            tickColor=chart_grid_color,
        )
        .configure_view(strokeOpacity=0)
    )
    st.altair_chart(search_chart, width="stretch", theme=None)
    st.caption(
        "Values are based on the midpoint of TikTok's estimated monthly search range."
    )

with meaning_tab:
    st.subheader("What Does the Nickname Effect Mean?")
    st.markdown(
        """
        A product can be famous while its formal catalog name is almost invisible in keyword data.

        **Example:** **Rare Beauty Soft Pinch Liquid Blush** returned no estimate under the longer
        product wording, while **“rare beauty blush”** returned **10K–25K monthly searches**.
        """
    )
    st.write(
        "This means that discoverability lives in a translation layer between official product listings "
        "and the language customers use."
    )

    st.markdown(
        """
        **Where this can be used:**

        - Detect emerging product and category demand that formal-name monitoring may miss.
        - Analyze recurring nickname terms across brands and categories to identify the product
          formats, benefits, and features shaping consumer interest.
        - Compare formal-name and consumer-language visibility to estimate how much product
          attention catalog-based tracking leaves unmeasured.
        - Include consumer wording in competitor tracking and trend reports so market analysis
          reflects the language shoppers actually use.
        - Compare online search momentum with Sephora product likes/a company's most “popular”
          products to distinguish established popularity from products gaining attention now.
        """
    )

    st.markdown(
        """
        <div class="market-takeaway">
          Understanding the nickname gap is important to market analysis because consumer wording
          can reveal demand and emerging trends that official product names miss.
        </div>
        """,
        unsafe_allow_html=True,
    )

with method_tab:
    st.subheader("Analysis Method")
    st.markdown(
        """
        1. Start with **204 high-Loves Sephora products** that earlier had no consumer search estimates.
        2. Create three searches per product: an abbreviation, a likely consumer nickname, and a
           consumer-language phrase ending in “review.”
        3. Upload **612 total unique phrases** to describe the products into TikTok Keyword Planner.
           After removing duplicate names, look for total consumer searches for each possible product name.
        4. Use **data-matching** to connect TikTok's export to all **612 product-to-phrase mappings**,
           then **fact-check** the results to confirm every tested record is accounted for.
        5. Compare official-name and nickname searches to identify products that receive a measurable
           search estimate under a nickname even when their official product name receives none.
        6. Compare the estimated number of monthly searches for each nickname with the corresponding
           official product name to measure the difference in product discoverability.
        7. Use **data analysis** to examine the combined results, understand how consumer language
           shapes product attention, and identify what nickname search patterns reveal about emerging
           consumer and market trends.
        """
    )

    st.markdown(
        """
        <div class="market-takeaway">
          <strong>No missing records:</strong> all 612 mappings joined exactly to TikTok's export.
        </div>
        """,
        unsafe_allow_html=True,
    )

with cases_tab:
    st.subheader("Product Explorer")
    st.write(
        "Search and filter the 204 product cases to compare official product names with the "
        "consumer wording that produced measurable TikTok search estimates."
    )

    category_options = sorted(products["primary_category"].dropna().unique())
    brand_options = sorted(products["brand_name"].dropna().unique())
    status_options = ["Estimate recovered", "Still no estimate"]

    filter_left, filter_middle, filter_right = st.columns(3)
    with filter_left:
        product_search = st.text_input(
            "Search a product, brand, or nickname",
            placeholder="Try: blush, Tatcha, lip stain",
            key="product_explorer_search",
        )
    with filter_middle:
        selected_categories = st.multiselect(
            "Category",
            category_options,
            key="product_explorer_categories",
        )
    with filter_right:
        selected_brands = st.multiselect(
            "Brand",
            brand_options,
            key="product_explorer_brands",
        )

    selected_statuses = st.multiselect(
        "TikTok search result",
        status_options,
        default=status_options,
        key="product_explorer_statuses",
    )

    filtered = products.copy()
    if product_search:
        needle = product_search.casefold()
        searchable = (
            filtered["brand_name"].fillna("")
            + " "
            + filtered["product_name"].fillna("")
            + " "
            + filtered["best_keyword"].fillna("")
        ).str.casefold()
        filtered = filtered[searchable.str.contains(needle, regex=False)]
    if selected_categories:
        filtered = filtered[filtered["primary_category"].isin(selected_categories)]
    if selected_brands:
        filtered = filtered[filtered["brand_name"].isin(selected_brands)]
    if selected_statuses:
        filtered = filtered[filtered["recovery_status"].isin(selected_statuses)]
    else:
        filtered = filtered.iloc[0:0]

    recovered_in_view = int(filtered["recovery_status"].eq("Estimate recovered").sum())
    st.markdown(
        f"**{len(filtered):,} cases shown** · **{recovered_in_view:,}** with a measurable estimate"
    )

    display = filtered[
        [
            "brand_name",
            "product_name",
            "primary_category",
            "loves_count",
            "recovery_status",
            "best_keyword",
            "avg_monthly_searches_range",
            "three_month_change",
            "yoy_change",
        ]
    ].rename(
        columns={
            "brand_name": "Brand",
            "product_name": "Official product name",
            "primary_category": "Category",
            "loves_count": "Product likes",
            "recovery_status": "Search result",
            "best_keyword": "Successful consumer wording",
            "avg_monthly_searches_range": "Estimated monthly searches",
            "three_month_change": "3-month change",
            "yoy_change": "YoY change",
        }
    )
    st.dataframe(
        display,
        hide_index=True,
        width="stretch",
        height=520,
        column_config={
            "Product likes": st.column_config.NumberColumn(format="localized"),
            "3-month change": st.column_config.NumberColumn(format="percent"),
            "YoY change": st.column_config.NumberColumn(format="percent"),
        },
    )

st.divider()
st.caption("The Sephora Nickname Gap — Alina Avkshtol")
st.markdown(
    "**Source code:** [View this project on GitHub](https://github.com/AlinaAvk/Support-Index-)"
)

