import streamlit as st
import pandas as pd
import io
import plotly.express as px
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

st.set_page_config(page_title="Comparativo Executivo B.I. - Filiais", page_icon="🏢", layout="wide")

st.title("🏢 Análise Financeira")
st.markdown("`Versão Executiva MoM BI 1.3` — Análise Financeiro Real")

# ==========================================
# FUNÇÕES DE LEITURA E ORDENAÇÃO CRONOLÓGICA
# ==========================================
MAPA_MESES = {
    "jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
    "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12
}

def chave_ordenacao_mes(mes_str):
    """Converte 'Abr/2026' ou 'Abr/26' para inteiro AAAAMM para ordenação cronológica real."""
    try:
        partes = str(mes_str).strip().lower().split("/")
        mes_num = MAPA_MESES.get(partes[0][:3], 0)
        ano_num = int(partes[1])
        if ano_num < 100:
            ano_num += 2000
        return ano_num * 100 + mes_num
    except:
        return 0

def fmt_moeda(val):
    return f"R$ {val:,.2f}"

def fmt_valor_metrica(val, is_moeda):
    return f"R$ {val:,.2f}" if is_moeda else f"{val:,.2f} h"

@st.cache_data
def carregar_planilha_bi(file_bytes):
    df_preview = pd.read_excel(io.BytesIO(file_bytes), nrows=10, header=None)
    header_row = 0
    for idx, row in df_preview.iterrows():
        valores_linha = [str(v).strip() for v in row.values]
        if "Filial" in valores_linha and "Mês/Ano" in valores_linha:
            header_row = idx
            break

    df = pd.read_excel(io.BytesIO(file_bytes), skiprows=header_row)
    df.columns = [str(c).strip() for c in df.columns]

    df = df.dropna(subset=["Filial", "Mês/Ano", "Descrição"]).copy()
    df = df[~df["Filial"].astype(str).str.upper().str.contains("TOTAL")].copy()

    df["Codigo"] = df["Codigo"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
    df["Descrição"] = df["Descrição"].astype(str).str.strip()
    df["Filial"] = df["Filial"].astype(str).str.strip()
    df["Mês/Ano"] = df["Mês/Ano"].astype(str).str.strip()

    if "Area" in df.columns:
        df["Area"] = df["Area"].fillna("NÃO INFORMADA").astype(str).str.strip()

    for col_num in ["Ref.", "Valor"]:
        if col_num in df.columns:
            df[col_num] = pd.to_numeric(df[col_num], errors="coerce").fillna(0.0)

    return df

# ==========================================
# PAINEL LATERAL: UPLOAD E FILTROS
# ==========================================
st.sidebar.header("📁 Importação da Base B.I.")
arquivo_bi = st.sidebar.file_uploader("Carregue a planilha extraída do B.I. (.xlsx)", type=["xlsx"])

if arquivo_bi is not None:
    df_raw = carregar_planilha_bi(arquivo_bi.getvalue())

    st.sidebar.markdown("---")
    st.sidebar.header("⚙️ Filtros de Análise")

    # 1. Seleção de Métrica (Padrão: Valor em R$)
    metrica_escolhida = st.sidebar.radio(
        "Métrica Principal de Comparação:",
        options=["Valor (Saldo Financeiro Pago R$)", "Ref. (Horas / Quantidade)"],
        index=0
    )
    is_moeda = "Valor" in metrica_escolhida
    col_metrica = "Valor" if is_moeda else "Ref."
    formato_excel_num = "R$ #,##0.00" if is_moeda else "#,##0.00"
    formato_excel_var = "+R$ #,##0.00;-R$ #,##0.00;R$ 0.00" if is_moeda else "+#,##0.00;-#,##0.00;0.00"

    # 2. Seleção de Filiais
    todas_filiais = sorted(df_raw["Filial"].unique().tolist())
    filiais_selecionadas = st.sidebar.multiselect(
        "Selecione as Filiais:",
        options=todas_filiais,
        default=todas_filiais
    )

    # 3. Seleção de Áreas (opcional)
    if "Area" in df_raw.columns:
        todas_areas = sorted(df_raw["Area"].unique().tolist())
        areas_selecionadas = st.sidebar.multiselect(
            "Filtrar por Área:",
            options=todas_areas,
            default=todas_areas
        )
    else:
        areas_selecionadas = None

    # 4. Seleção de até 5 Meses (ordenados cronologicamente)
    meses_disponiveis = sorted(df_raw["Mês/Ano"].unique().tolist(), key=chave_ordenacao_mes)
    default_meses = meses_disponiveis[-5:] if len(meses_disponiveis) >= 5 else meses_disponiveis

    meses_selecionados = st.sidebar.multiselect(
        "Selecione de 2 a 5 Meses (ordem cronológica):",
        options=meses_disponiveis,
        default=default_meses,
        max_selections=5
    )
    meses_selecionados = sorted(meses_selecionados, key=chave_ordenacao_mes)

    if not filiais_selecionadas:
        st.warning("⚠️ Selecione pelo menos uma Filial no menu lateral.")
        st.stop()

    if len(meses_selecionados) < 2:
        st.warning("⚠️ Selecione pelo menos 2 meses (até 5) no menu lateral para ativar o comparativo.")
        st.stop()

    df_filtrado = df_raw[
        (df_raw["Filial"].isin(filiais_selecionadas)) &
        (df_raw["Mês/Ano"].isin(meses_selecionados))
    ].copy()

    if areas_selecionadas is not None:
        df_filtrado = df_filtrado[df_filtrado["Area"].isin(areas_selecionadas)]

    if df_filtrado.empty:
        st.error("Nenhum registro encontrado para a combinação de filtros selecionada.")
        st.stop()

    # ==========================================
    # PROCESSAMENTO COMPARATIVO (ORDEM CRESCENTE)
    # ==========================================
    mes_anterior = meses_selecionados[-2]
    mes_atual = meses_selecionados[-1]
    rotulo_evolucao = f"{mes_anterior} ➔ {mes_atual}"
    col_var_abs = f"Evolução ({rotulo_evolucao})"

    def classificar_tendencia(diff):
        if diff > 0.05:
            return "▲ Aumentou"
        elif diff < -0.05:
            return "▼ Diminuiu"
        else:
            return "▬ Estável"

    # Matriz Principal: Filial + Evento
    df_pivot_detalhado = df_filtrado.pivot_table(
        index=["Filial", "Codigo", "Descrição"],
        columns="Mês/Ano",
        values=col_metrica,
        aggfunc="sum"
    ).fillna(0.0).reset_index()

    for m in meses_selecionados:
        if m not in df_pivot_detalhado.columns:
            df_pivot_detalhado[m] = 0.0

    df_pivot_detalhado = df_pivot_detalhado[["Filial", "Codigo", "Descrição"] + meses_selecionados]
    df_pivot_detalhado[col_var_abs] = (df_pivot_detalhado[mes_atual] - df_pivot_detalhado[mes_anterior]).round(2)
    var_pct_det = ((df_pivot_detalhado[mes_atual] - df_pivot_detalhado[mes_anterior]) / df_pivot_detalhado[mes_anterior].replace(0, pd.NA)) * 100
    df_pivot_detalhado["Var. %"] = var_pct_det.fillna(0.0).astype(float).round(2)
    df_pivot_detalhado["Tendência"] = df_pivot_detalhado[col_var_abs].apply(classificar_tendencia)

    # Matriz Consolidada por Evento
    df_pivot_eventos = df_filtrado.pivot_table(
        index=["Codigo", "Descrição"],
        columns="Mês/Ano",
        values=col_metrica,
        aggfunc="sum"
    ).fillna(0.0).reset_index()

    for m in meses_selecionados:
        if m not in df_pivot_eventos.columns:
            df_pivot_eventos[m] = 0.0

    df_pivot_eventos = df_pivot_eventos[["Codigo", "Descrição"] + meses_selecionados]
    df_pivot_eventos[col_var_abs] = (df_pivot_eventos[mes_atual] - df_pivot_eventos[mes_anterior]).round(2)
    var_pct_ev = ((df_pivot_eventos[mes_atual] - df_pivot_eventos[mes_anterior]) / df_pivot_eventos[mes_anterior].replace(0, pd.NA)) * 100
    df_pivot_eventos["Var. %"] = var_pct_ev.fillna(0.0).astype(float).round(2)
    df_pivot_eventos["Tendência"] = df_pivot_eventos[col_var_abs].apply(classificar_tendencia)

    # ==========================================
    # KPIs GERAIS (SALDO PAGO NO PERÍODO)
    # ==========================================
    tot_anterior = df_pivot_eventos[mes_anterior].sum()
    tot_atual = df_pivot_eventos[mes_atual].sum()
    diff_geral = tot_atual - tot_anterior
    pct_geral = (diff_geral / tot_anterior * 100) if tot_anterior > 0 else 0.0

    k1, k2, k3 = st.columns(3)
    k1.metric(f"Saldo em {mes_anterior}", fmt_valor_metrica(tot_anterior, is_moeda))
    k2.metric(
        f"Saldo em {mes_atual}",
        fmt_valor_metrica(tot_atual, is_moeda),
        delta=f"{fmt_valor_metrica(diff_geral, is_moeda)} ({pct_geral:+.2f}%)",
        delta_color="inverse"
    )
    k3.metric("Filiais Analisadas", f"{len(filiais_selecionadas)} unidade(s)")

    st.markdown("---")

    # ==========================================
    # 1. DESTAQUES GERAIS (MAIORES ALTAS E QUEDAS POR FILIAL + EVENTO)
    # ==========================================
    st.subheader(f"💡 Destaques Financeiros por Unidade e Evento ({rotulo_evolucao})")

    maiores_aumentos_det = df_pivot_detalhado[df_pivot_detalhado[col_var_abs] > 0].sort_values(by=col_var_abs, ascending=False).head(5)
    maiores_quedas_det = df_pivot_detalhado[df_pivot_detalhado[col_var_abs] < 0].sort_values(by=col_var_abs, ascending=True).head(5)

    c1, c2 = st.columns(2)
    with c1:
        st.error(f"▲ Maiores Aumentos Pontuais ({rotulo_evolucao})")
        if not maiores_aumentos_det.empty:
            for _, row in maiores_aumentos_det.iterrows():
                st.write(
                    f"▲ **{row['Filial']}** | `{row['Descrição']}`: **+{fmt_valor_metrica(row[col_var_abs], is_moeda)}** ({row['Var. %']:+.2f}%) "
                    f"— de {fmt_valor_metrica(row[mes_anterior], is_moeda)} para {fmt_valor_metrica(row[mes_atual], is_moeda)}"
                )
        else:
            st.write("Nenhum aumento relevante registrado.")

    with c2:
        st.success(f"▼ Maiores Reduções Pontuais ({rotulo_evolucao})")
        if not maiores_quedas_det.empty:
            for _, row in maiores_quedas_det.iterrows():
                st.write(
                    f"▼ **{row['Filial']}** | `{row['Descrição']}`: **{fmt_valor_metrica(row[col_var_abs], is_moeda)}** ({row['Var. %']:+.2f}%) "
                    f"— de {fmt_valor_metrica(row[mes_anterior], is_moeda)} para {fmt_valor_metrica(row[mes_atual], is_moeda)}"
                )
        else:
            st.write("Nenhuma redução relevante registrada.")

    st.markdown("---")

    # ==========================================
    # 2. CAPA POR FILIAL: CADA FILIAL COM SEUS EVENTOS SEPARADOS
    # ==========================================
    st.subheader(f"🏢 Raio-X por Filial: Eventos Discriminados ({'Saldo R$' if is_moeda else 'Horas/Ref.'})")
    st.caption("Cada filial apresenta os eventos abertos individualmente com os valores pagos por período, ordenados pela maior evolução.")

    col_cfg_tabela = {
        "Codigo": st.column_config.TextColumn("Cód.", width="small"),
        "Descrição": st.column_config.TextColumn("Evento", width="medium"),
        "Var. %": st.column_config.NumberColumn("Var. %", format="%.2f %%"),
    }
    for m in meses_selecionados + [col_var_abs]:
        col_cfg_tabela[m] = st.column_config.NumberColumn(
            m,
            format="R$ %.2f" if is_moeda else "%.2f"
        )

    for filial in sorted(filiais_selecionadas):
        df_fil = df_pivot_detalhado[df_pivot_detalhado["Filial"] == filial].copy()
        if df_fil.empty:
            continue

        df_fil = df_fil.sort_values(by=col_var_abs, ascending=False)
        df_exibicao = df_fil.drop(columns=["Filial"])
        total_fil_atual = df_fil[mes_atual].sum()
        total_fil_var = df_fil[col_var_abs].sum()

        with st.expander(
            f"📍 FILIAL: {filial}  |  {mes_atual}: {fmt_valor_metrica(total_fil_atual, is_moeda)}  |  "
            f"Saldo {rotulo_evolucao}: {fmt_valor_metrica(total_fil_var, is_moeda)}",
            expanded=True
        ):
            st.dataframe(
                df_exibicao,
                use_container_width=True,
                hide_index=True,
                column_config=col_cfg_tabela
            )

    st.markdown("---")

    # ==========================================
    # 3. GRÁFICO COMPARATIVO POR EVENTO ENTRE FILIAIS
    # ==========================================
    st.subheader("📈 Comparativo Visual por Evento entre as Filiais")
    col_g1, col_g2 = st.columns([1, 2])

    with col_g1:
        evento_sel = st.selectbox("Escolha o Evento para comparar as filiais:", df_pivot_eventos["Descrição"].unique())
        df_ev_filtrado = df_pivot_detalhado[df_pivot_detalhado["Descrição"] == evento_sel].sort_values(by=mes_atual, ascending=True)

        max_val_ev = df_ev_filtrado[mes_atual].max() * 1.25 if not df_ev_filtrado.empty else 10
        text_tmpl = "R$ %{text:,.2f}" if is_moeda else "%{text:,.2f}"

        fig_bar_ev = px.bar(
            df_ev_filtrado,
            x=mes_atual,
            y="Filial",
            orientation="h",
            text=mes_atual,
            color=col_var_abs,
            color_continuous_scale=["#1E8449", "#EAECEE", "#C0392B"],
            title=f"{evento_sel} em {mes_atual} ({'R$' if is_moeda else 'Ref.'})"
        )
        fig_bar_ev.update_traces(texttemplate=text_tmpl, textposition="outside")
        fig_bar_ev.update_xaxes(range=[0, max_val_ev])
        st.plotly_chart(fig_bar_ev, use_container_width=True)

    with col_g2:
        df_curva = df_filtrado[df_filtrado["Descrição"] == evento_sel].groupby(["Mês/Ano", "Filial"], as_index=False)[col_metrica].sum()
        df_curva["ordem"] = df_curva["Mês/Ano"].apply(chave_ordenacao_mes)
        df_curva = df_curva.sort_values("ordem")

        fig_linha = px.line(
            df_curva,
            x="Mês/Ano",
            y=col_metrica,
            color="Filial",
            markers=True,
            title=f"Evolução Mensal: {evento_sel} por Filial"
        )
        st.plotly_chart(fig_linha, use_container_width=True)

    # ==========================================
    # GERAÇÃO DO EXCEL EXECUTIVO (3 ABAS)
    # ==========================================
    buffer = io.BytesIO()
    wb = openpyxl.Workbook()

    NAVY_DARK = "1B365D"
    BLUE_HEADER = "2C4D75"
    SUBHEADER_FILIAL = "D9E1F2"
    RED_SOFT = "FADBD8"
    RED_TEXT = "78281F"
    GREEN_SOFT = "D4EFDF"
    GREEN_TEXT = "145A32"
    GRAY_SOFT = "E5E7E9"
    GRAY_TEXT = "515A5A"
    BORDER_COLOR = "D0D7DE"

    font_title = Font(name="Segoe UI", size=15, bold=True, color=NAVY_DARK)
    font_subtitle = Font(name="Segoe UI", size=10, italic=True, color="555555")
    font_filial_banner = Font(name="Segoe UI", size=11, bold=True, color=NAVY_DARK)
    font_head = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    font_cell = Font(name="Segoe UI", size=10)

    font_red = Font(name="Segoe UI", size=10, bold=True, color=RED_TEXT)
    font_green = Font(name="Segoe UI", size=10, bold=True, color=GREEN_TEXT)
    font_gray = Font(name="Segoe UI", size=10, bold=True, color=GRAY_TEXT)

    fill_red = PatternFill(start_color=RED_SOFT, end_color=RED_SOFT, fill_type="solid")
    fill_green = PatternFill(start_color=GREEN_SOFT, end_color=GREEN_SOFT, fill_type="solid")
    fill_gray = PatternFill(start_color=GRAY_SOFT, end_color=GRAY_SOFT, fill_type="solid")
    fill_header = PatternFill(start_color=BLUE_HEADER, end_color=BLUE_HEADER, fill_type="solid")
    fill_filial = PatternFill(start_color=SUBHEADER_FILIAL, end_color=SUBHEADER_FILIAL, fill_type="solid")

    border_light = Border(
        left=Side(style="thin", color=BORDER_COLOR),
        right=Side(style="thin", color=BORDER_COLOR),
        top=Side(style="thin", color=BORDER_COLOR),
        bottom=Side(style="thin", color=BORDER_COLOR)
    )

    ws_capa = wb.active
    ws_capa.title = "Resumo por Filial e Evento"
    ws_capa.cell(row=2, column=2, value="RELATÓRIO EXECUTIVO B.I. - ANÁLISE POR FILIAL E EVENTO").font = font_title
    ws_capa.cell(row=3, column=2, value=f"Período: {', '.join(meses_selecionados)}  |  Evolução: {rotulo_evolucao}  |  Métrica: {metrica_escolhida}").font = font_subtitle

    curr_r = 5
    colunas_tabela_filial = ["CÓDIGO", "DESCRIÇÃO DO EVENTO"] + meses_selecionados + [col_var_abs, "VAR. %", "TENDÊNCIA"]
    num_cols = len(colunas_tabela_filial)

    for filial in sorted(filiais_selecionadas):
        df_fil = df_pivot_detalhado[df_pivot_detalhado["Filial"] == filial].sort_values(by=col_var_abs, ascending=False)
        if df_fil.empty:
            continue

        ws_capa.merge_cells(start_row=curr_r, start_column=2, end_row=curr_r, end_column=1 + num_cols)
        cell_banner = ws_capa.cell(row=curr_r, column=2, value=f"📍 FILIAL: {filial}")
        cell_banner.font = font_filial_banner
        cell_banner.alignment = Alignment(horizontal="left", vertical="center")
        for c_i in range(2, 2 + num_cols):
            ws_capa.cell(row=curr_r, column=c_i).fill = fill_filial
            ws_capa.cell(row=curr_r, column=c_i).border = border_light
        ws_capa.row_dimensions[curr_r].height = 24
        curr_r += 1

        for idx, h in enumerate(colunas_tabela_filial, start=2):
            c_head = ws_capa.cell(row=curr_r, column=idx, value=h)
            c_head.fill = fill_header
            c_head.font = font_head
            c_head.alignment = Alignment(horizontal="center", vertical="center")
        curr_r += 1

        for _, r in df_fil.iterrows():
            vals_linha = [r["Codigo"], r["Descrição"]] + [r[m] for m in meses_selecionados] + [r[col_var_abs], r["Var. %"], r["Tendência"]]
            for idx, val in enumerate(vals_linha, start=2):
                cell = ws_capa.cell(row=curr_r, column=idx, value=val)
                cell.font = font_cell
                cell.border = border_light
                col_nome = colunas_tabela_filial[idx - 2]

                if col_nome == "CÓDIGO":
                    cell.alignment = Alignment(horizontal="center")
                elif col_nome in meses_selecionados:
                    cell.number_format = formato_excel_num
                elif col_nome == col_var_abs:
                    cell.number_format = formato_excel_var
                    if val > 0.05:
                        cell.fill = fill_red
                        cell.font = font_red
                    elif val < -0.05:
                        cell.fill = fill_green
                        cell.font = font_green
                elif col_nome == "VAR. %":
                    cell.value = val / 100.0
                    cell.number_format = "+0.00%;-0.00%;0.00%"
                elif col_nome == "TENDÊNCIA":
                    cell.alignment = Alignment(horizontal="center")
                    if "Aumentou" in str(val):
                        cell.fill = fill_red
                        cell.font = font_red
                    elif "Diminuiu" in str(val):
                        cell.fill = fill_green
                        cell.font = font_green
                    else:
                        cell.fill = fill_gray
                        cell.font = font_gray
            curr_r += 1

        curr_r += 2

    ws_capa.column_dimensions["A"].width = 3
    ws_capa.column_dimensions["B"].width = 11
    ws_capa.column_dimensions["C"].width = 32
    for c_i in range(4, 2 + num_cols):
        ws_capa.column_dimensions[get_column_letter(c_i)].width = 18

    def formatar_aba_matriz(ws, df_tabela, colunas_numericas):
        headers = list(df_tabela.columns)
        for c_idx, h in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=c_idx, value=h)
            cell.fill = fill_header
            cell.font = font_head
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for r_idx, r_data in enumerate(df_tabela.values, start=2):
            for c_idx, val in enumerate(r_data, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.font = font_cell
                cell.border = border_light
                col_name = headers[c_idx - 1]

                if col_name in colunas_numericas:
                    cell.number_format = formato_excel_num
                elif col_name == "Var. %":
                    cell.value = val / 100.0
                    cell.number_format = "+0.00%;-0.00%;0.00%"
                elif col_name == "Codigo":
                    cell.alignment = Alignment(horizontal="center")
                elif col_name == "Tendência":
                    cell.alignment = Alignment(horizontal="center")
                    if "Aumentou" in str(val):
                        cell.fill = fill_red
                        cell.font = font_red
                    elif "Diminuiu" in str(val):
                        cell.fill = fill_green
                        cell.font = font_green
                    else:
                        cell.fill = fill_gray
                        cell.font = font_gray

        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            col_letter = get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    ws_det = wb.create_sheet(title="Base Matriz Filial x Evento")
    formatar_aba_matriz(ws_det, df_pivot_detalhado, meses_selecionados + [col_var_abs])

    ws_ev = wb.create_sheet(title="Consolidado Geral Eventos")
    formatar_aba_matriz(ws_ev, df_pivot_eventos, meses_selecionados + [col_var_abs])

    wb.save(buffer)

    st.sidebar.markdown("---")
    st.sidebar.success("🎉 Relatório B.I. Pronto!")
    st.sidebar.download_button(
        label="📥 Baixar Relatório Executivo B.I. (.XLSX)",
        data=buffer.getvalue(),
        file_name=f"Comparativo_BI_Filiais_{mes_anterior}_para_{mes_atual}.xlsx".replace("/", "-"),
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
else:
    st.info("👈 Utilize o menu lateral para carregar a planilha extraída do B.I. Central (.xlsx).")
