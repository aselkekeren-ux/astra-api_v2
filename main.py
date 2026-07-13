import streamlit as st
import replicate
import os
import requests
from elevenlabs.client import ElevenLabs
from PIL import Image

# Sayfa Ayarları
st.set_page_config(page_title="Astra AI", layout="wide")

# API'leri al
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")

# 1. Sidebar (Ayarlar ve Temalar)
with st.sidebar:
    st.title("⚙️ Astra Paneli")
    if st.button("➕ Yeni Sohbet"): st.rerun()
    temalar = [f"Tema {i}" for i in range(1, 36)]
    secilen_tema = st.selectbox("Tema Seçin:", temalar)
    st.write("---")
    resim_yukle = st.file_uploader("Resim/Dosya Aktar:", type=['png', 'jpg', 'jpeg'])

# 2. Ana Başlık ve Giriş
st.title("✨ Astra AI")
komut = st.text_input("Astra'ya bir şeyler sor veya 'resim yap' de:")

# 3. İşlem Butonları
col1, col2 = st.columns(2)
gonder = col1.button("🚀 Gönder")
sesli_cevap = col2.button("🎙️ Sesli Cevap")

# 4. Mantık
if gonder and komut:
    with st.spinner("Astra çalışıyor..."):
        # Resim/Dosya varsa göster
        if resim_yukle:
            img = Image.open(resim_yukle)
            st.image(img, caption="Aktarılan Resim", width=300)
            st.write("Astra resmi inceliyor...")

        # Zeka Modu
        headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}"}
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json={
            "model": "meta-llama/llama-3-8b", "messages": [{"role": "user", "content": komut}]
        })
        
        # Hata kontrolü ile cevap
        try:
            data = response.json()
            cevap = data['choices'][0]['message']['content']
            st.write(f"**Astra ({secilen_tema}):** {cevap}")
            
            # Resim oluşturma komutu
            if "resim yap" in komut.lower():
                output = replicate.run("black-forest-labs/flux-1.1-pro", input={"prompt": komut})
                st.image(output)
            
            # Sesli cevap
            if sesli_cevap:
                client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
                audio = client.generate(text=cevap, voice="Bella")
                st.audio(audio)
        except Exception as e:
            st.error(f"Hata: {e}")
