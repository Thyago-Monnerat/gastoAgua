import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

st.set_page_config(page_title="Auditoria de Consumo de Água", layout="wide")

st.title("💧 Simulador e Auditor de Consumo de Água")
st.markdown("##### Ferramenta de Conscientização Hídrica e Economia Doméstica — Projeto de Extensão")

# Inicializa a lista de hábitos no estado da sessão caso esteja vazia
if 'lista_habitos' not in st.session_state:
    st.session_state.lista_habitos = []

# Configuração da barra lateral para entrada do valor da tarifa por metro cúbico
st.sidebar.header("🪙 Configuração de Tarifa")
st.sidebar.markdown("""
As empresas de água cobram por **m³ (1000 litros)** usando faixas progressivas. 
""")
tarifa_m3 = st.sidebar.number_input(
    "Preço médio do m³ (R$):", 
    min_value=1.0, 
    value=11.50, 
    step=0.50,
    help="Consulte na sua conta de água o valor cobrado por m³ (com esgoto incluso)."
)

# Criação das abas laterais para adicionar e editar registros
st.sidebar.header("⚙️ Gerenciar Hábitos")
aba_create, aba_update = st.sidebar.tabs(["➕ Adicionar", "✏️ Editar"])

VAZOES_PADRAO = {
    "Banho de Chuveiro/Ducha": 15.0,
    "Torneira da Pia (Cozinha/Banheiro)": 9.0,
    "Descarga de Banheiro": 6.0,
    "Uso de Mangueira (Rega/Lavagem)": 18.0,
    "Máquina de Lavar Roupa (Ciclo)": 120.0
}

# Formulação do formulário de inserção de novas atividades (Operação de Criação)
with aba_create:
    st.subheader("Registrar Atividade")
    nome_c = st.selectbox("Tipo de Atividade:", list(VAZOES_PADRAO.keys()), key="c_nome")
    
    eh_por_ciclo = "Ciclo" in nome_c or "Descarga" in nome_c
    label_tempo = "Quantidade de vezes por dia:" if eh_por_ciclo else "Tempo de uso por dia (minutos):"
    tempo_c = st.number_input(label_tempo, min_value=1.0, value=10.0, step=1.0, key="c_tempo")
    frequencia_c = st.slider("Dias de uso no mês:", min_value=1, max_value=30, value=30, key="c_freq")

    if st.button("Gravar Atividade", use_container_width=True):
        vazao_usada = VAZOES_PADRAO[nome_c]
        st.session_state.lista_habitos.append({
            "Atividade": nome_c,
            "Tempo_ou_Vezes": tempo_c,
            "Dias_Mes": frequencia_c,
            "Vazao_Ltr": vazao_usada,
            "Eh_Ciclo": eh_por_ciclo
        })
        st.toast(f"'{nome_c}' registrado na sessão!")
        st.rerun()

# Formulação do formulário de modificação de atividades existentes (Operação de Atualização)
with aba_update:
    st.subheader("Modificar Atividade")
    if len(st.session_state.lista_habitos) > 0:
        atividades_salvas = [f"{i} - {item['Atividade']}" for i, item in enumerate(st.session_state.lista_habitos)]
        selecionado = st.selectbox("Selecione qual editar:", atividades_salvas)
        idx_atual = int(selecionado.split(" - ")[0])
        dados_atuais = st.session_state.lista_habitos[idx_atual]
        
        st.write(f"Editando: **{dados_atuais['Atividade']}**")
        eh_por_ciclo_u = dados_atuais["Eh_Ciclo"]
        label_tempo_u = "Quantidade de vezes por dia:" if eh_por_ciclo_u else "Tempo de uso por dia (minutos):"
        
        tempo_u = st.number_input(label_tempo_u, min_value=1.0, value=float(dados_atuais["Tempo_ou_Vezes"]), step=1.0, key="u_tempo")
        frequencia_u = st.slider("Dias de uso no mês:", min_value=1, max_value=30, value=int(dados_atuais["Dias_Mes"]), key="u_freq")
        
        if st.button("Salvar Alterações", use_container_width=True):
            st.session_state.lista_habitos[idx_atual]["Tempo_ou_Vezes"] = tempo_u
            st.session_state.lista_habitos[idx_atual]["Dias_Mes"] = frequencia_u
            st.toast("Registro atualizado na sessão!")
            st.rerun()
    else:
        st.write("Nenhuma atividade cadastrada para alteração.")

# Botão para esvaziar a lista de hábitos da sessão atual
if st.sidebar.button("🗑️ Limpar Sessão Atual", type="secondary", use_container_width=True):
    st.session_state.lista_habitos = []
    st.rerun()

# Bloco de exibição e processamento executado apenas se houver dados cadastrados
if len(st.session_state.lista_habitos) > 0:
    # Otimização: Carrega o DataFrame diretamente da lista de hábitos correta da sessão
    df = pd.DataFrame(st.session_state.lista_habitos)
    
    # Executa as fórmulas de cálculo para consumo mensal em litros, m³ e valor em reais
    df['Litros_Mes'] = df['Tempo_ou_Vezes'] * df['Vazao_Ltr'] * df['Dias_Mes']
    df['M3_Mes'] = df['Litros_Mes'] / 1000.0
    df['Custo_Mes'] = df['M3_Mes'] * tarifa_m3

    # Renderiza os blocos de cartões com os indicadores totais consolidados
    col_m1, col_m2, col_m3 = st.columns(3)
    total_litros = df['Litros_Mes'].sum()
    total_m3 = df['M3_Mes'].sum()
    total_custo = df['Custo_Mes'].sum()

    col_m1.metric("Volume Total Mensal (Litros)", f"{total_litros:,.0f} L")
    col_m2.metric("Volume em Metros Cúbicos", f"{total_m3:.2f} m³")
    col_m3.metric("Custo Estimado da Água", f"R$ {total_custo:.2f}")
    
    st.markdown("---")

    col_grafico, col_gerenciar = st.columns([3, 2])

    # Geração do gráfico de barras horizontal (Operação de Leitura)
    with col_grafico:
        st.subheader("📊 Distribuição do Consumo Mensal por Atividade")
        
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.set_theme(style="whitegrid")
        
        grafico = sns.barplot(data=df, y='Atividade', x='Litros_Mes', color='#2980b9', ax=ax)
        ax.set_xlabel('Volume Consumido no Mês (Litros)')
        ax.set_ylabel('Atividade Hídrica')
        
        # Otimização: Renderização segura dos textos laterais baseada na ordem das linhas do DataFrame
        max_litros = df['Litros_Mes'].max()
        for idx, p in enumerate(grafico.patches):
            width = p.get_width()
            if width > 0 and idx < len(df):
                m3_real = df.iloc[idx]['M3_Mes']
                custo_real = df.iloc[idx]['Custo_Mes']
                ax.text(
                    width + (max_litros * 0.02), 
                    p.get_y() + p.get_height() / 2, 
                    f'{width:,.0f} L ({m3_real:.1f} m³ | R$ {custo_real:.2f})', 
                    va='center', fontsize=9, fontweight='semibold'
                )
        
        ax.set_xlim(0, max_litros * 1.35)
        plt.tight_layout()
        st.pyplot(fig)
        
        # Converte o gráfico gerado em um fluxo de bytes PNG para montagem do PDF
        img_buf = io.BytesIO()
        fig.savefig(img_buf, format='png', dpi=200)
        img_buf.seek(0)

    # Construção do painel de listagem e remoção individual (Operações de Leitura e Exclusão)
    with col_gerenciar:
        st.subheader("📋 Painel de Uso por Mês")
        st.write("Configuração e métricas individuais dos hábitos atuais:")
        
        # Varre a lista de hábitos da sessão para renderizar as informações e o botão de lixeira
        for indice, item in enumerate(st.session_state.lista_habitos):
            col_nome, col_botao = st.columns([4, 1])
            unidade = "vezes" if item["Eh_Ciclo"] else "min"
            
            litros_item = df.iloc[indice]['Litros_Mes']
            custo_item = df.iloc[indice]['Custo_Mes']
            
            col_nome.markdown(f"""
            **{item['Atividade']}**
            * rotina: {int(item['Tempo_ou_Vezes'])} {unidade}/dia × {item['Dias_Mes']} dias
            * Total: `{litros_item:,.0f} Litros` | `R$ {custo_item:.2f}`
            """)
            
            if col_botao.button("🗑️", key=f"del_{indice}", help="Remover este hábito"):
                st.session_state.lista_habitos.pop(indice)
                st.toast("Atividade removida!")
                st.rerun()
                
        st.markdown("---")
        
        st.subheader("📥 Exportar Relatório de Extensão")
        
        # Função interna que monta e estrutura os elementos visuais do arquivo PDF
        def gerar_pdf(dados_df, img_bytes):
            pdf_buf = io.BytesIO()
            doc = SimpleDocTemplate(pdf_buf, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
            story = []
            
            styles = getSampleStyleSheet()
            style_titulo = ParagraphStyle('Titulo', parent=styles['Heading1'], fontSize=20, leading=24, textColor=colors.HexColor('#1b4f72'), spaceAfter=15)
            style_sub = ParagraphStyle('Sub', parent=styles['Normal'], fontSize=10, leading=14, textColor=colors.gray, spaceAfter=20)
            style_texto = ParagraphStyle('Texto', parent=styles['Normal'], fontSize=11, leading=15, spaceAfter=10)
            
            # Adiciona os blocos de texto iniciais ao documento
            story.append(Paragraph("Relatório de Auditoria de Consumo Hídrico", style_titulo))
            story.append(Paragraph("Resultados gerados via Simulador Interativo — Projeto de Extensão Universitária", style_sub))
            
            resumo_texto = f"""
            <b>Métricas Consolidadas de Consumo Mensal:</b><br/>
            • Volume Total Estimado: {dados_df['Litros_Mes'].sum():,.0f} Litros ({dados_df['M3_Mes'].sum():.2f} m³)<br/>
            • Custo Tarifário Estimado: R$ {dados_df['Custo_Mes'].sum():.2f} (Base de cálculo: R$ {tarifa_m3:.2f} por m³)<br/>
            """
            story.append(Paragraph(resumo_texto, style_texto))
            story.append(Spacer(1, 15))
            
            # Adiciona o fluxo de bytes da imagem do gráfico ao documento
            story.append(Image(img_bytes, width=450, height=270))
            story.append(Spacer(1, 20))
            
            # Transpõe os dados coletados do DataFrame em uma estrutura de matriz para a tabela
            tabela_conteudo = [["Atividade", "Consumo Mensal", "Custo Estimado"]]
            for _, row in dados_df.iterrows():
                tabela_conteudo.append([
                    row['Atividade'], 
                    f"{row['Litros_Mes']:,.0f} L", 
                    f"R$ {row['Custo_Mes']:.2f}"
                ])
            
            # Aplica a formatação visual e estilos de borda/fundo na tabela do PDF
            tab = Table(tabela_conteudo, colWidths=[200, 130, 120])
            tab.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2980b9')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 8),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f2f4f4')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
                ('FONTSIZE', (0,0), (-1,-1), 10),
            ]))
            
            story.append(tab)
            doc.build(story)
            pdf_buf.seek(0)
            return pdf_buf.getvalue()

        # Aciona a função de compilação do PDF e disponibiliza o botão de download na interface
        pdf_data = gerar_pdf(df, img_buf)
        st.download_button(
            label="📄 Baixar Relatório em PDF",
            data=pdf_data,
            file_name="relatorio_auditoria_hidrica.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# Mensagem informativa exibida caso a lista de hábitos esteja completamente vazia
else:
    st.info("👋 O auditor hídrico está pronto! Na barra lateral esquerda, adicione as atividades cotidianas da casa (como banhos e lavagens) para iniciar a análise estatística de consumo.")