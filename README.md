# Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

Nama: Khairunnisa | NPM: 2410020059 | Kelas: SI 5A Reg

Python (pengganti ESP32) kirim suhu tiap 3 detik lewat MQTT. Dashboard Node-RED menampilkan suhu dan mengontrol relay serta PWM LED.

## Isi
- `iot_device_tugas.py` : kode Python (suhu tiap 3 detik, relay GPIO 26, PWM GPIO 2, disimulasikan)
- `flow-tugas-individu.json` : ekspor flow Node-RED
- `screenshot-dashboard.png` : tampilan dashboard
- `demo-kontrol.mp4` : video demo kontrol dari dashboard ke perangkat

## Topik MQTT
- `iot/2410020059/sensor/suhu` : suhu (gauge)
- `iot/2410020059/aktuator/relay` : ON / OFF (switch)
- `iot/2410020059/aktuator/pwm` : 0-255 (slider)

## Cara menjalankan
1. Jalankan Mosquitto
2. Import `flow-tugas-individu.json` ke Node-RED, lalu Deploy
3. `pip install paho-mqtt`, lalu `python iot_device_tugas.py`
4. Buka `http://localhost:1880/ui`
