import streamlit as st
import replicate
import os
import requests
from elevenlabs.client import ElevenLabs

# Sayfa Yapılandırması
st.set_page_config(page_title="Astra AI", page_icon="✨")
st.title("✨ Astra AI")

# API Anahtarlarını Render'dan Çekiyoruz
REPLICATE_API_TOKEN = os.environ.get("REPLICATE_API_TOKEN")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")

# ElevenLabs istemcisi
eleven_client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

# Kullanıcı Girişi
komut = st.text_input("Astra'ya bir şeyler sor:")

if st.button("Gönder"):
    if komut:
        with st.spinner("Astra düşünüyor..."):
            try:
                # 1. Zeka Modu (OpenRouter)
                headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}"}
                payload = {
                    "model": "meta-llama/llama-3-8b", 
                    "messages": [{"role": "user", "content": komut}]
                }
                
                response = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=payload
                )
                cevap = response.json()['choices'][0]['message']['content']
                st.write(f"**Astra:** {cevap}")
                
                # 2. Ses Modu (ElevenLabs)
                audio = eleven_client.generate(text=cevap, voice="Bella") # 'Bella' yerine kendi ses ID'ni yazabilirsin
                st.audio(audio)
                
                # 3. Görsel Modu (Replicate)
                if "resim yap" in komut.lower() or "kara delik" in komut.lower():
                    st.write("Görsel oluşturuluyor...")
                    output = replicate.run(
                        "black-forest-labs/flux-1.1-pro", 
                        input={"prompt": komut}
                    )
                    st.image(output)
                    
            except Exception as e:
                st.error(f"Hata oluştu: {e}")
    else:
        st.warning("Lütfen bir komut yaz!")
