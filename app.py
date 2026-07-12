import streamlit as st
import pandas as pd
from datetime import date
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

st.set_page_config(page_title="Production Cosider C06", layout="wide")
st.title("🏭 Saisie de Production Journalière - Pôle C06")

# Configuration de la session pour stocker les données saisies dans la journée
if 'donnees_prod' not in st.session_state:
    st.session_state.donnees_prod = []

# --- PARAMÈTRES GMAIL (Sécurisés via Streamlit Secrets en production) ---
GMAIL_USER = "votre_adresse@gmail.com"  # Remplacez par votre email
GMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"   # Mot de passe d'application Google
DESTINATAIRES = ["c06technique@gmail.com", "c06direction@gmail.com", "c06controlegestion@gmail.com"]

# --- FONCTION D'ENVOI D'EMAIL ---
def envoyer_email(df_bilan, atelier_nom):
    try:
        msg = MIMEMultipart()
        msg['From'] = GMAIL_USER
        msg['To'] = ", ".join(DESTINATAIRES)
        msg['Subject'] = f"🔴 Rendement {atelier_nom} du {date.today().strftime('%d/%m/%Y')}"
        
        corps = f"Bonjour,\n\nVeuillez trouver ci-joint le rendement de l'atelier {atelier_nom} pour la journée du {date.today().strftime('%d/%m/%Y')}.\n\nCordialement,\nL'équipe Production."
        msg.attach(MIMEText(corps, 'plain'))
        
        # Génération du fichier Excel en mémoire
        filename = f"Rendement_{atelier_nom}_{date.today().strftime('%d-%m-%Y')}.xlsx"
        df_bilan.to_excel(filename, index=False)
        
        # Attachement du fichier
        with open(filename, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename= {filename}")
            msg.attach(part)
            
        # Connexion SMTP sécurisée à Gmail
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USER, DESTINATAIRES, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        st.error(f"Erreur d'envoi de l'email : {e}")
        return False

# --- INTERFACE DE SAISIE ---
atelier = st.sidebar.selectbox("Section :", ["Soudage", "Peinture", "Machines"])

if atelier == "Soudage":
    st.header("✍️ Section Soudage")
    with st.form("form_soudage", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            ouvrage = st.text_input("Ouvrage")
            soudeur = st.text_input("Rep / Soudeur")
        with col2:
            longueur = st.number_input("Longueur soudée (m)", min_value=0.0)
            remarques = st.text_input("Remarques")
        
        if st.form_submit_button("Ajouter la ligne"):
            st.session_state.donnees_prod.append({
                "Atelier": "Soudage", "Ouvrage": ouvrage, "Intervenant/Machine": soudeur, 
                "Quantité/Mesure": longueur, "Détails": remarques
            })
            st.success("Ligne ajoutée au rapport du jour !")

elif atelier == "Peinture":
    st.header("✍️ Section Peinture")
    with st.form("form_peinture", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            ouvrage = st.text_input("N° Ouvrage / Pièce")
            quantite = st.number_input("Quantité", min_value=1)
        with col2:
            poids = st.number_input("Poids Total (T)", min_value=0.0)
            etat = st.selectbox("État", ["Fini", "En cours", "Osmose Inverse"])
            
        if st.form_submit_button("Ajouter la pièce"):
            st.session_state.donnees_prod.append({
                "Atelier": "Peinture", "Ouvrage": ouvrage, "Intervenant/Machine": f"Qte: {quantite}", 
                "Quantité/Mesure": poids, "Détails": etat
            })
            st.success("Pièce ajoutée au rapport du jour !")

# --- VISUALISATION & ENVOI ---
st.write("---")
st.subheader("📊 Récapitulatif de la journée en cours")

if st.session_state.donnees_prod:
    df_actuel = pd.DataFrame(st.session_state.donnees_prod)
    st.dataframe(df_actuel)
    
    if st.button("🚀 Clôturer la journée et envoyer par Gmail", type="primary"):
        with st.spinner("Envoi du rapport en cours..."):
            succes = envoyer_email(df_actuel, atelier)
            if succes:
                st.success("✉️ Le rendement a été envoyé avec succès aux responsables (Direction, Technique, Contrôle de gestion) !")
                st.session_state.donnees_prod = [] # Réinitialisation après envoi
else:
    st.info("Aucune saisie effectuée pour le moment pour cette session.")