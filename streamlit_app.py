import streamlit as st

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Pharma Intelligence Command Center",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- GLOBAL STYLES ----------------
st.markdown("""
<style>
:root {
    --bg: #0f172a;
    --panel: #111827;
    --card: #0b1220;
    --border: #1f2937;
    --text: #e5e7eb;
    --muted: #9ca3af;
    --green: #10b981;
    --red: #ef4444;
    --amber: #f59e0b;
}

html, body, [class*="css"] {
    background-color: var(--bg);
    color: var(--text);
    font-family: Inter, system-ui, sans-serif;
}

.card {
    background: linear-gradient(180deg, #0b1220, #0a1020);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 16px;
}

.tag {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 12px;
    margin-right: 6px;
    background: #0f1c2e;
    border: 1px solid var(--border);
}

.badge-red { color: var(--red); }
.badge-green { color: var(--green); }

.action-btn {
    padding: 6px 14px;
    border-radius: 8px;
    border: 1px solid var(--border);
    margin-right: 8px;
    font-size: 13px;
    background: #0f172a;
}

.section-title {
    font-size: 15px;
    font-weight: 600;
    color: #c7d2fe;
    margin-bottom: 10px;
}

.muted {
    color: var(--muted);
    font-size: 13px;
}

.progress-wrap {
    background: #020617;
    border-radius: 999px;
    height: 10px;
    overflow: hidden;
}

.progress-bar {
    height: 100%;
    background: linear-gradient(90deg, #10b981, #6b7280);
}

.timeline {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    margin-top: 10px;
}

.matrix td {
    padding: 10px;
    border-bottom: 1px solid var(--border);
}

.modal {
    background: #020617;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR (SIGNAL RADAR) ----------------
with st.sidebar:
    st.markdown("### 🧭 Signal Radar")
    st.markdown("🔤 Language")
    st.markdown("📜 Regulatory")
    st.markdown("🔬 Research")
    st.markdown("🏭 Supply")
    st.markdown("🌍 Geo / Disease")
    st.markdown("💰 Pricing")

# ---------------- MAIN LAYOUT ----------------
left, right = st.columns([2.6, 1.4])

# ================= LEFT: PRIORITY BRIEFS =================
with left:
    st.markdown("## Priority Briefs")

    # -------- Insight Card --------
    st.markdown("""
    <div class="card">
        <div class="section-title">🧠 Language Shift Detected</div>
        <span class="tag badge-red">Confidence ↓ 27%</span>
        <span class="tag">@Marketing</span>
        <span class="tag">@Medical</span>
        <span class="tag">@Legal</span>

        <p class="muted" style="margin-top:10px;">
        Competitor messaging shows reduced certainty markers and hedging language
        across recent clinical communications.
        </p>

        <details>
            <summary class="muted">Why it matters</summary>
            <p class="muted">
            Indicates weakening claim confidence. Opportunity to reinforce
            superiority narrative with stronger endpoint framing.
            </p>
        </details>

        <div style="margin-top:12px;">
            <span class="action-btn">Open Brief</span>
            <span class="action-btn">Notify Team</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # -------- Tone Meter --------
    st.markdown("""
    <div class="card">
        <div class="section-title">Tone Meter — Emotional Confidence Index</div>
        <div class="progress-wrap">
            <div class="progress-bar" style="width:62%;"></div>
        </div>
        <div class="timeline">
            <span>72</span>
            <span class="muted">→</span>
            <span>45</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # -------- Lifecycle Timeline --------
    st.markdown("""
    <div class="card">
        <div class="section-title">Lifecycle Timeline — XYZ (Diabetes)</div>
        <div class="timeline">
            <span>Launch</span>
            <span>Growth</span>
            <span style="color:#10b981;">Peak (Current)</span>
            <span>Decline</span>
        </div>
        <p class="muted" style="margin-top:8px;">
        ⏳ Patent Expiry: <strong>18 months</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)

    # -------- Opportunity Heatmap --------
    st.markdown("""
    <div class="card">
        <div class="section-title">Opportunity Heatmap — Maharashtra</div>
        <p class="muted">Heat layer indicates unmet treatment density.</p>

        <div class="card" style="margin-top:10px; background:#020617;">
            <strong>📍 Vidarbha Region</strong>
            <p class="muted">Incidence ↑ 18%</p>
            <p class="muted">Neurologists ↓ 42%</p>
            <span class="tag badge-green">Opportunity Detected</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ================= RIGHT: STRATEGIC CONTEXT =================
with right:
    st.markdown("## Strategic Signals")

    # -------- Competitive Matrix --------
    st.markdown("""
    <div class="card">
        <div class="section-title">Competitive Discount Intelligence</div>
        <table class="matrix" width="100%">
            <tr>
                <td></td>
                <td>PharmEasy</td>
                <td>1mg</td>
                <td>Apollo</td>
            </tr>
            <tr>
                <td>Competitor A</td>
                <td>18%</td>
                <td>22%</td>
                <td>15%</td>
            </tr>
            <tr>
                <td><strong>Our Drug</strong></td>
                <td>8%</td>
                <td>10%</td>
                <td>7%</td>
            </tr>
        </table>
    </div>
    """, unsafe_allow_html=True)

    # -------- KOL Network --------
    st.markdown("""
    <div class="card">
        <div class="section-title">KOL Network Signal</div>
        <p class="muted">KOL Halo Forming</p>
        <p class="muted">
        ○ ○ ○ <strong>● Sponsor</strong> ○ ○ ○
        </p>
    </div>
    """, unsafe_allow_html=True)

    # -------- Decision Alert Modal --------
    st.markdown("""
    <div class="modal">
        <div class="section-title">⚠️ Strategic Decision Detected</div>
        <p class="muted">
        Manufacturing Expansion flagged based on sustained demand signals.
        </p>
        <span class="tag">@Marketing</span>
        <span class="tag">@Market Access</span>

        <div style="margin-top:12px;">
            <span class="action-btn">Approve</span>
            <span class="action-btn">Request Review</span>
        </div>
    </div>
    """, unsafe_allow_html=True)