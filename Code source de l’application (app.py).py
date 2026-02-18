import streamlit as st
import pandas as pd
import folium
from folium.plugins import HeatMap, MarkerCluster
from streamlit_folium import st_folium

# Configuration de la page
st.set_page_config(
    page_title="GeoViz App",
    page_icon="🌍",
    layout="wide"
)

# Titre
st.title("🌍 Application de Visualisation Geospatiale")
st.markdown("""
Cette application permet de visualiser des données géospatiales 
à l'aide de cartes interactives.

Upload des données au format CSV contenant les colonnes 
'latitude' et 'longitude'.
""")

# Sidebar
with st.sidebar:
    st.header("Paramètres")

    uploaded_file = st.file_uploader(
        "Choisissez un fichier CSV",
        type=["csv"]
    )

    viz_type = st.selectbox(
        "Type de visualisation",
        ["Carte de Chaleur", "Cluster de Points", "Marqueurs Individuels"]
    )

    marker_color = st.color_picker(
        "Couleur des marqueurs",
        "#FF5733"
    )

# Contenu principal
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        
        # Vérification des colonnes
        if 'latitude' not in df.columns or 'longitude' not in df.columns:
            st.error("Le fichier doit contenir les colonnes 'latitude' et 'longitude'")
            st.stop()

        # Aperçu
        st.subheader("Aperçu des données")
        st.dataframe(df.head(10))

        # Statistiques
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Nombre de points", len(df))

        with col2:
            st.metric("Latitude moyenne", f"{df['latitude'].mean():.4f}")

        with col3:
            st.metric("Longitude moyenne", f"{df['longitude'].mean():.4f}")

        # Carte
        st.subheader("Carte interactive")

        center_lat = df['latitude'].mean()
        center_lon = df['longitude'].mean()

        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=10,
            tiles="CartoDB positron"
        )

        # Visualisation
        if viz_type == "Marqueurs Individuels":
            for idx, row in df.iterrows():
                popup_text = row.get('Nom', f'Point {idx}')

                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=6,
                    color=marker_color,
                    fill=True,
                    fill_color=marker_color,
                    popup=str(popup_text)
                ).add_to(m)

        elif viz_type == "Cluster de Points":
            marker_cluster = MarkerCluster().add_to(m)

            for idx, row in df.iterrows():
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    popup=row.get('Nom', f'Point {idx}')
                ).add_to(marker_cluster)

        elif viz_type == "Carte de Chaleur":
            heat_data = df[['latitude', 'longitude']].values.tolist()
            HeatMap(heat_data, radius=15).add_to(m)

        # Affichage carte
        st_folium(m, width=900, height=500)
        
    except Exception as e:
        st.error(f"Erreur: {e}")

else:
    st.info("Veuillez uploader un fichier CSV pour commencer.")

    st.subheader("Format attendu du fichier CSV")

    exemple = pd.DataFrame({
        'Nom': ['Forage A', 'Forage B', 'Forage C'],
        'latitude': [6.4969, 6.3654, 9.3370],
        'longitude': [2.6289, 2.4183, 2.6303]
    })

    st.dataframe(exemple)
