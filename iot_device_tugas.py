"""
Penugasan Individu Pertemuan 10
Perangkat IoT simulasi (pengganti ESP32) dengan Python.

Fungsi:
1. Kirim data suhu (simulasi DHT22) setiap 3 detik
2. Terima perintah relay "ON"/"OFF"  -> mengendalikan GPIO 26 (simulasi)
3. Terima nilai PWM 0-255            -> mengendalikan kecerahan LED di GPIO 2 (simulasi)
"""
import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
NIM = "2410020059"
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_CLIENT_ID = f"PythonDevice-{NIM}"

TOPIC_SUHU = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM = f"iot/{NIM}/aktuator/pwm"
TOPIC_STATUS_RELAY = f"iot/{NIM}/status/relay"   # feedback ke dashboard
TOPIC_STATUS_PWM = f"iot/{NIM}/status/pwm"       # feedback ke dashboard

PIN_RELAY = 26
PIN_LED = 2
INTERVAL_PUBLISH = 3   # detik

# ================= STATE =================
relay_state = "OFF"
pwm_value = 0


# ================= KONTROL "GPIO" (SIMULASI) =================
# Di ESP32 / Raspberry Pi asli, ganti isi dua fungsi ini dengan kode GPIO.
def set_relay(state):
    global relay_state
    relay_state = state
    print(f"[GPIO {PIN_RELAY}] Relay -> {state}")


def set_pwm(value):
    global pwm_value
    pwm_value = value
    persen = round(value / 255 * 100)
    print(f"[GPIO {PIN_LED}] PWM LED -> {value}/255 (kecerahan {persen}%)")


# ================= CALLBACK MQTT =================
def on_connect(client, userdata, flags, reason_code, properties):
    if not reason_code.is_failure:
        print("[MQTT] Terhubung ke broker")
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
        print(f"[MQTT] Subscribe: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe: {TOPIC_PWM}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {reason_code}")


def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_RELAY:
        if payload in ("ON", "OFF"):
            set_relay(payload)
            client.publish(TOPIC_STATUS_RELAY, relay_state)
        else:
            print(f"[RELAY] Perintah tidak dikenal: {payload}")

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
        except ValueError:
            print(f"[PWM] Nilai bukan angka: {payload}")
            return
        if 0 <= nilai <= 255:
            set_pwm(nilai)
            client.publish(TOPIC_STATUS_PWM, str(pwm_value))
        else:
            print(f"[PWM] Nilai di luar rentang 0-255: {nilai}")


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"[MQTT] Terputus (kode: {reason_code}). Mencoba reconnect...")


# ================= SENSOR =================
def baca_suhu():
    """Simulasi DHT22: suhu acak sekitar 27 °C."""
    return round(27.0 + random.uniform(-1.5, 1.5), 1)


def publish_loop(client):
    while True:
        try:
            suhu = baca_suhu()
            client.publish(TOPIC_SUHU, str(suhu))
            print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")
        except Exception as e:
            print(f"[SENSOR] Error: {e}")
        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311,
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()
    time.sleep(1)

    threading.Thread(target=publish_loop, args=(client,), daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
