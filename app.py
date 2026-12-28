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
                # Escape znakova za siguran prikaz unutar HTML/JS-a
                escaped_js = cisti_tekst.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
                escaped_html = (
                    cisti_tekst.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                    .replace("\n", "<br>")
                )

                html_kod = f"""
                <div style="font-family: sans-serif;">
                    <button onclick="kopirajIOtvori()" id="copyBtn" style="
                        width: 100%; padding: 14px; font-size: 16px; font-weight: bold;
                        background-color: #28a745; color: white; border: none;
                        border-radius: 8px; cursor: pointer;">
                        📋 Kopiraj cijeli tekst i otvori za čitanje
                    </button>

                    <div id="tekstContainer" style="
                        display: none;
                        margin-top: 20px;
                        padding: 16px;
                        background-color: #f8f9fa;
                        color: #111;
                        border-radius: 8px;
                        border: 1px solid #ddd;
                        font-size: 17px;
                        line-height: 1.65;">
                        {escaped_html}
                    </div>
                </div>

                <script>
                function kopirajIOtvori() {{
                    const tekst = `{escaped_js}`;
                    navigator.clipboard.writeText(tekst).then(() => {{
                        const btn = document.getElementById('copyBtn');
                        btn.innerText = '✅ Kopirano u međuspremnik!';
                        btn.style.backgroundColor = '#555';
                        
                        // Otvara tekst ispod gumba
                        document.getElementById('tekstContainer').style.display = 'block';
                    }});
                }}
                </script>
                """
                # Dinamička visina kako bi cijeli otvoreni tekst bio vidljiv bez rezanja
                broj_redaka = cisti_tekst.count("\n") + (len(cisti_tekst) // 65)
                visina = max(120, broj_redaka * 28 + 150)
                
                components.html(html_kod, height=visina, scrolling=True)
            else:
                st.warning("Nije moguće pronaći glavni tekst članka. Stranica možda učitava tekst isključivo putem JavaScripta.")
                
        except Exception as e:
            st.error(f"Greška pri učitavanju stranice: {e}")
