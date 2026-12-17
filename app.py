import streamlit as st
from google import genai
from datetime import date

# 1. Configurazione della pagina
st.set_page_config(
    page_title="La mia Agenda",
    page_icon="📒",
    layout="wide"
)

# 2. Stile CSS: "Quaderno di carta" pulito, chiaro e minimal
st.markdown("""
    <style>
    /* Sfondo panna/bianco carta */
    .stApp {
        background-color: #FAF9F6;
        color: #2C2C2C;
    }
    /* Titolo elegante e scuro */
    h1, h2, h3 {
        color: #1F1F1F !important;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    /* Etichette dei campi */
    label {
        color: #4A4A4A !important;
        font-weight: 500 !important;
    }
    /* Caselle di testo chiare con bordo fine */
    .stTextInput input, .stTextArea textarea, .stDateInput input, .stSelectbox div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        color: #1F1F1F !important;
        border: 1px solid #D3D0C9 !important;
        border-radius: 6px !important;
    }
    /* Bottone principale sobrio (grigio tortora/antracite) */
    .stButton > button {
        background-color: #3A3A3A !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 6px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 500 !important;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #1F1F1F !important;
    }
    /* Schede (Tabs) minimal */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #E0DDD5;
    }
    .stTabs [data-baseweb="tab"] {
        color: #7A7A7A !important;
        background-color: transparent !important;
    }
    .stTabs [aria-selected="true"] {
        color: #1F1F1F !important;
        border-bottom: 2px solid #1F1F1F !important;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Recupero delle chiavi API dai Secrets di Streamlit
chiavi = []
for nome_secret in ["GEMINI_API_KEY", "GEMINI_API_KEY_2"]:
    if nome_secret in st.secrets and st.secrets[nome_secret]:
        chiavi.append(st.secrets[nome_secret])

def chiama_gemini_sicuro(prompt):
    if not chiavi:
        return "⚠️ Nessuna chiave API trovata nei Secrets."
    for chiave in chiavi:
        try:
            client = genai.Client(api_key=chiave)
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            return response.text
        except Exception:
            continue
    return "Si è verificato un errore. Riprova tra poco."

# --- INTERFACCIA ---

st.title("La mia Agenda")

tab1, tab2 = st.tabs(["Ordina la Settimana", "Scadenze di Casa"])

# --- SCHEDA 1: RIORDINA GLI APPUNTI CON L'IA ---
with tab1:
    st.write("Scrivi tutto quello che hai in mente, anche in disordine. Ci penso io a farne una tabella chiara.")
    
    appunti_settimana = st.text_area(
        "Cose da fare, appuntamenti o pensieri:",
        height=150,
        placeholder="Es. giovedì dentista ore 17, comprare detersivo, pagare bolletta luce entro venerdì, chiamare zia Maria, cambiare lenzuola"
    )
    
    btn_ordina = st.button("Metti tutto in ordine")
    
    if "agenda_ordinata" not in st.session_state:
        st.session_state.agenda_ordinata = ""
        
    if btn_ordina:
        if not appunti_settimana.strip():
            st.warning("Scrivi prima almeno un impegno.")
        else:
            with st.spinner("Sto ordinando la tua agenda..."):
                prompt = f"""
                Sei un assistente personale estremamente ordinato e schematico.
                Prendi questo elenco di cose da fare scritte alla rinfusa e trasformale in una tabella Markdown molto chiara e pulita con queste esatte colonne:
                | Priorità | Quando | Categoria | Impegno |
                
                Regole:
                - Per 'Priorità' usa solo: Alta, Media o Bassa.
                - Per 'Categoria' usa solo: Casa, Commissioni, Appuntamenti o Famiglia.
                - Metti prima le cose più urgenti.
                - Non aggiungere chiacchiere, scrivi solo la tabella ordinata.
                
                Appunti da ordinare:
                {appunti_settimana}
                """
                st.session_state.agenda_ordinata = chiama_gemini_sicuro(prompt)
    
    if st.session_state.agenda_ordinata:
        st.markdown("---")
        st.markdown(st.session_state.agenda_ordinata)

# --- SCHEDA 2: MINI-CALENDARIO SCADENZE ---
with tab2:
    st.write("Aggiungi una scadenza importante: rimarrà ordinata automaticamente per data.")
    
    if "scadenze" not in st.session_state:
        st.session_state.scadenze = []
    
    with st.form("nuova_scadenza", clear_on_submit=True):
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            nome_scad = st.text_input("Cos'è?", placeholder="Es. Revisione auto, Bolletta gas, Compleanno...")
        with col2:
            data_scad = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
        with col3:
            cat_scad = st.selectbox("Tipo", ["Casa / Bollette", "Auto", "Salute", "Compleanno", "Altro"])
        
        aggiungi = st.form_submit_button("Aggiungi scadenza")
        
        if aggiungi and nome_scad.strip():
            st.session_state.scadenze.append({
                "data": data_scad,
                "nome": nome_scad.strip(),
                "tipo": cat_scad
            })
            # Ordina dalla data più vicina alla più lontana
            st.session_state.scadenze.sort(key=lambda x: x["data"])
            
    st.markdown("---")
    
    if not st.session_state.scadenze:
        st.info("Nessuna scadenza inserita. Aggiungine una qui sopra.")
    else:
        for i, item in enumerate(st.session_state.scadenze):
            c1, c2, c3, c4 = st.columns([1.2, 2.5, 1.5, 0.8])
            c1.write(f"**{item['data'].strftime('%d/%m/%Y')}**")
            c2.write(item['nome'])
            c3.write(f"*{item['tipo']}*")
            if c4.button("Fatto", key=f"del_{i}"):
                st.session_state.scadenze.pop(i)
                st.rerun()
