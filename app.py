import streamlit as st
import requests
import trafilatura
import streamlit.components.v1 as components

st.set_page_config(page_title="Čitač bez oglasa", page_icon="📄", layout="centered")

st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

st.title("📄 Čisti tekst bez oglasa")

url_iz_parametra = st.query_params.get("url", "")

url = st.text_input("Zalijepi link web stranice:", value=url_iz_parametra, placeholder="https://...")

def dohvati_tekst(target_url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    }
    response = requests.get(target_url, headers=headers, timeout=10)
    response.raise_for_status()
    
    tekst = trafilatura.extract(response.text, include_comments=False, include_tables=True)
    return tekst

if url:
    with st.spinner("Preuzimam čisti tekst bez oglasa..."):
        try:
            cisti_tekst = dohvati_tekst(url)
            
            if cisti_tekst:
                escaped_text = cisti_tekst.replace("`", "\\`").replace("$", "\\$")
                copy_button_html = f"""
                <button onclick="kopirajTekst()" id="copyBtn" style="
                    width: 100%; padding: 14px; font-size: 16px; font-weight: bold;
                    background-color: #28a745; color: white; border: none;
                    border-radius: 8px; cursor: pointer; margin-bottom: 10px;">
                    📋 Kopiraj cijeli tekst
                </button>
                <script>
                function kopirajTekst() {{
                    const tekst = `{escaped_text}`;
                    navigator.clipboard.writeText(tekst).then(() => {{
                        const btn = document.getElementById('copyBtn');
                        btn.innerText = '✅ Kopirano u međuspremnik!';
                        btn.style.backgroundColor = '#555';
                    }});
                }}
                </script>
                """
                components.html(copy_button_html, height=65)
                
                st.code(cisti_tekst, language=None)
            else:
                st.warning("Nije moguće pronaći glavni tekst članka. Stranica možda učitava tekst isključivo putem JavaScripta.")
                
        except Exception as e:
            st.error(f"Greška pri učitavanju stranice: {e}")
