import time

# Constantes y Status
STATUS_NAMES = {
    0: "Out_of_service",
    1: "In_service",
    2: "Ready_but_Stopped",
    3: "Ready_but_Moving",
    4: "End_of_Trip"
}
PRICE_PER_STOPPED_SECOND = 0.02 # Tarifa por segundo parado en viaje [cite: 3]
PRICE_PER_MOVING_SECOND = 0.05   # Tarifa por segundo en movimiento en viaje [cite: 5]
VALID_STATUS_INPUTS = [str(k) for k in STATUS_NAMES.keys()] + ['q'] # Valores de entrada válidos 

# Variables de Estado Globales
current_status = 0
last_state_time = time.time()
total_rest_time = 0.0
total_idle_time = 0.0
total_stopped_trip_time = 0.0
total_moving_trip_time = 0.0

def calculate_duration(new_time):
    """Calcula la duración del estado anterior y actualiza el tiempo."""
    global last_state_time
    duration = new_time - last_state_time
    last_state_time = new_time
    return duration

def calculate_rest_time(duration):
    """Calcula y suma el tiempo en estado Out_of_service (0)."""
    global total_rest_time
    total_rest_time += duration
    print(f"Acumulado Descanso (0): {total_rest_time:.2f} s")
    
def calculate_idle_time(duration):
    """Calcula y suma el tiempo en estado In_service (1)."""
    global total_idle_time
    total_idle_time += duration
    print(f"Acumulado Parado/Servicio (1, 2): {total_idle_time:.2f} s")

def calculate_stopped_trip_time(duration):
    """Calcula tiempo parado en viaje y factura a 0.02€/s."""
    global total_stopped_trip_time
    total_stopped_trip_time += duration
    print(f"Acumulado Parado/Viaje (2): {total_stopped_trip_time:.2f} s")

def calculate_moving_trip_time(duration):
    """Calcula tiempo moviéndose en viaje y factura a 0.05€/s."""
    global total_moving_trip_time
    total_moving_trip_time += duration
    print(f"Acumulado Movimiento/Viaje (3): {total_moving_trip_time:.2f} s")

def calculate_total_fare():
    """Muestra el importe total del viaje."""
    fare_stopped = total_stopped_trip_time * PRICE_PER_STOPPED_SECOND
    fare_moving = total_moving_trip_time * PRICE_PER_MOVING_SECOND
    total_fare = fare_stopped + fare_moving
    
    print("\n--- RESUMEN DEL VIAJE ---")
    print(f"Tiempo Parado (facturable): {total_stopped_trip_time:.2f} s")
    print(f"Tiempo Movimiento: {total_moving_trip_time:.2f} s")
    print(f"Costo Parado (€0.02/s): €{fare_stopped:.2f}")
    print(f"Costo Movimiento (€0.05/s): €{fare_moving:.2f}")
    print(f"IMPORTE TOTAL: €{total_fare:.2f}") # Muestra el importe total 
    print("-------------------------")

def taximeter_control():
    """Función principal para gestionar los estados del taxímetro."""
    global current_status, last_state_time
    
    while True:
        # Pide que se introduzca un valor de status [cite: 8]
        print("\nPlease set taxi status:\nEnter one value:") # Muestra opciones 
        for status_key, status_name in STATUS_NAMES.items():
            print(f"{status_key}: {status_name}") # Muestra opciones 
        print("Introduzca 'q' para salir.")
        
        user_input = input(">>> ").strip().lower()

        if user_input == 'q':
            if current_status == 4:
                calculate_total_fare()
            print("Saliendo del programa. ¡Adiós!")
            break

        # Protege la entrada de valores no válidos 
        if user_input not in VALID_STATUS_INPUTS:
            print("❌ Error: Estado no válido. Introduzca 0, 1, 2, 3, 4, o 'q'.")
            continue

        new_status = int(user_input)
        new_time = time.time()
        duration = calculate_duration(new_time)
        
        # Lógica de Acumulación (se suma el tiempo del estado ANTERIOR)
        
        # 1. Acumula el tiempo del estado Out_of_service (0) 
        if current_status == 0:
            calculate_rest_time(duration)
        
        # 2. Acumula el tiempo del estado In_service (1)
        elif current_status == 1:
            calculate_idle_time(duration)
            
        # 3. Acumula el tiempo del estado Ready_but_Stopped (2)
        elif current_status == 2:
            # 2 (Parado, en Servicio) es tiempo "idle" si no ha comenzado un viaje.
            # 3 (Parado, en Viaje) es tiempo facturable si ya comenzó el viaje.
            # En este modelo simplificado, 2 y 3 facturan tiempo de parada [cite: 3]
            calculate_stopped_trip_time(duration)
            
        # 4. Acumula el tiempo del estado Ready_but_Moving (3)
        elif current_status == 3:
            calculate_moving_trip_time(duration) # Factura el tiempo en movimiento [cite: 5]
            
        # 5. Si el estado anterior fue 'End_of_Trip' (4), se acumula como 'Idle'
        elif current_status == 4:
            calculate_idle_time(duration)

        # Actualizar el estado y mostrar
        current_status = new_status
        print(f"\n✅ Estado cambiado a: {current_status} - {STATUS_NAMES[current_status]}")
        
        # 5. Muestra el resumen al finalizar el viaje [cite: 7]
        if current_status == 4:
            calculate_total_fare()

if __name__ == "__main__":
    taximeter_control()
