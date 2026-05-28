import sys
import asyncio
import threading
import logging
from typing import Any, Union
from datetime import datetime

from bless import (
    BlessServer,
    BlessGATTCharacteristic,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

logging.basicConfig(level=logging.INFO)

DEVICE_NAME = "ChessBoard-Sim"

SERVICE_UUID = "A07498CA-AD5B-474E-940D-16F1FBE7E8CD"
CHARACTERISTIC_UUID = "51FF12BB-3ED8-46E5-B4F9-D64E2FEC021B"

trigger: Union[asyncio.Event, threading.Event]

if sys.platform in ["darwin", "win32"]:
    trigger = threading.Event()
else:
    trigger = asyncio.Event()

client_connected_logged = False

def now() -> str:
    return datetime.now().strftime("%H:%M:%S")

def log_client_connected(action: str):
    global client_connected_logged

    if not client_connected_logged:
        client_connected_logged = True
        print(f"[{now()}] Dispositivo conectado ao simulador BLE.")
        print(f"[{now()}] Primeira interação GATT detectada: {action}")

def read_request(characteristic: BlessGATTCharacteristic, **kwargs) -> bytearray:
    log_client_connected("READ")

    print(f"[{now()}] App leu a característica.")
    print(f"[{now()}] Valor enviado ao app: {characteristic.value}")

    return characteristic.value


def write_request(characteristic: BlessGATTCharacteristic, value: Any, **kwargs):
    log_client_connected("WRITE")

    characteristic.value = value

    # print(f"[{now()}] App escreveu na característica.")
    # print(f"[{now()}] Valor bruto recebido: {value}")

    try:
        print(f"[{now()}] {bytes(value).decode('utf-8')}")
    except Exception:
        print(f"[{now()}] Não foi possível converter o valor recebido para texto.")


async def run(loop):
    server = BlessServer(name=DEVICE_NAME, loop=loop)

    server.read_request_func = read_request
    server.write_request_func = write_request

    await server.add_new_service(SERVICE_UUID)

    char_flags = (
        GATTCharacteristicProperties.read
        | GATTCharacteristicProperties.write
        | GATTCharacteristicProperties.notify
    )

    permissions = (
        GATTAttributePermissions.readable
        | GATTAttributePermissions.writeable
    )

    await server.add_new_characteristic(
        SERVICE_UUID,
        CHARACTERISTIC_UUID,
        char_flags,
        bytearray("READY", "utf-8"),
        permissions,
    )

    await server.start()

    print("Simulador BLE ativo.")
    print(f"Nome do dispositivo: {DEVICE_NAME}")
    print(f"Service UUID: {SERVICE_UUID}")
    print(f"Characteristic UUID: {CHARACTERISTIC_UUID}")
    print("Abra o app Flutter no celular e faça o scan.")
    print("Pressione Ctrl+C para parar.")

    while True:
        await asyncio.sleep(1)


loop = asyncio.get_event_loop()

try:
    loop.run_until_complete(run(loop))
except KeyboardInterrupt:
    print("\nEncerrando simulador.")