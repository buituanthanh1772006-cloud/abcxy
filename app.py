import sqlite3
import time
import streamlit as st

st.set_page_config(page_title="個人單字與學習筆記智慧查詢系統", layout="wide")

st.markdown("""
<style>
.stApp {
    background-color: #FAF6EE;
}
.hero-banner {
    background: linear-gradient(90deg, #2F5D50 0%, #5B7B47 100%);
    color: #FFFFFF;
    padding: 24px 28px;
    border-radius: 12px;
    margin-bottom: 18px;
}
.hero-banner h1 {
    color: #FFFFFF;
    margin: 0 0 6px 0;
    font-size: 28px;
}
.hero-banner p {
    color: #E8F0EC;
    margin: 0;
    font-size: 14px;
}
.note-card {
    background: #FFFFFF;
    border-radius: 10px;
    border: 1px solid #E5DEC9;
    border-top: 6px solid #2F5D50;
    padding: 14px;
    margin-bottom: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}
.reason-box {
    background: #F6F3EA;
    border-left: 3px solid #D97706;
    padding: 6px 10px;
    font-size: 13px;
    margin-top: 8px;
    border-radius: 4px;
}
</style>
""", unsafe_allow_html=True)

NOTES_DATA = [
    (1, "演算法導論", "演算法", "探討排序、搜尋與演算法設計策略，並分析時間複雜度。", 95, "必修／高頻"),
    (2, "英文閱讀與寫作", "語言", "強化學術單字辨識、段落結構與英文寫作表達。", 82, "基礎核心"),
    (3, "微積分習題詳解", "數學", "針對極限、微分與積分重點題型進行練習與解析。", 85, "基礎核心"),
    (4, "Python 程式設計入門", "資訊", "涵蓋變數、迴圈、函式與資料結構基礎實作。", 90, "實作重點"),
    (5, "C 語言程式設計", "資訊", "熟悉指標、記憶體配置與結構化程式邏輯。", 88, "實作重點"),
    (6, "反向索引 Inverted Index", "檔案結構", "將詞彙映射到文件編號清單，加快關鍵字檢索。", 92, "第14章重點"),
    (7, "雜湊表與碰撞處置", "檔案結構", "透過雜湊函數定位，並比較開放定址與鏈結串列。", 86, "第14章重點"),
    (8, "關聯式資料庫與 SQL", "資料庫", "使用資料表、主外鍵與 SELECT / WHERE / GROUP BY 查詢。", 91, "第15章重點"),
    (9, "資料探勘 Data Mining", "資料庫", "從資料中找出規律與高頻趨勢，如熱門詞彙統計。", 84, "第15章重點"),
    (10, "軟體代理 Software Agent", "人工智慧", "透過感知、思考與行動循環，在搜尋空間中決策與推薦。", 93, "第20章重點"),
]

LOGS_DATA = ["演算法", "SQL", "索引", "演算法", "AI", "SQL", "索引", "二分搜尋"]

CATEGORY_COLORS = {
    "演算法": "#24476E",
    "語言": "#5B2C6F",
    "數學": "#8A6218",
    "資訊": "#2B5B6C",
    "檔案結構": "#2F5D50",
    "資料庫": "#6E4726",
    "人工智慧": "#3D348B",
}


@st.cache_resource
def setup_system():
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    c = conn.cursor()
    c.execute("CREATE TABLE notes (id INT, title TEXT, category TEXT, summary TEXT, importance INT, tag TEXT)")
    c.executemany("INSERT INTO notes VALUES (?, ?, ?, ?, ?, ?)", NOTES_DATA)
    c.execute("CREATE TABLE search_logs (keyword TEXT)")
    c.executemany("INSERT INTO search_logs VALUES (?)", [(k,) for k in LOGS_DATA])
    conn.commit()

    # Ch.14: Inverted Index in memory
    inv_index = {}
    for nid, title, cat, summary, imp, tag in NOTES_DATA:
        text = f"{title} {cat} {summary} {tag}".lower()
        for ch in set(text):
            if ch.strip():
                inv_index.setdefault(ch, []).append(nid)
        for word in set(text.replace("，", " ").replace("、", " ").replace("。", " ").split()):
            inv_index.setdefault(word, []).append(nid)

    for k in inv_index:
        inv_index[k] = sorted(list(set(inv_index[k])))

    return conn, inv_index


conn, inv_index = setup_system()
c = conn.cursor()


def render_note_card(note, extra_badge="", reason_text=""):
    nid, title, cat, summary, imp, tag = note
    color = CATEGORY_COLORS.get(cat, "#2F5D50")
    reason_html = f'<div class="reason-box">💡 {reason_text}</div>' if reason_text else ""
    st.markdown(f"""
    <div class="note-card" style="border-top-color:{color};">
        <div style="font-size:12px; color:#666;">{cat} · {tag} {extra_badge}</div>
        <div style="font-size:18px; font-weight:bold; color:#1E293B; margin:4px 0;">{title}</div>
        <div style="font-size:13px; color:#475569; margin-bottom:8px;">{summary}</div>
        <div style="font-size:14px; font-weight:bold; color:{color};">重要度：{imp} 分</div>
        {reason_html}
    </div>
    """, unsafe_allow_html=True)


st.markdown("""
<div class="hero-banner">
    <h1>單字與筆記智慧查詢站</h1>
    <p>整合第 8、9、14、15、20 章｜關鍵字索引、SQL 查詢與資料探勘、二分搜尋與 Big-O、軟體代理推薦</p>
</div>
""", unsafe_allow_html=True)

avg_imp = int(c.execute("SELECT AVG(importance) FROM notes").fetchone()[0])
cat_cnt = c.execute("SELECT COUNT(DISTINCT category) FROM notes").fetchone()[0]
log_cnt = c.execute("SELECT COUNT(*) FROM search_logs").fetchone()[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("收錄筆記數", f"{len(NOTES_DATA)} 筆")
k2.metric("涵蓋科目數", f"{cat_cnt} 類")
k3.metric("平均重要度", f"{avg_imp} 分")
k4.metric("累計查詢紀錄", f"{log_cnt} 次")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "✨ 為你推薦 (Ch.20 Agent)",
    "🔍 關鍵字搜尋 (Ch.14 索引)",
    "🗄️ SQL 篩選與統計 (Ch.15 資料庫)",
    "📈 二分搜尋與效率實驗 (Ch.8-9 演算法)"
])

with tab1:
    left, right = st.columns([1, 2])
    with left:
        focus_topic = st.selectbox("選擇想加強的方向：", ["全部方向", "速度與演算法", "資料儲存與探勘", "智慧與代理"])
        min_score = st.slider("最低重要度門檻", 70, 95, 85)

    rules_map = {
        "速度與演算法": ["演算法", "二分", "時間", "排序", "效率"],
        "資料儲存與探勘": ["資料庫", "sql", "探勘", "索引", "雜湊"],
        "智慧與代理": ["代理", "搜尋", "感知", "智慧", "索引"],
        "全部方向": ["演算法", "資料庫", "索引", "代理", "程式"],
    }
    keywords = rules_map[focus_topic]

    scored = []
    for n in NOTES_DATA:
        if n[4] >= min_score:
            text = f"{n[1]} {n[3]}".lower()
            hits = sum(1 for kw in keywords if kw.lower() in text)
            if focus_topic == "全部方向" or hits > 0:
                total_pts = round(n[4] * 0.1 + hits * 1.5, 2)
                reason = f"符合「{focus_topic}」相關詞彙（命中 {hits} 項）且重要度 {n[4]} 分"
                scored.append((total_pts, n, reason))
    scored.sort(key=lambda x: x[0], reverse=True)

    with right:
        with st.expander("① 感知（Perceive）：讀取學習方向與門檻條件", expanded=False):
            st.write(f"目前方向：**{focus_topic}**，重要度門檻：**≥ {min_score} 分**。")
        with st.expander("② 思考（Reason）：知識表述規則與搜尋空間縮減", expanded=False):
            st.write(f"擴展詞彙：`{', '.join(keywords)}`")
            st.write(f"初始搜尋空間：{len(NOTES_DATA)} 筆 $\\rightarrow$ 篩選後候選：{len(scored)} 筆。")
        with st.expander("③ 資料探勘（Data Mining）：熱門查詢詞彙統計", expanded=True):
            top_rows = c.execute("SELECT keyword, COUNT(*) FROM search_logs GROUP BY keyword ORDER BY COUNT(*) DESC").fetchall()
            st.write("高頻查詢詞彙：" + "、".join([f"**{kw}** ({cnt}次)" for kw, cnt in top_rows]))

    st.subheader("為你推薦的筆記")
    if scored:
        cols = st.columns(3)
        for idx, (pts, n, rsn) in enumerate(scored[:6]):
            with cols[idx % 3]:
                render_note_card(n, extra_badge=f"· 推薦分 {pts}", reason_text=rsn)
    else:
        st.info("目前沒有符合條件的筆記，請調低重要度門檻。")

with tab2:
    q = st.text_input("輸入單字或關鍵字（例如：演算法、索引、SQL、Python）", value="索引")
    if q:
        q_clean = q.strip().lower()
        matched_ids = set()
        for token, ids in inv_index.items():
            if q_clean in token:
                matched_ids.update(ids)
        found_notes = [n for n in NOTES_DATA if n[0] in matched_ids]

        with st.expander("查看反向索引查詢過程（第 14 章）", expanded=True):
            st.write(f"查詢詞彙：`{q}` $\\rightarrow$ 對應筆記編號：`{sorted(list(matched_ids))}`")

        st.write(f"找到 **{len(found_notes)}** 筆符合筆記：")
        if found_notes:
            cols = st.columns(3)
            for idx, n in enumerate(found_notes):
                with cols[idx % 3]:
                    render_note_card(n)

with tab3:
    cats = ["全部"] + [r[0] for r in c.execute("SELECT DISTINCT category FROM notes").fetchall()]
    sel_cat = st.selectbox("選擇科目類別：", cats)
    if sel_cat == "全部":
        sql_str = "SELECT * FROM notes ORDER BY importance DESC;"
        rows = c.execute(sql_str).fetchall()
    else:
        sql_str = f"SELECT * FROM notes WHERE category = '{sel_cat}' ORDER BY importance DESC;"
        rows = c.execute("SELECT * FROM notes WHERE category = ? ORDER BY importance DESC", (sel_cat,)).fetchall()

    with st.expander("看看背後用的 SQL", expanded=True):
        st.code(sql_str, language="sql")

    cols = st.columns(3)
    for idx, n in enumerate(rows):
        with cols[idx % 3]:
            render_note_card(n)

with tab4:
    threshold = st.slider("設定最低重要度門檻（使用二分搜尋定位）", 75, 95, 90)
    sorted_by_imp = sorted(NOTES_DATA, key=lambda x: x[4])
    lo, hi = 0, len(sorted_by_imp)
    bs_steps = 0
    while lo < hi:
        bs_steps += 1
        mid = (lo + hi) // 2
        if sorted_by_imp[mid][4] < threshold:
            lo = mid + 1
        else:
            hi = mid
    bs_matches = sorted_by_imp[lo:]

    st.write(f"二分搜尋比對次數：**{bs_steps} 次**，找到 **{len(bs_matches)}** 筆重要度 $\\ge$ {threshold} 的筆記：")
    for n in bs_matches:
        st.write(f"- **{n[1]}**（{n[2]}，重要度 {n[4]} 分）")

    st.markdown("### 效率比較實驗：Linear Search $O(n)$ vs Binary Search $O(\\log n)$")
    n_size = st.select_slider("模擬已排序資料量 (n)：", options=[1000, 10000, 50000, 100000], value=50000)
    arr = list(range(n_size))
    target = n_size - 1

    t0 = time.perf_counter()
    lin_cmp = 0
    for val in arr:
        lin_cmp += 1
        if val == target:
            break
    lin_us = (time.perf_counter() - t0) * 1e6

    t1 = time.perf_counter()
    bin_cmp = 0
    l, r = 0, len(arr) - 1
    while l <= r:
        bin_cmp += 1
        m = (l + r) // 2
        if arr[m] < target:
            l = m + 1
        elif arr[m] > target:
            r = m - 1
        else:
            break
    bin_us = (time.perf_counter() - t1) * 1e6

    st.table({
        "演算法": ["線性搜尋 Linear Search O(n)", "二分搜尋 Binary Search O(log n)"],
        "平均／最壞比對次數": [f"{lin_cmp} 次", f"{bin_cmp} 次"],
        "實測耗時（微秒 μs）": [f"{lin_us:.2f} μs", f"{bin_us:.2f} μs"],
    })