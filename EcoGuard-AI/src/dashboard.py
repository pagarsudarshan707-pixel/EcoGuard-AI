import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(page_title="EcoGuard Intelligence Console", layout="wide", page_icon="🌿")

# Custom CSS for Professional Dark Theme
st.markdown("""
    <style>
    .metric-container { background-color: #1e1e1e; padding: 20px; border-radius: 15px; border: 2px solid #2e7d32; color: white; }
    .stTabs [data-baseweb="tab-list"] { gap: 20px; }
    .stMetric { background-color: #0e1117; padding: 15px; border-radius: 10px; border-left: 5px solid #4CAF50; }
    </style>
""", unsafe_allow_html=True)

st.title("🛡️ EcoGuard AI: Tactical Wildlife Command")

try:
    conn = sqlite3.connect('../Data/ecoguard.db')
    df = pd.read_sql_query("SELECT * FROM tracking", conn)

    tab1, tab2, tab3 = st.tabs(["🐾 Tracking & ID", "🔥 Habitat Analytics", "🚨 Security Logs"])

    with tab1:
        col1, col2 = st.columns([1, 2])
        selected_id = col1.selectbox("🔎 Select Subject ID", df['animal_id'].unique())
        unit_df = df[df['animal_id'] == selected_id]
        latest = unit_df.iloc[-1]
        species = latest['species'].lower()

        with col1:
            # --- DYNAMIC IMAGE LIBRARY ---
            # This shows the specific picture based on what the AI detected
            species_url = {
                "elephant": "https://images.unsplash.com/photo-1557050543-4d5f4e07ef46",
                "tiger": "https://images.unsplash.com/photo-1508817628294-5a453fa0b8fb",
                "zebra": "https://images.unsplash.com/photo-1501705388883-4ed8a543392c",
                "giraffe": "https://images.unsplash.com/photo-1547469419-442ad2676a5b",
                "bear": "https://images.unsplash.com/photo-1530595467537-0b5996c41f2d",
                "lion": "https://images.unsplash.com/photo-1614027126733-757780097b31",
                "person": "https://cdn-icons-png.flaticon.com/512/1022/1022314.png" # Poacher Icon
            }
            
            st.image(species_url.get(species, "https://via.placeholder.com/300"), 
                     caption=f"Subject: {species.upper()} | ID: {selected_id}", use_container_width=True)
            
            if species == 'person':
                st.error("⚠️ STATUS: UNAUTHORIZED TARGET")
            else:
                st.success(f"✅ STATUS: {latest['status']}")

        with col2:
            st.subheader("🧬 Biological & Movement Vitals")
            m1, m2, m3 = st.columns(3)
            
            # Health Score Logic
            health_color = "normal" if latest['health_score'] > 70 else "inverse"
            m1.metric("Health Index", f"{latest['health_score']}%", delta_color=health_color)
            m2.metric("Total Travel", f"{latest['distance_km']:.2f} km")
            m3.metric("Habitat Zone", latest['habitat'])
            
            st.subheader("📍 Geospatial History")
            st.map(unit_df[['lat', 'lon']])

    with tab2:
        st.subheader("🔥 Species Density & Habitat Hotspots")
        fig_heat = px.density_mapbox(df, lat='lat', lon='lon', z='health_score', radius=15,
                                    center=dict(lat=18.52, lon=73.85), zoom=11,
                                    mapbox_style="stamen-terrain")
        st.plotly_chart(fig_heat, use_container_width=True)

    with tab3:
        st.subheader("⚠️ Security Incident Intelligence")
        poachers = df[df['species'] == 'person']
        if not poachers.empty:
            st.error(f"POACHING ALERT: {len(poachers)} incidents logged.")
            st.dataframe(poachers[['time', 'lat', 'lon', 'status']], use_container_width=True)
        else:
            st.success("Sector Secure: No unauthorized human activity detected.")

except Exception as e:
    st.info("Awaiting Data... Run the AI Engine to populate the Tactical Console.")