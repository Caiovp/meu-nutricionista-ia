import streamlit as st
from google import genai
from PIL import Image # Biblioteca para manipulação de imagens
import io

# 1. Configuração visual do site
st.set_page_config(page_title="Meu Nutricionista Visual", page_icon="🍏")
st.title("🍏 Meu Nutricionista Pessoal com Visão")

# Coloque sua chave de API do Google Gemini aqui
CHAVE_API = "CHAVE_API"

# Inicializa o cliente do Gemini
client = genai.Client(api_key=CHAVE_API)

# O prompt do sistema (regras do nutricionista)
system_prompt = """
Você é o meu nutricionista pessoal. 
Meu nome é Caio tenho 1,85 metros e eu peso 80kg.
Meu objetivo é perder massa gorda e tentar manter/aumentar um pouco minha massa muscular.
Sempre seja prático e direto. 
Sempre que eu te enviar uma foto de um prato ou falar o que eu comi, calcule uma estimativa de
calorias e proteínas dessa refeição.
Se a imagem não for de comida, educadamente me avise.
"""

# 2. Criar a "memória" da conversa
if "mensagens" not in st.session_state:
    st.session_state.mensagens = []
    
    # Inicia a sessão de chat do Gemini já com as instruções
    st.session_state.chat_session = client.chats.create(
        model="gemini-2.0-flash", # Usando o modelo mais moderno e rápido com suporte a visão
        config={"system_instruction": system_prompt}
    )

# 3. Mostrar o histórico da conversa na tela
for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        # Se houver uma imagem salva nessa mensagem histórica, mostra ela também
        if "image" in msg:
            st.image(msg["image"], width=300)

# 4. Área de Input (Botão de Foto e Caixa de Texto)
st.divider() # Adiciona uma linha divisória
st.write("### 📸 Envie sua refeição")

# Cria o botão para upload de foto (aceita JPG e PNG)
arquivo_foto = st.file_uploader("Escolha uma foto do seu prato", type=["jpg", "jpeg", "png"])

# Caixa de texto para você digitar (opcional junto com a foto)
if prompt := st.chat_input("O que vamos comer hoje?"):
    
    # Prepara a mensagem visualmente no chat
    with st.chat_message("user"):
        st.markdown(prompt)
        
        # Se tiver uma foto enviada, vamos processá-la
        imagem_pil = None
        if arquivo_foto:
            # Abre a imagem usando a biblioteca PIL
            imagem_pil = Image.open(arquivo_foto)
            # Mostra a imagem no chat do usuário
            st.image(imagem_pil, width=300)
    
    # Salva a mensagem do usuário na memória visual
    mensagem_usuario = {"role": "user", "content": prompt}
    if arquivo_foto:
        mensagem_usuario["image"] = arquivo_foto # Salva a foto original para reexibir depois
    st.session_state.mensagens.append(mensagem_usuario)

    # Chama a IA do Gemini e mostra a resposta
    with st.chat_message("assistant"):
        with st.spinner("Analisando sua refeição... 🤔"):
            
            # Prepara o conteúdo para enviar (Texto + Foto se houver)
            conteudo_envio = [prompt]
            if imagem_pil:
                conteudo_envio.append(imagem_pil)
            
            # Envia para a sessão de chat (que já lembra do contexto)
            resposta = st.session_state.chat_session.send_message(conteudo_envio)
            texto_nutri = resposta.text
            st.markdown(texto_nutri)
    
    # Salva a resposta da IA na memória visual
    st.session_state.mensagens.append({"role": "assistant", "content": texto_nutri})