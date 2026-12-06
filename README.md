# Renewable Energy Availability Prediction

A Streamlit dashboard for analysing a hybrid Solar PV + Piezoelectric energy-generation and storage project.

## Project overview

The project concept combines:
- 30 W solar photovoltaic panel
- 100 piezoelectric discs (27 mm diameter)
- Bridge rectifier and smoothing capacitor
- DC–DC conditioning and a compatible battery charge-control path
- 12 V, 7.5 Ah battery (nominal energy approximately 90 Wh)
- Measurement of source voltage/current, battery voltage/SOC and load power
- A simple baseline estimate of near-term energy availability

The supplied project report also describes a proposed ESP32/Wi-Fi monitoring arrangement. **This repository's `app.py` is a data-analysis dashboard; it does not directly connect to an ESP32 or any physical hardware.** A CSV exported from a controller or prepared measurement log can be uploaded.

## Run locally

1. Install Python 3.10 or newer.
2. Download/clone this repository.
3. Open a terminal in the project folder.
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

6. Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## CSV input format

The uploaded CSV must contain these columns:

| Column | Unit / meaning |
|---|---|
| `timestamp` | Date/time for each sample |
| `pv_voltage_v` | Solar PV voltage (V) |
| `pv_current_a` | Solar PV current (A) |
| `piezo_voltage_v` | Rectified piezoelectric voltage (V) |
| `piezo_current_a` | Piezoelectric current after the selected measurement point (A) |
| `battery_voltage_v` | Battery voltage (V) |
| `battery_soc_pct` | Battery state of charge (%) |
| `load_power_w` | Load power (W) |

Optional column: `footstep_count`.

The app calculates source power using `P = V × I`, estimates cumulative source energy from the timestamp intervals, plots the source and battery trends, and provides a simple recent-average baseline estimate for a selected future interval.

## Important notes

- The built-in sample data are illustrative only; they are not measured project results.
- The simple baseline estimate is not a trained or validated machine-learning model.
- Actual piezoelectric output depends on force, frequency, mounting, rectification and load. Measure it experimentally.
- Select rectifiers, capacitors, converters, charge controllers, fuses and battery protection based on the actual component and battery datasheets.
- Do not connect PV or piezoelectric sources directly to a battery without suitable power conditioning and charge control.
- Calibrate sensors and validate predictions against separate test data before reporting performance.

## Student details

- **Student:** Amarjeet Pandey
- **Roll No.:** 2300320210010
- **Branch:** Electrical and Electronics Engineering
- **College:** ABES Engineering College, Ghaziabad
- **Session:** 2023–2027

## Repository structure

```text
.
├── app.py
├── requirements.txt
└── README.md
```

## License

For academic project use. Add an institution-approved open-source license if your supervisor or college requires one.
