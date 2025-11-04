import streamlit as st
import re
import pandas as pd
from fpdf import FPDF

# =========================================
# CONFIGURAÇÕES INICIAIS
# =========================================
st.set_page_config(page_title="Calculadora Anestésica Odontológica", page_icon="💉")

st.title("💉 Calculadora Anestésica Odontológica")
st.write("""
Aplicativo didático para cálculo da dose máxima segura de anestésicos locais,
com recomendações clínicas baseadas no perfil do paciente e geração de relatório em PDF.
""")

# =========================================
# IDENTIFICAÇÃO
# =========================================
st.header("🪪 Identificação")
aluno = st.text_input("Nome do aluno:")
professor = st.text_input("Nome do professor:")

# =========================================
# ENTRADA DE DADOS
# =========================================
st.header("🧍‍♂️ Dados do Paciente")
peso = st.number_input("Peso do paciente (kg):", min_value=5.0, max_value=200.0, step=0.5, value=70.0)
idade = st.number_input("Idade do paciente (anos):", min_value=1, max_value=100, step=1, value=30)

# =========================================
# CONDIÇÕES CLÍNICAS E MEDICAMENTOS
# =========================================
st.header("🧬 Condições Clínicas e Medicamentos")
opcoes_condicoes = [
    "Nenhuma",
    "Hipertensão / Cardiopatia",
    "Diabetes",
    "Gestante (2º trimestre)",
    "Uso de betabloqueador",
    "Uso de antidepressivo tricíclico",
    "Hepatopatia / Insuficiência renal",
    "Idoso (>65 anos)"
]
condicoes = st.multiselect("Selecione uma ou mais condições clínicas ou medicamentos em uso:", opcoes_condicoes)

# =========================================
# RECOMENDAÇÕES AUTOMÁTICAS
# =========================================
st.subheader("💊 Recomendações Clínicas Automáticas")

anestesico_recomendado = "Lidocaína 2% com epinefrina 1:100.000"
ajuste_dose = 1.0

if "Hipertensão / Cardiopatia" in condicoes or "Uso de betabloqueador" in condicoes:
    anestesico_recomendado = "Lidocaína 2% sem vasoconstritor (ou prilocaína com felipressina)"
    ajuste_dose = 0.7

if "Diabetes" in condicoes:
    anestesico_recomendado = "Lidocaína 2% com epinefrina 1:200.000"
    ajuste_dose = 0.8

if "Gestante (2º trimestre)" in condicoes:
    anestesico_recomendado = "Lidocaína 2% sem vasoconstritor"
    ajuste_dose = 0.8

if "Hepatopatia / Insuficiência renal" in condicoes:
    anestesico_recomendado = "Articaína 4% com epinefrina 1:200.000 (evitar mepivacaína e bupivacaína)"
    ajuste_dose = 0.6

if "Uso de antidepressivo tricíclico" in condicoes:
    anestesico_recomendado = "Lidocaína 2% sem vasoconstritor"
    ajuste_dose = 0.7

if "Idoso (>65 anos)" in condicoes:
    ajuste_dose = 0.85

st.write(f"**Anestésico recomendado:** {anestesico_recomendado}")
st.write(f"**Ajuste de dose sugerido:** {int(ajuste_dose * 100)}% da dose máxima habitual.")

# =========================================
# TABELA DE DOSES MÁXIMAS HABITUAIS
# =========================================
st.subheader("📊 Tabela de Doses Máximas Habitual (Adultos Saudáveis)")

tabela = pd.DataFrame({
    "Anestésico Local": [
        "Lidocaína 2% com vasoconstritor",
        "Mepivacaína 2% sem vasoconstritor",
        "Articaína 4% com epinefrina 1:100.000 ou 1:200.000",
        "Prilocaína 3% sem vasoconstritor",
        "Bupivacaína 0,5% com epinefrina"
    ],
    "Concentração": ["20 mg/mL", "20 mg/mL", "40 mg/mL", "30 mg/mL", "5 mg/mL"],
    "Dose Máxima (mg/kg)": [7, 4.4, 7, 6, 2],
    "Dose Máxima Absoluta (mg)": [500, 300, 500, 400, 90],
    "Equivalente em Tubetes (1,8 mL)": ["≈13", "≈8", "≈6–7", "≈8–9", "≈5"]
})

st.dataframe(tabela, hide_index=True)

# =========================================
# SELEÇÃO DO ANESTÉSICO PARA CÁLCULO
# =========================================
st.subheader("🧪 Escolha o anestésico para cálculo da dose")
anestesico = st.selectbox("Selecione o anestésico local:", tabela["Anestésico Local"])

# Extrair parâmetros
linha = tabela[tabela["Anestésico Local"] == anestesico].iloc[0]
mg_por_kg = linha["Dose Máxima (mg/kg)"]
dose_max_absoluta = linha["Dose Máxima Absoluta (mg)"]

# =========================================
# CÁLCULO DA DOSE
# =========================================
st.subheader("🧮 Cálculo da Dose Máxima Segura")

dose_total_mg = mg_por_kg * peso * ajuste_dose
dose_segura = min(dose_total_mg, dose_max_absoluta * ajuste_dose)
mg_por_ml = float(re.search(r"(\d+)", linha["Concentração"]).group(1))
mg_por_tubete = mg_por_ml * 1.8
tubetes_max = dose_segura / mg_por_tubete

# =========================================
# RESULTADOS
# =========================================
st.markdown("---")
st.markdown("### 📘 Resultado Final")

col1, col2 = st.columns(2)
with col1:
    st.metric("Dose total calculada (mg)", round(dose_segura, 1))
with col2:
    st.metric("Número máximo de tubetes", round(tubetes_max, 1))

# =========================================
# INTERPRETAÇÃO CLÍNICA (modo professor)
# =========================================
st.markdown("---")
st.subheader("🧩 Interpretação Didática (Modo Professor)")
st.write(f"""
- **Aluno:** {aluno or "Não informado"}  
- **Professor:** {professor or "Não informado"}  
- **Peso do paciente:** {peso} kg  
- **Idade:** {idade} anos  
- **Condições clínicas:** {', '.join(condicoes) if condicoes else 'Nenhuma'}  
- **Anestésico escolhido:** {anestesico}  
- **Anestésico recomendado:** {anestesico_recomendado}  
- **Fator de ajuste:** {int(ajuste_dose * 100)}%  
- **Limite absoluto:** {dose_max_absoluta} mg  
- **Resultado:** {round(tubetes_max, 1)} tubetes é o limite seguro com base nas condições clínicas.
""")
st.success("✅ Utilize essa dose como referência clínica segura ajustada às condições do paciente.")

# =========================================
# GERAR RELATÓRIO EM PDF
# =========================================
st.markdown("---")
st.subheader("📄 Gerar Relatório")

if st.button("Gerar Relatório em PDF"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, "Relatório de Cálculo Anestésico Odontológico", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Arial", "", 12)
    pdf.cell(200, 10, f"Aluno: {aluno or 'Não informado'}", ln=True)
    pdf.cell(200, 10, f"Professor: {professor or 'Não informado'}", ln=True)
    pdf.ln(5)
    pdf.cell(200, 10, f"Peso: {peso} kg", ln=True)
    pdf.cell(200, 10, f"Idade: {idade} anos", ln=True)
    pdf.cell(200, 10, f"Condições clínicas: {', '.join(condicoes) if condicoes else 'Nenhuma'}", ln=True)
    pdf.cell(200, 10, f"Anestésico selecionado: {anestesico}", ln=True)
    pdf.cell(200, 10, f"Anestésico recomendado: {anestesico_recomendado}", ln=True)
    pdf.cell(200, 10, f"Ajuste de dose: {int(ajuste_dose * 100)}%", ln=True)
    pdf.cell(200, 10, f"Dose segura (mg): {round(dose_segura, 1)}", ln=True)
    pdf.cell(200, 10, f"Número máximo de tubetes: {round(tubetes_max, 1)}", ln=True)

    pdf.ln(10)
    pdf.set_font("Arial", "I", 11)
    pdf.multi_cell(0, 10, "Observação: Este cálculo é uma estimativa para fins clínicos e educacionais. "
                          "O julgamento profissional e a segurança do paciente devem sempre prevalecer.")
    pdf.output("relatorio_anestesico.pdf")

    with open("relatorio_anestesico.pdf", "rb") as f:
        st.download_button("📥 Baixar Relatório PDF", f, file_name="relatorio_anestesico.pdf", mime="application/pdf")
