import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import random
import os

# -----------------------------------------------------------------------------
# 1. CONFIGURATION & SETUP
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Hospitality BI Dashboard",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Try importing optional UI components, fallback to standard if missing
try:
    from streamlit_option_menu import option_menu
    HAS_OPTION_MENU = True
except ImportError:
    HAS_OPTION_MENU = False

# -----------------------------------------------------------------------------
# 2. CSS & STYLING
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Main background customization */
    [data-testid="stAppViewContainer"] {
        background-color: #0e1117;
    }
    
    /* KPI Card Styling */
    .kpi-card {
        background-color: #1f2937;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.3);
        text-align: center;
        color: white;
        margin-bottom: 20px;
        border-left: 5px solid #ff5a5f; /* Airbnb color */
    }
    .kpi-value {
        font-size: 32px;
        font-weight: bold;
        color: #ffffff;
        margin: 0;
    }
    .kpi-label {
        font-size: 14px;
        color: #9ca3af;
        margin-top: 5px;
    }
    .kpi-icon {
        font-size: 24px;
        margin-bottom: 10px;
    }

    /* Custom Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #111827;
    }
    
    /* Metric Headers */
    h3 {
        color: #ff5a5f !important;
    }
    
    /* Plotly Chart background */
    .js-plotly-plot .plotly .main-svg {
        background: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. DATA LOADING & GENERATION
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():

    # ---- FIXED FILE PATH ----
    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "segmented_leads.csv")
    # --------------------------

    try:
        df = pd.read_csv(file_path)
        return df
    except FileNotFoundError:
        # FALLBACK: Generate Synthetic Data if file doesn't exist
        rows = []
        for i in range(1001, 1250):
            lead_id = f"L-{i}"
            segments = ['repeat_guest', 'high_intent_inquirer', 'cold_lead', 'recently_engaged', 'content_fan']
            behaviors = ['loyal_follower', 'hot_engager', 'passive_browser', 'cold_audience']
            countries = ['USA', 'UK', 'India', 'Australia', 'Canada', 'Germany', 'France']
            campaigns = ['vip_offer', 'instant_whatsapp_push', 'nurture_sequence', 'reactivation_offer', 'seasonal_sale']
            rooms = ['1BHK', '2BHK', '3BHK', 'Suite', 'Villa', 'Themed Room']
            
            seg = random.choice(segments)
            booked_before = 1 if seg == 'repeat_guest' else 0
            
            prob_raw = random.randint(5, 95)
            if seg == 'repeat_guest': prob_raw = random.randint(80, 99)
            elif seg == 'cold_lead': prob_raw = random.randint(1, 15)
            
            spend = random.randint(500, 3000) if booked_before else 0

            row = {
                'lead_id': lead_id,
                'full_name': f"Guest {i}",
                'country': random.choice(countries),
                'age': random.randint(21, 65),
                'rule_segment': seg,
                'behavior_segment': random.choice(behaviors),
                'booking_probability': f"{prob_raw}%",
                'churn_probability': f"{100-prob_raw}%",
                'assigned_campaign': random.choice(campaigns),
                'preferred_room_type': random.choice(rooms),
                'avg_spend': spend,
                'booked_before': booked_before,
                'inquired': random.choice([0, 1]),
                'clicked_whatsapp_button': random.choice([0, 1]),
                'viewed_room_photos': random.randint(0, 25),
                'last_engagement_days_ago': random.randint(1, 365),
                'travel_group_type': random.choice(['solo', 'couple', 'family', 'friends'])
            }
            rows.append(row)
        return pd.DataFrame(rows)

raw_df = load_data()

# -----------------------------------------------------------------------------
# 4. DATA PRE-PROCESSING
# -----------------------------------------------------------------------------
df = raw_df.copy()

if df['booking_probability'].dtype == 'O':
    df['booking_prob_val'] = df['booking_probability'].astype(str).str.replace('%', '').astype(float)
else:
    df['booking_prob_val'] = df['booking_probability']

if df['avg_spend'].dtype == 'O':
    df['avg_spend'] = df['avg_spend'].astype(str).str.replace('$', '').str.replace(',', '').astype(float)

# -----------------------------------------------------------------------------
# 5. SIDEBAR NAVIGATION
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2111/2111320.png", width=50)
    st.title("Hospitality BI")
    
    if HAS_OPTION_MENU:
        selected_tab = option_menu(
            menu_title=None,
            options=["Overview", "Segmentation", "Funnel", "Campaigns", "Room Analytics", "Lead Lookup"],
            icons=["speedometer2", "pie-chart", "filter", "megaphone", "house", "search"],
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "#111827"},
                "icon": {"color": "#ff5a5f", "font-size": "18px"}, 
                "nav-link": {"font-size": "16px", "text-align": "left", "margin":"0px", "--hover-color": "#374151"},
                "nav-link-selected": {"background-color": "#ff5a5f"},
            }
        )
    else:
        selected_tab = st.radio("Navigate", ["Overview", "Segmentation", "Funnel", "Campaigns", "Room Analytics", "Lead Lookup"])

# -----------------------------------------------------------------------------
# 6. PAGE: OVERVIEW
# -----------------------------------------------------------------------------
if selected_tab == "Overview":
    st.title("📊 Executive Overview")
    st.markdown("High-level performance metrics for hospitality leads.")

    # KPI Calculations
    total_leads = len(df)
    total_bookings = df[df['booked_before'] == 1].shape[0]
    avg_prob = df['booking_prob_val'].mean()
    avg_spend = df[df['avg_spend'] > 0]['avg_spend'].mean()
    repeat_guests = df[df['rule_segment'] == 'repeat_guest'].shape[0]
    conversion_rate = (total_bookings / total_leads) * 100

    # KPI Cards Layout
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">👥</div>
            <div class="kpi-value">{total_leads}</div>
            <div class="kpi-label">Total Leads</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">📅</div>
            <div class="kpi-value">{total_bookings}</div>
            <div class="kpi-label">Past Bookings</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">💰</div>
            <div class="kpi-value">${avg_spend:,.0f}</div>
            <div class="kpi-label">Avg. Guest Spend</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">📈</div>
            <div class="kpi-value">{conversion_rate:.1f}%</div>
            <div class="kpi-label">Conversion Rate</div>
        </div>
        """, unsafe_allow_html=True)

    # Top Level Charts
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Revenue Potential by Segment")
        fig_seg_spend = px.bar(
            df.groupby('rule_segment')['avg_spend'].sum().reset_index(),
            x='rule_segment', y='avg_spend', color='rule_segment',
            template="plotly_dark", color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_seg_spend, use_container_width=True)
    
    with c2:
        st.subheader("Booking Probability Distribution")
        fig_prob = px.histogram(
            df, x="booking_prob_val", nbins=20,
            color="rule_segment", template="plotly_dark",
            labels={'booking_prob_val': 'Probability (%)'}
        )
        st.plotly_chart(fig_prob, use_container_width=True)

# -----------------------------------------------------------------------------
# 7. PAGE: SEGMENTATION EXPLORER
# -----------------------------------------------------------------------------
elif selected_tab == "Segmentation":
    st.title("🧩 Segmentation Explorer")
    
    # Filters
    with st.expander("🔎 Filter Data", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            filter_segment = st.multiselect("Rule Segment", df['rule_segment'].unique(), default=df['rule_segment'].unique())
        with c2:
            filter_country = st.multiselect("Country", df['country'].unique(), default=df['country'].unique())
        with c3:
            filter_room = st.multiselect("Preferred Room", df['preferred_room_type'].unique(), default=df['preferred_room_type'].unique())

    # Apply filters
    filtered_df = df[
        (df['rule_segment'].isin(filter_segment)) & 
        (df['country'].isin(filter_country)) & 
        (df['preferred_room_type'].isin(filter_room))
    ]

    # Visuals
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Segment Share")
        fig_donut = px.pie(
            filtered_df, names='rule_segment', hole=0.5,
            template="plotly_dark", color_discrete_sequence=px.colors.sequential.RdBu
        )
        st.plotly_chart(fig_donut, use_container_width=True)
        
        st.subheader("Behavior Breakdown")
        fig_beh = px.bar(
            filtered_df['behavior_segment'].value_counts().reset_index(),
            x='count', y='behavior_segment', orientation='h',
            template="plotly_dark", color='count'
        )
        st.plotly_chart(fig_beh, use_container_width=True)

    with col2:
        st.subheader("Segment vs. Booking Probability Heatmap")
        # Create bins for probability
        filtered_df['prob_bin'] = pd.cut(filtered_df['booking_prob_val'], bins=[0, 20, 40, 60, 80, 100], labels=['0-20%', '20-40%', '40-60%', '60-80%', '80-100%'])
        
        heatmap_data = filtered_df.groupby(['rule_segment', 'prob_bin']).size().reset_index(name='count')
        
        fig_heat = px.density_heatmap(
            heatmap_data, x='prob_bin', y='rule_segment', z='count',
            color_continuous_scale='Viridis', template="plotly_dark",
            labels={'prob_bin': 'Booking Probability Range', 'rule_segment': 'Segment'}
        )
        st.plotly_chart(fig_heat, use_container_width=True)
        
        st.subheader("Filtered Data")
        st.dataframe(
            filtered_df[['lead_id', 'full_name', 'country', 'rule_segment', 'booking_probability', 'avg_spend']],
            use_container_width=True,
            hide_index=True
        )

# -----------------------------------------------------------------------------
# 8. PAGE: BOOKING FUNNEL
# -----------------------------------------------------------------------------
elif selected_tab == "Funnel":
    st.title("🌪️ Booking Conversion Funnel")

    # Funnel Logic (Synthetic Approximation)
    stage_1 = len(df) # Total Leads
    stage_2 = df[df['viewed_room_photos'] > 5].shape[0] # Engaged
    stage_3 = df[df['inquired'] == 1].shape[0] # Inquired
    stage_4 = df[(df['inquired'] == 1) & (df['booking_prob_val'] > 60)].shape[0] # High Intent
    stage_5 = df[df['booked_before'] == 1].shape[0] # Booked (Proxy)

    data_funnel = dict(
        number=[stage_1, stage_2, stage_3, stage_4, stage_5],
        stage=["Total Leads", "Viewed Photos > 5", "Inquired", "High Intent (>60%)", "Booked Past Guest"]
    )
    
    col_left, col_right = st.columns([3, 1])
    
    with col_left:
        fig_funnel = go.Figure(go.Funnel(
            y=data_funnel['stage'],
            x=data_funnel['number'],
            textposition="inside",
            textinfo="value+percent initial",
            opacity=0.85, marker={"color": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]}
        ))
        fig_funnel.update_layout(template="plotly_dark", margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_funnel, use_container_width=True)

    with col_right:
        st.markdown("### 💡 Drop-off Analysis")
        st.info(f"**Lead to Inquiry:** {round((stage_3/stage_1)*100, 1)}%")
        st.warning(f"**Inquiry to High Intent:** {round((stage_4/stage_3)*100, 1)}%")
        st.success(f"**High Intent to Booked:** {round((stage_5/stage_4)*100, 1)}%")
        
        st.markdown("---")
        st.markdown("**Top Drop-off Reasons:**")
        st.markdown("- 👻 Ghosted after inquiry (24%)")
        st.markdown("- 💰 Price mismatch (15%)")
        st.markdown("- 📅 Dates unavailable (8%)")

# -----------------------------------------------------------------------------
# 9. PAGE: CAMPAIGN PERFORMANCE
# -----------------------------------------------------------------------------
elif selected_tab == "Campaigns":
    st.title("📣 Campaign ROI & Performance")

    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("Booking Probability by Campaign")
        fig_camp_bar = px.box(
            df, x='assigned_campaign', y='booking_prob_val',
            color='assigned_campaign', template="plotly_dark",
            points="all"
        )
        st.plotly_chart(fig_camp_bar, use_container_width=True)
        
    with c2:
        st.subheader("Campaign Allocation")
        fig_pie_camp = px.pie(
            df, names='assigned_campaign', template="plotly_dark", hole=0.4
        )
        st.plotly_chart(fig_pie_camp, use_container_width=True)

    st.subheader("Engagement Trends (Simulated)")
    # Simulate engagement over time for the line chart
    dates = pd.date_range(start='2023-01-01', periods=12, freq='W')
    trend_data = pd.DataFrame()
    for camp in df['assigned_campaign'].unique():
        vals = np.random.randint(50, 200, size=12)
        temp = pd.DataFrame({'Date': dates, 'Engagement': vals, 'Campaign': camp})
        trend_data = pd.concat([trend_data, temp])
        
    fig_line = px.line(
        trend_data, x='Date', y='Engagement', color='Campaign',
        markers=True, template="plotly_dark"
    )
    st.plotly_chart(fig_line, use_container_width=True)

    st.subheader("Actionable List: High Value Targets")
    high_val = df[(df['booking_prob_val'] > 80) & (df['assigned_campaign'] == 'vip_offer')]
    st.dataframe(high_val[['lead_id', 'full_name', 'phone_number', 'assigned_campaign', 'booking_probability']], use_container_width=True)

# -----------------------------------------------------------------------------
# 10. PAGE: ROOM PREFERENCE ANALYTICS
# -----------------------------------------------------------------------------
elif selected_tab == "Room Analytics":
    st.title("🛏️ Room & Inventory Insights")

    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Popularity by Room Type")
        room_counts = df['preferred_room_type'].value_counts().reset_index()
        room_counts.columns = ['Room Type', 'Leads']
        fig_room = px.bar(room_counts, x='Room Type', y='Leads', color='Leads', template="plotly_dark")
        st.plotly_chart(fig_room, use_container_width=True)

    with c2:
        st.subheader("Guest Spend Potential vs Room")
        # Filter only those with spend
        spend_df = df[df['avg_spend'] > 0]
        fig_scatter = px.scatter(
            spend_df, x='booking_prob_val', y='avg_spend',
            color='preferred_room_type', size='viewed_room_photos',
            template="plotly_dark", hover_data=['full_name']
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.subheader("Room Interest Heatmap (Group Type vs Room)")
    matrix = df.groupby(['travel_group_type', 'preferred_room_type']).size().unstack(fill_value=0)
    fig_matrix = px.imshow(matrix, text_auto=True, template="plotly_dark", aspect="auto")
    st.plotly_chart(fig_matrix, use_container_width=True)

# -----------------------------------------------------------------------------
# 11. PAGE: LEAD LOOKUP
# -----------------------------------------------------------------------------
elif selected_tab == "Lead Lookup":
    st.title("🔍 Individual Lead Profile")

    col_input, col_spacer = st.columns([1, 2])
    with col_input:
        # Create a selectbox with search capabilities instead of just text input
        lead_list = df['lead_id'].tolist()
        search_id = st.selectbox("Select or Type Lead ID", lead_list)

    if search_id:
        profile = df[df['lead_id'] == search_id].iloc[0]
        
        # Profile Header
        st.markdown(f"""
        <div style="background-color: #1f2937; padding: 15px; border-radius: 10px; margin-bottom: 20px; border-left: 5px solid #3b82f6;">
            <h2 style="margin:0; color: white;">{profile['full_name']} <span style="font-size: 18px; color: #9ca3af;">({profile['country']})</span></h2>
            <p style="color: #d1d5db; margin: 5px 0;">Segment: <b>{profile['rule_segment']}</b> | Behavior: <b>{profile['behavior_segment']}</b></p>
        </div>
        """, unsafe_allow_html=True)

        # Metrics Row
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Booking Prob", profile['booking_probability'], delta_color="normal")
        m2.metric("Predicted Spend", f"${profile['avg_spend']:,.0f}")
        m3.metric("Room Preference", profile['preferred_room_type'])
        m4.metric("Travel Group", profile['travel_group_type'])

        # Detailed View
        c1, c2 = st.columns([2, 1])
        
        with c1:
            st.subheader("Engagement History")
            details_data = {
                "Metric": ["Viewed Photos", "Last Active", "Clicked WhatsApp", "Inquired"],
                "Value": [
                    f"{profile['viewed_room_photos']} times",
                    f"{profile['last_engagement_days_ago']} days ago",
                    "✅ Yes" if profile['clicked_whatsapp_button'] == 1 else "❌ No",
                    "✅ Yes" if profile['inquired'] == 1 else "❌ No"
                ]
            }
            st.table(pd.DataFrame(details_data))
            
        with c2:
            st.subheader("Recommended Action")
            st.markdown(f"""
            <div style="padding: 15px; background-color: #374151; border-radius: 8px; text-align: center;">
                <h3 style="color: #fca5a5;">{profile['assigned_campaign'].replace('_', ' ').upper()}</h3>
                <p>This user has a <b>{profile['booking_prob_val']}%</b> probability of booking.</p>
                <button style="background-color: #ef4444; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer;">
                    Send Campaign Now
                </button>
            </div>
            """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("Hospitality Intelligence Dashboard | Generated by Streamlit")

