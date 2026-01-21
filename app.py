import streamlit as st
import pandas as pd
import time
from io import BytesIO

# Configuração da página
st.set_page_config(page_title="Classificador Fiscal AI", layout="wide")

# --- HEADER ---
st.title("⚖️ Classificador de Insumos (PIS/COFINS)")
st.markdown("""
Análise técnica de créditos tributários baseada em essencialidade e relevância.
Este ambiente é uma **demonstração (MVP)** e não armazena dados sensíveis.
""")

st.divider()

# --- 1. UPLOAD ---
st.header("1. Upload de Dados")
uploaded_file = st.file_uploader("Selecione o arquivo Excel original", type=["xlsx"])

# --- 2. FILTROS DINÂMICOS ---
st.header("2. Filtros de Pré-processamento")
col_ano, col_cfop, col_status = st.columns(3)

with col_ano:
    st.subheader("📅 Ano")
    all_anos = st.toggle("Selecionar todos os anos", value=False)
    anos_opcoes = ["2020", "2021", "2022", "2023", "2024", "2025"]
    anos_selecionados = st.multiselect("Anos na base:", anos_opcoes, 
                                     default=anos_opcoes if all_anos else ["2025"])

with col_cfop:
    st.subheader("📑 CFOP")
    all_cfops = st.toggle("Selecionar todos os CFOPs", value=False)
    cfop_opcoes = ["Sim", "Não"]
    cfop_selecionados = st.multiselect("Permite crédito:", cfop_opcoes, 
                                      default=cfop_opcoes if all_cfops else ["Sim"])

with col_status:
    st.subheader("🔍 Situação")
    all_status = st.toggle("Selecionar todos os status", value=False)
    status_opcoes = ["Sem Crédito", "Com Crédito", "Somente ICMS"]
    status_selecionados = st.multiselect("Filtrar por status:", status_opcoes, 
                                        default=status_opcoes if all_status else ["Sem Crédito", "Somente ICMS"])

# --- 3. CONFIGURAÇÃO DE PROMPTS (BOXES MAIS VISÍVEIS) ---
st.divider()
st.header("3. Configuração da Inteligência Artificial")

# Usando colunas para dar destaque e espaço aos boxes de texto
col_sys, col_cat = st.columns(2)

with col_sys:
    st.info("**Personalidade da IA (System Prompt)**")
    prompt_system = st.text_area(
        label="Defina o papel do especialista:",
        value= """Você é um advogado especialista em tributação de PIS e COFINS.
            Você está analisando a cadeia de produção da empresa Multiway Indústria de Infraestrutura Ltda, a qual é indústria de manufatura e serviços de infraestrutura, atuante na fabricação de estruturas metálicas, componentes eletrônicos, equipamentos de telecomunicação, sistemas de energia solar, refrigeração, ventilação e automação industrial, além da prestação de serviços de instalação, manutenção e reparo desses equipamentos.

            O objetivo é classificar todos os dispêndios incorridos pela empresa ao longo do seu processo produtivo.
            Essa classificação servirá como parâmetro para análise da viabilidade de apropriação de créditos de PIS e COFINS, conforme o entendimento consolidado pelo STJ, que ampliou o conceito de insumo — autorizando as empresas a se apropriarem de créditos sobre todas as despesas vinculadas ao processo produtivo.

            Portanto, como especialista, você deverá indicar a categoria do produto ou serviço analisado, considerando o papel que ele desempenha dentro do processo produtivo da Multiway.
            Utilize seus conhecimentos em legislação tributária aplicada ao PIS e à COFINS, com foco no setor industrial e de infraestrutura elétrica e metálica, para responder.
            """,
        height=300, # Aumentei a altura para ficar bem visível
        help="Aqui você define o tom e a expertise que a IA deve simular."
    )

with col_cat:
    st.success("**Configuração de Dados (Descrição de Categorias)**")
    prompt_human = st.text_area(
        label="Instruções de formatação e categorias:",
        value="""As classificações devem se ater às seguintes categorias:  
            -'refeicao': (itens alimentícios avulsos como água, coca-cola, suco, marmitex, bebidas lácteas, café, frutas e bolos e planos de compras de alimentos e bedidas, etc. refeições corporativas não se enquadram nesta categoria)
            -'refeicao corporativa': (expressões obvias da refeição completa. Por exemplo: Café da manhã, Café da manhã corporativo, brunch, brunch corporativo, almoço, almoço corporativo, café da tarde, café da tarde corporativo, jantar, jantar corporativo, ceia, ceia corporativa. Pacotes de bebidas e alimentos (pão de queijo, fruta, bala, biscoito, etc.) avulsos NÃO se enquadram nesta categoria.)            
            -'pecas e equipamentos' (ex: broca, bucha, parafuso, chave de fenda, chave de boca, chave de roda, pneu, mola, seringas, anel, pino, motores, polias, correias, inversora, trocadores de calor, industriais, motor, retentor, cabo de aço, alicate, tubos, peças, lampadas etc.),
            -'epi': (ex: mascaras, botinas, luva de mão, capacete, avental, óculos, macacão, calças e coletes com refletor. NÃO SÃO IGUAIS A UNIFORMES. EPIs são equipamentos para segurança. Não inclua EPCs, equipamentos de produção coletiva como extintores, alarmes, etc.), 
            -'combustiveis e lubrificantes': (diesel, gasolina, etanol, gás GLP, graxa, lubrificante, desengripantes, óleos de motor, etc.), 
            -'administrativo': (materiais de escritório, cabos HDMIs, notebooks, ipads, celulares, monitores, cabos de rede,  sabonete, grampeador, revistas, anúncios, teclados de computador, xicaras, caderno, bloco de notas, mochila ,bancada de trabalho, ações de marketing, itens de informática, EPCs, etc.),
            -'uniforme': (vestimentas que não são EPIs, que são utilizadas pelo setor administrativo da empresa - que não está vinculado a produção, como camisetas, calças, sapatos, etc.), 
            -'embalagem': (embalagens diversas como pacotes de armazenamento, caixas de transporte, etc)
            -'energia eletrica': (energia elétrica consumida e contratada - eletrecidade. LAMPADAS NAO SAO ENERGIA ELETRICA. SÃO PEÇAS E EQUIPAMENTOS. O MESMO SERVE PARA TOMADAS E FIOS.),
            -'limpeza': (detergente, sabão, pano para limpeza, águarrais, tinner, solvente, desinfetante, etc.),
            -'material de construcao': (tintas, telha, cimento, verniz ,etc. Chapas de aço, barras de ferro e similares NÃO SÃO materiais de construção, são peças e equipamentos.),
        NÃO CRIE novas categorias, se atenha as existentes.
        retorne os valores sempre minúsculo e sem acentuação. caracteres como 'ç' devem ser 'c'.
        A codificação deve ser UTF-8.""",
        height=300, # Mesma altura para manter simetria
        help="Aqui você insere as regras de negócio e a lista de categorias que a IA pode usar."
    )

# --- 4. PROCESSAMENTO MOCK ---
st.divider()
if st.button("🚀 Iniciar Processamento AI", type="primary", use_container_width=True):
    # Simulação de processamento
    with st.status("Executando análise fiscal...", expanded=True) as status:
        st.write("Validando filtros aplicados...")
        time.sleep(1)
        st.write("Cruzando descrições com NCM...")
        time.sleep(1)
        st.write("Consultando LLM com os prompts configurados...")
        
        progress_bar = st.progress(0)
        for i in range(100):
            time.sleep(0.01)
            progress_bar.progress(i + 1)
            
        status.update(label="Análise finalizada!", state="complete", expanded=False)
    
    st.balloons()

    # Gerando o Excel Mock
    mock_data = pd.DataFrame({
        'id': [101, 102],
        'Item': ['Botina de Segurança', 'Refeição Industrial'],
        'Categoria_IA': ['epi', 'refeicao_corporativa'],
        'Credito_Sugerido': ['Sim', 'Não']
    })

    def to_excel(df):
        output = BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False, sheet_name='Resultado_IA')
        return output.getvalue()

    st.download_button(
        label="📥 Baixar Resultado da Classificação (.xlsx)",
        data=to_excel(mock_data),
        file_name="resultado_classificacao_ai.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )