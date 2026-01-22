import streamlit as st
import pandas as pd
from datetime import datetime, time

# Inicializar session_state
if "asignaturas_data" not in st.session_state:
    st.session_state.asignaturas_data = pd.DataFrame(
        columns=['Nombre', 'Código', 'Fecha Registro', 'Hora Inicio', 'Hora Final', 'Aula', 'Maestro', 'Campus']
    )

if "form_key" not in st.session_state:
    st.session_state.form_key = 0

if "filtro_campus" not in st.session_state:
    st.session_state.filtro_campus = "Todos"

# Campus disponibles
CAMPUS_OPTIONS = ["Choluteca", "Tegucigalpa", "San Pedro Sula", "Roatán"]

st.title("📚 Registro de Asignaturas")

# Tabs para diferentes funciones
tab1, tab2, tab3 = st.tabs(["Agregar", "Ver", "Administrar"])

# TAB 1: AGREGAR ASIGNATURA
with tab1:
    st.subheader("Agregar Nueva Asignatura")
    
    with st.form("formulario_asignatura", clear_on_submit=False):
        col1, col2 = st.columns(2)
        
        with col1:
            nombre = st.text_input("Nombre", key=f"nombre_{st.session_state.form_key}")
            codigo = st.text_input("Código", key=f"codigo_{st.session_state.form_key}")
            fecha_registro = st.date_input("Fecha de Registro", key=f"fecha_{st.session_state.form_key}")
        
        with col2:
            hora_inicio = st.time_input("Hora Inicio", key=f"h_inicio_{st.session_state.form_key}")
            hora_final = st.time_input("Hora Final", key=f"h_final_{st.session_state.form_key}")
            aula = st.text_input("Aula", key=f"aula_{st.session_state.form_key}")
        
        col3, col4 = st.columns(2)
        with col3:
            maestro = st.text_input("Maestro", key=f"maestro_{st.session_state.form_key}")
        
        with col4:
            campus = st.selectbox("Campus", CAMPUS_OPTIONS, key=f"campus_{st.session_state.form_key}")
        
        agregar_button = st.form_submit_button("Agregar")
        
        if agregar_button:
            if nombre.strip() and codigo.strip() and maestro.strip() and aula.strip():
                nueva_fila = {
                    'Nombre': nombre,
                    'Código': codigo,
                    'Fecha Registro': fecha_registro.strftime("%d/%m/%Y"),
                    'Hora Inicio': hora_inicio.strftime("%H:%M"),
                    'Hora Final': hora_final.strftime("%H:%M"),
                    'Aula': aula,
                    'Maestro': maestro,
                    'Campus': campus
                }
                
                st.session_state.asignaturas_data = pd.concat(
                    [st.session_state.asignaturas_data,
                     pd.DataFrame([nueva_fila])],
                    ignore_index=True
                )
                st.session_state.form_key += 1
                st.success(f"Asignatura '{nombre}' registrada")
                st.rerun()
            else:
                st.warning("Por favor completa todos los campos")

# TAB 2: VER REGISTROS
with tab2:
    st.subheader("Registros")
    
    col_filter1, col_filter2 = st.columns(2)
    
    with col_filter1:
        filtro_campus_actual = st.selectbox(
            "Filtrar por Campus",
            ["Todos"] + CAMPUS_OPTIONS,
            key="filtro_campus_select"
        )
    
    with col_filter2:
        buscar_texto = st.text_input("Buscar por nombre o código", key="buscar_texto")
    
    # Aplicar filtros
    df_filtered = st.session_state.asignaturas_data.copy()
    
    if filtro_campus_actual != "Todos":
        df_filtered = df_filtered[df_filtered['Campus'] == filtro_campus_actual]
    
    if buscar_texto:
        df_filtered = df_filtered[
            df_filtered['Nombre'].str.contains(buscar_texto, case=False, na=False) |
            df_filtered['Código'].str.contains(buscar_texto, case=False, na=False)
        ]
    
    # Mostrar tabla
    if len(df_filtered) > 0:
        st.dataframe(df_filtered, use_container_width=True, hide_index=True)
        
        # Resumen por campus
        st.subheader("Resumen por Campus")
        resumen = df_filtered.groupby('Campus').size().reset_index(name='Total Asignaturas')
        st.table(resumen)
        
        st.metric("Total", len(df_filtered))
    else:
        st.info("No hay registros")

# TAB 3: ADMINISTRAR
with tab3:
    st.subheader("Administrar")
    
    if len(st.session_state.asignaturas_data) > 0:
        col_edit1, col_edit2 = st.columns(2)
        
        with col_edit1:
            st.write("**Editar**")
            indice_editar = st.number_input(
                "Selecciona el registro a editar",
                min_value=0,
                max_value=len(st.session_state.asignaturas_data) - 1,
                key="indice_editar"
            )
            
            registro_seleccionado = st.session_state.asignaturas_data.iloc[indice_editar]
            
            with st.form("formulario_editar"):
                nombre_edit = st.text_input("Nombre", value=registro_seleccionado['Nombre'])
                codigo_edit = st.text_input("Código", value=registro_seleccionado['Código'])
                maestro_edit = st.text_input("Maestro", value=registro_seleccionado['Maestro'])
                aula_edit = st.text_input("Aula", value=registro_seleccionado['Aula'])
                campus_edit = st.selectbox(
                    "Campus",
                    CAMPUS_OPTIONS,
                    index=CAMPUS_OPTIONS.index(registro_seleccionado['Campus'])
                )
                
                if st.form_submit_button("Guardar"):
                    st.session_state.asignaturas_data.at[indice_editar, 'Nombre'] = nombre_edit
                    st.session_state.asignaturas_data.at[indice_editar, 'Código'] = codigo_edit
                    st.session_state.asignaturas_data.at[indice_editar, 'Maestro'] = maestro_edit
                    st.session_state.asignaturas_data.at[indice_editar, 'Aula'] = aula_edit
                    st.session_state.asignaturas_data.at[indice_editar, 'Campus'] = campus_edit
                    st.success("Cambios guardados")
                    st.rerun()
        
        with col_edit2:
            st.write("**Eliminar**")
            indice_eliminar = st.number_input(
                "Selecciona el registro a eliminar",
                min_value=0,
                max_value=len(st.session_state.asignaturas_data) - 1,
                key="indice_eliminar"
            )
            
            registro_a_eliminar = st.session_state.asignaturas_data.iloc[indice_eliminar]
            st.warning(f"{registro_a_eliminar['Nombre']} ({registro_a_eliminar['Código']})")
            
            if st.button("Eliminar"):
                st.session_state.asignaturas_data = st.session_state.asignaturas_data.drop(indice_eliminar).reset_index(drop=True)
                st.success("Eliminado")
                st.rerun()
        
        # Mostrar tabla completa
        st.subheader("Todos los Registros")
        st.dataframe(st.session_state.asignaturas_data, use_container_width=True, hide_index=True)
    else:
        st.info("No hay registros")
