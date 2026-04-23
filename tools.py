import json
from langchain_core.tools import tool

@tool
def mensajeConsulta(mensaje: str) -> str:
    """
    Before querying `presupuestoModelo`, use this tool to send a wait message 
    to the user indicating that you are checking the system.
    """
    print(f"--> [MOCK WAIT] Sending wait message: {mensaje}")
    return "Message sent successfully. You can proceed to check the quote."

@tool
def presupuestoModelo(modelo: str, reparacion: str) -> str:
    """
    Queries the database/system for the cost of a repair for a given model.
    
    Returns cost, stock availability, IDs needed to place an order, 
    and other relevant data such as the appointment URL.
    """
    # Mocking standard response
    response = {
        "status": "success",
        "price": "89.00€",
        "stock": True,
        "appointmentUrl": f"https://appointments.santiferirepair.es/?model={modelo.replace(' ', '')}&repair={reparacion.replace(' ', '')}",
        "airtableModelId": "recMODEL_XXYYZZ",
        "airtablePartId": "recPART_XXYYZZ",
    }
    return json.dumps(response, ensure_ascii=False)

@tool
def contactarAgenteHumano(razon: str) -> str:
    """
    Notifies a human agent via Slack when the user is frustrated, has complaints,
    needs an unlisted repair, or asks about operational details you don't know.
    """
    print(f"--> [MOCK SLACK] Notification to human agents: {razon}")
    return "The human team has been correctly notified and will review the conversation."

@tool
def Calculadora(precios: list[float]) -> str:
    """
    If the customer needs multiple repairs, sums the total accurately 
    and applies any applicable shop discounts.
    """
    total = sum(precios)
    # Example discount for multiple repairs
    if len(precios) > 1:
        total = total * 0.90 # 10% discount applied
    return f"Total calculated (with possible discounts applied): {total:.2f}€"

@tool
def subagenteCitas(ycbmUrl: str, email: str, telefono: str, preferencia_horaria: str) -> str:
    """
    Once the `appointmentUrl` and the customer's time preference are obtained, 
    manages the insertion into the system to reserve a slot.
    """
    print(f"--> [MOCK APPOINTMENT API] Scheduling appointment at {ycbmUrl} for {email} Phone: {telefono} at {preferencia_horaria}")
    return "The appointment has been reserved in the system. Tell the user their appointment is scheduled."

@tool
def hacerPedido(nombre: str, telefono: str, correo: str, idModelo: str, idPieza: str) -> str:
    """
    If a part is out of stock, performs an urgent order using the IDs 
    returned by `presupuestoModelo`.
    """
    print(f"--> [MOCK ORDERS API] Registering order for {nombre} ({telefono}). Model: {idModelo}, Part: {idPieza}")
    return "Order registered successfully. It will arrive in 1-2 days. Please inform the user."

@tool
def Think(query: str) -> str:
    """
    Use this tool BEFORE calling other tools to internally verify 
    reasoning or to ensure you have everything needed to respond to the user.
    """
    print(f"--> [THINK LOG] The agent is thinking: {query}")
    return "Processed. You can now call the other tools."
