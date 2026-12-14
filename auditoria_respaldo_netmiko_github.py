# -*- coding: utf-8 -*-
"""
Auditoría y respaldo de configuraciones de red mediante SSH y Netmiko.

Permite realizar una prueba de respaldo, simular un timeout y conectarse
a un equipo Cisco IOS autorizado para guardar su running-config.

Las credenciales se leen desde variables de entorno. No deben quedar escritas en este entorno
"""

import logging
import os
from getpass import getpass
from datetime import datetime
from pathlib import Path

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)


# Registra los eventos tanto en un archivo local como en la consola.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("auditoria_red.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
    force=True,
)


def auditar_respaldo(ip: str, modo: str = "prueba_ok") -> None:
    """
    Audita un equipo y guarda una copia de su configuración activa.

    Args:
        ip: Dirección IP o nombre del equipo que se desea auditar.
        modo: 'prueba_ok', 'prueba_timeout' o 'real'.

    En modo real busca primero las variables de entorno. Si no existen,
    solicita las credenciales de forma interactiva y oculta la contraseña.
    """
    conexion = None

    try:
        logging.info("Iniciando auditoría del equipo %s", ip)

        if modo == "prueba_ok":
            # Prueba simulada: no establece conexión con ningún router.
            configuracion = (
                "! CONFIGURACION DE PRUEBA\n"
                "hostname ROUTER-DE-PRUEBA\n"
                "interface GigabitEthernet0/1\n"
                " description ENLACE PRINCIPAL\n"
            )

        elif modo == "prueba_timeout":
            # Prueba controlada para verificar el manejo de un timeout.
            raise NetmikoTimeoutException("Tiempo de espera agotado (prueba)")

        elif modo == "real":
            # Primero busca credenciales en el entorno; si faltan, las solicita.
            # getpass evita que las contraseñas se muestren mientras se escriben.
            usuario = os.getenv("NETMIKO_USERNAME") or input("Usuario Cisco: ").strip()
            clave = os.getenv("NETMIKO_PASSWORD")
            if not clave:
                clave = getpass("Contraseña SSH (no se mostrará): ")

            clave_enable = os.getenv("NETMIKO_SECRET")
            if clave_enable is None:
                clave_enable = getpass(
                    "Contraseña enable (Enter si no corresponde): "
                )

            if not usuario or not clave:
                raise ValueError("El usuario y la contraseña SSH son obligatorios.")

            equipo = {
                "device_type": "cisco_ios",
                "host": ip,
                "username": usuario,
                "password": clave,
                "secret": clave_enable,
            }

            logging.info("Estableciendo conexión SSH con %s", ip)
            conexion = ConnectHandler(**equipo)

            if clave_enable:
                conexion.enable()

            # Consulta de solo lectura: obtiene la configuración activa.
            configuracion = conexion.send_command("show running-config")

        else:
            raise ValueError(
                "Modo no válido. Utilice prueba_ok, prueba_timeout o real."
            )

        if not configuracion.strip():
            raise ValueError("La configuración recibida está vacía.")

        # Nombre único para identificar el respaldo por equipo y fecha/hora.
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        ip_archivo = ip.replace(":", "_").replace(".", "_")
        archivo = Path(f"respaldo_{ip_archivo}_{fecha}.txt")
        archivo.write_text(configuracion, encoding="utf-8")

        logging.info("Respaldo generado correctamente: %s", archivo)
        print(f"RESPALDO GENERADO: {archivo}")

    except NetmikoTimeoutException:
        # logging.exception incorpora el traceback a la bitácora.
        logging.exception("Timeout al intentar conectar con %s", ip)
        print("ALERTA: No fue posible conectar con el equipo (timeout).")

    except NetmikoAuthenticationException:
        logging.exception("Fallo de autenticación al conectar con %s", ip)
        print("ALERTA: Falló la autenticación. Revise las credenciales.")

    except Exception:
        # Registra el error y su traceback para facilitar el diagnóstico.
        logging.exception("Error inesperado durante la auditoría de %s", ip)
        print("ALERTA: Se produjo un error. Revise auditoria_red.log.")

    finally:
        # Cierra la sesión SSH incluso si ocurre un error durante la consulta.
        if conexion is not None:
            try:
                conexion.disconnect()
                logging.info("Conexión SSH cerrada correctamente.")
            except Exception:
                logging.exception("No fue posible cerrar la sesión SSH.")


def main() -> None:
    """Muestra el menú en ciclo hasta que el usuario seleccione salir."""
    print("AUDITORÍA Y RESPALDO DE CONFIGURACIONES DE RED")
    print("TELECOM TRASANDINA")

    modos = {
        "1": "prueba_ok",
        "2": "prueba_timeout",
        "3": "real",
    }

    while True:
        print("\nSeleccione una operación:")
        print("1. Prueba de generación de respaldo")
        print("2. Simulación de error de conexión")
        print("3. Conexión SSH real a un equipo Cisco IOS autorizado")
        print("4. Salir")

        opcion = input("Seleccione una opción (1, 2, 3 o 4): ").strip()

        if opcion == "4":
            print("Programa finalizado. ¡Hasta la vista")
            print("RECUERDE NO ENTREGAR DATOS DE REPORTES A USUARIOS y/o PERSONAS NO AUTORIZADOS")
            break

        modo = modos.get(opcion)
        if modo is None:
            print("Opción no válida. Intente nuevamente.")
            continue

        ip = input("Ingrese la IP o identificador del equipo: ").strip()
        if not ip:
            print("Debe ingresar una IP o identificador. Intente nuevamente.")
            continue

        auditar_respaldo(ip, modo)


if __name__ == "__main__":
    # Punto de entrada cuando el archivo se ejecuta directamente.
    main()
