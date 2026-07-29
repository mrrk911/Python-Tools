import streamlit as st
import pandas as pd
import psycopg2
from datetime import date, timedelta
import math

st.set_page_config(page_title="DDL Dashboard", layout="wide")



# ✅ Pagination logic
def get_pages(current, total):
    if total <= 3:
        return ["<"] + [str(i) for i in range(1, total+1)] + [">"]
    return ["<", "1", "2", "...", str(total), ">"]

# ✅ dynamic right column width
def get_right_col_width(total_pages):
    if total_pages == 1:
        return 0.78
    elif total_pages == 2:
        return 1.1
    elif total_pages == 3:
        return 1.4
    else:
        return 1.8

# ✅ FIXED CSS
st.markdown("""
<style>

/* ✅ Fix title cut */
.block-container {
    padding-top: 1.5rem !important;
}

/* ✅ KPI cards */
.kpi-card {
    padding:16px;
    border-radius:12px;
    border:1px solid #374151;
    background-color:#111827;
    display:flex;
    align-items:center;
    gap:15px;
    height:90px;
}

.kpi-title {
    color:#9ca3af;
    font-size:12px;
}

.kpi-value {
    font-size:26px;
    font-weight:bold;
}

/* ✅ Buttons */
button {
    padding:6px 10px !important;
    min-height:34px !important;
    border-radius:8px !important;
    font-size:13px !important;
}

/* ✅ Sidebar logout center */
.logout-btn {
    display:flex;
    justify-content:center;
}

footer {visibility: hidden;}

/* =======================================
   SIDEBAR BUTTONS
=======================================*/

div.stButton > button{
    width:100%;
    height:48px;
    border-radius:12px;
    font-size:17px;
    font-weight:600;
    transition:all .25s ease;
}

</style>
""", unsafe_allow_html=True)

# DB
def get_connection():
    return psycopg2.connect(
        host="10.10.2.32",
        port=5432,
        database="EasyProctoring_live_SAAS_V1",
        user="balaji",
        password="Balaji@123#"
    )

# SESSION
for k in ["logged_in","data_loaded","obj_page","hist_page"]:
    if k not in st.session_state:
        st.session_state[k] = 1 if "page" in k else False

def login():
    st.markdown(
        """
        <style>
        .login-container {
            width: 30%;
            margin: auto;
            margin-top: 10%;
            padding: 30px;
            border-radius: 10px;
            border: 1px solid #D0D0D0;
            background-color: #FAFAFA;
            box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        .login-title {
            font-size: 28px;
            font-weight: 600;
            color: #2E86C1;
            margin-bottom: 20px;
        }
        .stTextInput > div > div > input {
            width: 100% !important;
        }
        /* Login button */
        div[data-testid="stFormSubmitButton"] > button {
            width: 140px !important;
            height: 42px !important;
            background: #2E86C1 !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            font-size: 16px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease;
        }
        
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: #1F618D !important;
            color: white !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # st.markdown("<div class='login-container'>", unsafe_allow_html=True)

    # Centered 25% width inputs
    col1, col2, col3 = st.columns([1, 2, 1])  # Middle column is wider

    with col2:
        st.markdown("<div class='login-title'>🔐 Login</div>", unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            # Center the button
            c1, c2, c3 = st.columns([2, 1, 2])

            with c2:
                submitted = st.form_submit_button("Login")

            # Login validation
            if submitted:
                if username == "ram01" and password == "P@ssw0rd":
                    st.session_state["logged_in"] = True
                    st.rerun()
                else:
                    st.error("Invalid username or password")

    st.markdown("</div>", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    login()
    st.stop()

# FETCH
def fetch(start, end, types, schema):
    conn = get_connection()

    q1 = """
        SELECT * FROM ddl_objects_last_modified
        WHERE last_modified >= %s
            AND last_modified < %s + interval '1 day'
            AND object_type = ANY(%s)
        ORDER BY last_modified DESC
    """
    p1 = [start, end, types]

    if schema != "All":
        q1 += " AND schema_name = %s"
        p1.append(schema)

    q2 = """
        SELECT object_type, schema_name, object_name, event_time, command_tag, username, client_ip
        FROM ddl_audit_log
        WHERE event_time >= %s
            AND event_time < %s + interval '1 day'
        ORDER BY event_time DESC
    """
    p2 = [start, end]

    if schema != "All":
        q2 += " AND schema_name = %s"
        p2.append(schema)

    return pd.read_sql(q1, conn, params=p1), pd.read_sql(q2, conn, params=p2)


@st.cache_data
def get_schemas():
    conn = get_connection()
    df = pd.read_sql("""SELECT schema_name 
                            FROM information_schema.schemata 
                            WHERE schema_name NOT IN ('pg_catalog', 'information_schema')
                              AND schema_name NOT LIKE 'pg_toast%'
                              AND schema_name NOT LIKE 'pg_temp%'
                            ORDER BY schema_name""", conn)
    conn.close()
    return ["All"] + df["schema_name"].tolist()

# ✅ SIDEBAR
with st.sidebar:
    st.header("⚙️ Filters")

    start = st.date_input("From", key="start_date")
    end = st.date_input("To", key="end_date")

    types = st.multiselect(
        "Object Type",
        ["table", "type", "view", "function", "procedure"],
        default=["table", "type", "view", "function", "procedure"],
        key="obj_types"
    )

    schema = st.selectbox(
        "Schema",
        get_schemas(),
        key="schema_filter"
    )

    c1, c2 = st.columns(2)
    with c1:
        load = st.button("🔍 Search", use_container_width=True)
    with c2:
        reset = st.button("♻️ Reset", use_container_width=True)

    st.markdown("---")

    # ✅ logout centered same width
    if st.button("🚪 Logout", use_container_width=True):

        st.session_state.clear()
        st.rerun()

if "reset_filters" not in st.session_state:
    st.session_state.reset_filters = False

if reset:

    for key in [
        "start_date",
        "end_date",
        "obj_types",
        "schema_filter",
        "df1",
        "df2"
    ]:
        if key in st.session_state:
            del st.session_state[key]

    st.session_state.obj_page = 1
    st.session_state.hist_page = 1

    st.rerun()


# Load automatically on first login or when Search is clicked
if load or "df1" not in st.session_state:

    d1, d2 = fetch(start, end, types, schema)

    st.session_state.df1 = d1
    st.session_state.df2 = d2
    st.session_state.obj_page = 1
    st.session_state.hist_page = 1


# MAIN
st.title("🗄️ Database Object Audit & Monitoring")

if ("df1" in st.session_state):
    df_obj = st.session_state.df1
    df_hist = st.session_state.df2

    # ✅ KPI CARDS DESIGN RESTORED
    cnt = df_obj["object_type"].value_counts().to_dict()
    c1,c2,c3,c4,c5 = st.columns(5)


    def card(title, val, color, icon):
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}33, {color}11);
            border: 1px solid {color};
            padding: 15px;
            border-radius: 12px;
            display: flex;
            gap: 12px;
            align-items: center;
            height: 90px;
            box-shadow: 0 4px 12px {color}22;
        ">
            <div style="font-size: 22px">{icon}</div>
            <div>
                <div style="color: #9ca3af; font-size: 16px">{title}</div>
                <div style="font-size: 26px; font-weight: bold">{val}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


    with c1: card("Tables", cnt.get("table", 0), "#3b82f6", "📊")
    with c2: card("UDTs", cnt.get("type", 0), "#f33bf6", "🧩")
    with c3: card("Functions", cnt.get("function", 0), "#22c55e", "ƒx")
    with c4: card("Procedures", cnt.get("procedure", 0), "#a855f7", "⚙️")
    with c5: card("Total", len(df_obj), "#f59e0b", "🧮")

    st.divider()

    # OBJECT TABLE
    title_col, search_col = st.columns([7, 2])

    with title_col:
        st.subheader("🗃️ Objects Last Modified")

    with search_col:
        obj_search = st.text_input(
            "",
            placeholder="🔍 Search...",
            key="obj_search",
            label_visibility="collapsed"
        )


    if obj_search:
        s = obj_search.lower()
        df_obj = df_obj[
            df_obj["object_type"].astype(str).str.lower().str.contains(s, na=False) |
            df_obj["schema_name"].astype(str).str.lower().str.contains(s, na=False) |
            df_obj["object_name"].astype(str).str.lower().str.contains(s, na=False) |
            df_obj["last_modified"].astype(str).str.lower().str.contains(s, na=False) |
            df_obj["last_command"].astype(str).str.lower().str.contains(s, na=False) |
            df_obj["username"].astype(str).str.lower().str.contains(s, na=False)
        ]

    size = 25
    page = st.session_state.obj_page
    total = len(df_obj)
    total_pages = max(1, math.ceil(total/size))

    start_i = (page-1)*size
    end_i = start_i+size

    page_df = df_obj.iloc[start_i:end_i].copy()
    page_df.reset_index(drop=True, inplace=True)
    page_df.index += start_i + 1  # ✅ starts from global position

    st.data_editor(page_df, use_container_width=True)


    row_l, row_r = st.columns([6, get_right_col_width(total_pages)])

    with row_l:
        st.caption(f"Total rows {total} ({start_i+1}-{min(end_i,total)})")

    with row_r:
        pages = get_pages(page,total_pages)
        cols = st.columns(len(pages))

        for i,p in enumerate(pages):
            with cols[i]:
                if p == "...":
                    st.write("...")
                elif p == "<":
                    if st.button("<", key="o_prev") and page>1:
                        st.session_state.obj_page -= 1; st.rerun()
                elif p == ">":
                    if st.button(">", key="o_next") and page<total_pages:
                        st.session_state.obj_page += 1; st.rerun()
                else:
                    if st.button(p, key=f"o_{p}"):
                        st.session_state.obj_page = int(p); st.rerun()

    # HISTORY TABLE
    # title_col2, search_col2 = st.columns([7, 2])
    #
    # with title_col2:
    #     st.subheader("🧾 Audit History")
    #
    # with search_col2:
    #     hist_search = st.text_input(
    #         "",
    #         placeholder="🔍 Search...",
    #         key="hist_search",
    #         label_visibility="collapsed"
    #     )
    #
    #
    # if hist_search:
    #     s = hist_search.lower()
    #     df_hist = df_hist[
    #         df_hist["event_time"].astype(str).str.lower().str.contains(s, na=False) |
    #         df_hist["username"].astype(str).str.lower().str.contains(s, na=False) |
    #         df_hist["command_tag"].astype(str).str.lower().str.contains(s, na=False) |
    #         df_hist["object_type"].astype(str).str.lower().str.contains(s, na=False) |
    #         df_hist["schema_name"].astype(str).str.lower().str.contains(s, na=False) |
    #         df_hist["object_name"].astype(str).str.lower().str.contains(s, na=False)
    #     ]
    #
    # page2 = st.session_state.hist_page
    # total2 = len(df_hist)
    # total_pages2 = max(1, math.ceil(total2/size))
    #
    # s2 = (page2-1)*size
    # e2 = s2+size
    #
    # hist_df = df_hist.iloc[s2:e2].copy()
    # hist_df.reset_index(drop=True, inplace=True)
    # hist_df.index += s2 + 1  # ✅ continues numbering
    #
    # st.data_editor(hist_df, use_container_width=True)
    #
    # row_l2, row_r2 = st.columns([6, get_right_col_width(total_pages2)])
    #
    # with row_l2:
    #     st.caption(f"Total rows {total2} ({s2+1}-{min(e2,total2)})")
    #
    # with row_r2:
    #     pages2 = get_pages(page2,total_pages2)
    #     cols2 = st.columns(len(pages2))
    #
    #     for i,p in enumerate(pages2):
    #         with cols2[i]:
    #             if p == "...":
    #                 st.write("...")
    #             elif p == "<":
    #                 if st.button("<", key="h_prev") and page2>1:
    #                     st.session_state.hist_page -= 1; st.rerun()
    #             elif p == ">":
    #                 if st.button(">", key="h_next") and page2<total_pages2:
    #                     st.session_state.hist_page += 1; st.rerun()
    #             else:
    #                 if st.button(p, key=f"h_{p}"):
    #                     st.session_state.hist_page = int(p); st.rerun()

