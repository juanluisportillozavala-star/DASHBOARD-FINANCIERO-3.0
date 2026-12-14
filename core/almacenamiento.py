"""
core/almacenamiento.py
======================
Persistencia de los datos del dashboard en Supabase.

Guarda el DataFrame ya procesado (en formato JSON, el mismo que usa df-store)
en una sola fila de una tabla de Supabase, y lo vuelve a leer cuando alguien
entra a la página, para que los datos aparezcan sin necesidad de volver a subir
los archivos.

Configuración (variables de entorno en Render):
    SUPABASE_URL    URL del proyecto de Supabase (https://xxxx.supabase.co)
    SUPABASE_KEY    Llave de servicio (service_role) del proyecto
    SUPABASE_TABLA  (opcional) nombre de la tabla; por defecto 'dashboard_datos'

Si las variables no están configuradas o Supabase no responde, las funciones
fallan en silencio (devuelven None/False) y el dashboard sigue funcionando en
modo temporal (cada quien sube sus archivos en su sesión).
"""

import os

# Identificador de la única fila donde se guarda el conjunto de datos vigente.
_ID_FILA = 'dashboard'

_SUPABASE_URL  = os.environ.get('SUPABASE_URL')
_SUPABASE_KEY  = os.environ.get('SUPABASE_KEY')
_SUPABASE_TABLA = os.environ.get('SUPABASE_TABLA', 'dashboard_datos')


def _cliente():
    """Devuelve un cliente de Supabase, o None si no está configurado."""
    if not (_SUPABASE_URL and _SUPABASE_KEY):
        return None
    try:
        from supabase import create_client
        return create_client(_SUPABASE_URL, _SUPABASE_KEY)
    except Exception as e:
        print(f"[almacenamiento] No se pudo crear el cliente de Supabase: {e}")
        return None


def supabase_configurado():
    """True si hay credenciales de Supabase disponibles."""
    return bool(_SUPABASE_URL and _SUPABASE_KEY)


def guardar_datos(df_json):
    """
    Guarda (reemplaza) el conjunto de datos vigente en Supabase.

    df_json: string JSON del DataFrame (df.to_json(orient='split')).
    Devuelve True si se guardó, False si no.
    """
    cli = _cliente()
    if cli is None or not df_json:
        return False
    try:
        cli.table(_SUPABASE_TABLA).upsert({
            'id': _ID_FILA,
            'datos': df_json,
        }).execute()
        return True
    except Exception as e:
        print(f"[almacenamiento] Error al guardar en Supabase: {e}")
        return False


def cargar_datos():
    """
    Lee el conjunto de datos vigente desde Supabase.

    Devuelve el string JSON del DataFrame, o None si no hay datos / no está
    configurado / hubo error.
    """
    cli = _cliente()
    if cli is None:
        return None
    try:
        res = (
            cli.table(_SUPABASE_TABLA)
            .select('datos')
            .eq('id', _ID_FILA)
            .limit(1)
            .execute()
        )
        filas = res.data or []
        if filas and filas[0].get('datos'):
            return filas[0]['datos']
        return None
    except Exception as e:
        print(f"[almacenamiento] Error al leer de Supabase: {e}")
        return None