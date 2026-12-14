# -*- coding: utf-8 -*-
"""
Tarea semana 6 Auditoría y respaldo de configuraciones de red mediante SSH y Netmiko.

Permite realizar una prueba de respaldo, simular un timeout, ejecutar
una simulación de respaldo SSH y conectarse a un equipo Cisco IOS autorizado.

Las credenciales se obtienen desde variables de entorno o se solicitan
de forma interactiva. No deben quedar escritas directamente en el código.
"""

import logging
import os
import shutil
from getpass import getpass
from datetime import datetime
from pathlib import Path

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)



# Colores ANSI para destacar el menú y los mensajes en la terminal.
AZUL = "\033[94m"
NARANJO = "\033[38;5;208m"
REINICIAR_COLOR = "\033[0m"


def limpiar_pantalla() -> None:
    """Limpia la terminal antes de mostrar nuevamente el menú."""
    os.system("cls" if os.name == "nt" else "clear")


def mostrar_centrado(texto: str, color: str = REINICIAR_COLOR) -> None:
    """Muestra cada línea centrada según el ancho actual de la terminal."""
    ancho = shutil.get_terminal_size((80, 20)).columns
    for linea in texto.splitlines():
        print(f"{color}{linea.center(ancho)}{REINICIAR_COLOR}")


def pausar() -> None:
    """Permite revisar el resultado antes de limpiar la pantalla."""
    input(f"\n{NARANJO}Presione Enter para volver al menú...{REINICIAR_COLOR}")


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
    Audita un equipo y guarda una copia de su configuración activa o simulada.

    Args:
        ip: Dirección IP o nombre del equipo que se desea auditar.
        modo: 'prueba_ok', 'prueba_timeout', 'prueba_ssh' o 'real'.

    En modo real busca primero las variables de entorno. Si no existen,
    solicita las credenciales de forma interactiva y oculta las contraseñas.
    """
    conexion = None

    try:
        logging.info("Iniciando auditoría del equipo %s", ip)

        if modo == "prueba_ok":
            # Prueba básica: genera un archivo sin conectarse a un router.
            configuracion = (
                "! CONFIGURACION DE PRUEBA\n"
                "hostname ROUTER-DE-PRUEBA\n"
                "interface GigabitEthernet0/1\n"
                " description ENLACE PRINCIPAL\n"
            )

        elif modo == "prueba_timeout":
            # Prueba controlada para verificar el manejo de un timeout.
            raise NetmikoTimeoutException("Tiempo de espera agotado (prueba)")

        elif modo == "prueba_ssh":
            # Simula el resultado de una auditoría SSH, sin usar una conexión real.
            logging.info("Ejecutando simulación de auditoría SSH para %s", ip)
            configuracion = (
                "! RESPALDO SIMULADO - NO CORRESPONDE A UN EQUIPO REAL\n"
                "! La conexión SSH y la consulta se representan con fines de prueba.\n"
                "hostname ROUTER-LAB-SIMULADO\n"
                "version 16.12\n"
                "interface GigabitEthernet0/0/0\n"
                " description ENLACE WAN SIMULADO\n"
                " ip address 192.168.10.1 255.255.255.0\n"
                " no shutdown\n"
                "interface GigabitEthernet0/0/1\n"
                " description RED LAN SIMULADA\n"
                " no shutdown\n"
                "end\n"
            )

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
                "Modo no válido. Utilice prueba_ok, prueba_timeout, prueba_ssh o real."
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
    """Muestra un menú centrado y con colores hasta que el usuario salga."""
    modos = {
        "1": "prueba_ok",
        "2": "prueba_timeout",
        "3": "prueba_ssh",
        "4": "real",
    }

    while True:
        limpiar_pantalla()
        mostrar_centrado("AUDITORÍA Y RESPALDO DE CONFIGURACIONES DE RED")
        mostrar_centrado("TELECOM TRANSANDINA")
        print()

        menu = (
            "==================== MENÚ PRINCIPAL ====================\n"
            "1. Prueba de generación de respaldo\n"
            "2. Simulación de error de conexión\n"
            "3. Simulación de auditoría SSH (no requiere router)\n"
            "4. Conexión SSH real a un equipo Cisco IOS autorizado\n"
            "5. Salir\n"
            "========================================================"
        )
        mostrar_centrado(menu, AZUL)
        print()

        opcion = input(
            f"{NARANJO}Seleccione una opción (1, 2, 3, 4 o 5): {REINICIAR_COLOR}"
        ).strip()

        if opcion == "5":
            limpiar_pantalla()
            mostrar_centrado("AUDITORÍA Y RESPALDO DE CONFIGURACIONES DE RED")
            mostrar_centrado("Programa finalizado. ¡Hasta la vista!")
            mostrar_centrado(
                "RECUERDE NO ENTREGAR REPORTES A USUARIOS O PERSONAS NO AUTORIZADAS.",
                NARANJO,
            )
            break

        modo = modos.get(opcion)
        if modo is None:
            mostrar_centrado("Opción no válida. Intente nuevamente.", NARANJO)
            pausar()
            continue

        # La simulación SSH utiliza una IP ficticia para que pueda probarse
        # sin tener acceso a un router físico.
        if modo == "prueba_ssh":
            ip = "192.168.10.1"
            mostrar_centrado(f"Equipo de prueba: {ip} (dirección ficticia)", NARANJO)
        else:
            ip = input(
                f"{NARANJO}Ingrese la IP o identificador del equipo: "
                f"{REINICIAR_COLOR}"
            ).strip()
            if not ip:
                mostrar_centrado(
                    "Debe ingresar una IP o identificador. Intente nuevamente.",
                    NARANJO,
                )
                pausar()
                continue

        # Ejecuta la auditoría tanto para las pruebas como para la conexión real.
        auditar_respaldo(ip, modo)

        # Advertencia visible después de mostrar el resultado de cada operación.
        mostrar_centrado(
            "RECUERDE NO ENTREGAR REPORTES A USUARIOS O PERSONAS NO AUTORIZADAS.",
            NARANJO,
        )

        pausar()


if __name__ == "__main__":
    # Punto de entrada cuando el archivo se ejecuta directamente.
    main()
