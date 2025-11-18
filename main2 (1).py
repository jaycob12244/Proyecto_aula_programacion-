import argparse
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def make_datetime_index(start_date, days=30):
    start = pd.to_datetime(start_date)
    periods = int(days * 24)
    return pd.date_range(start=start, periods=periods, freq='H')


def pv_profile_for_day(system_size_kw=3.0):
    hours = np.arange(24)
    profile = np.maximum(0, np.exp(-0.5 * ((hours - 12) / 3) ** 2))
    profile = profile / profile.max()
    return profile * system_size_kw * 1000 * 0.8  # W


def build_catalog():
    # Simple example catalog; user can edit this function or the returned list
    return [
        {'name':'Refrigerador','power_w':150,'duty_cycle':1.0,'flexible':False},
        {'name':'Lavadora','power_w':2000,'duration_h':2,'earliest':6,'latest':22,'flexible':True},
        {'name':'Secadora','power_w':2500,'duration_h':1,'earliest':6,'latest':22,'flexible':True},
        {'name':'Aire acondicionado','power_w':1200,'duty_cycle':0.5,'flexible':False},
        {'name':'Cargador EV','power_w':3500,'duration_h':6,'earliest':22,'latest':6,'flexible':True},
        {'name':'Entretenimiento','power_w':200,'duty_cycle':0.75,'flexible':False},
        {'name':'Iluminacion','power_w':150,'duty_cycle':0.5,'flexible':False}
    ]


def add_const(profile, name, power_w, duty_cycle):
    for ts in profile.index:
        hour = ts.hour
        base = power_w * duty_cycle
        if 'iluminac' in name.lower():
            if hour >= 18 or hour < 6:
                profile.loc[ts] += base
        elif 'entreten' in name.lower():
            if 18 <= hour <= 23:
                profile.loc[ts] += base
        elif 'refrigerador' in name.lower():
            profile.loc[ts] += base * 0.6
        elif 'aire' in name.lower():
            if 12 <= hour <= 20:
                profile.loc[ts] += base
        else:
            profile.loc[ts] += base


def main(args):
    idx = make_datetime_index(args.start_date, days=args.days)
    catalog = build_catalog()

    load_profile = pd.Series(0.0, index=idx)
    flexible_tasks = []

    for dev in catalog:
        name = dev['name']
        power = dev.get('power_w', 0)
        duty = dev.get('duty_cycle', 1.0)
        if not dev.get('flexible', False):
            add_const(load_profile, name, power, duty)
        else:
            flexible_tasks.append(dev)

    # baseline naive scheduling: put flexible tasks at earliest
    baseline_load = load_profile.copy()
    for task in flexible_tasks:
        duration = task.get('duration_h', 1)
        earliest = task.get('earliest', 0)
        latest = task.get('latest', 23)
        for d in range(args.days):
            day_slots = idx[d*24:(d+1)*24]
            if earliest <= latest:
                candidate = list(range(earliest, latest+1-duration+1))
            else:
                candidate = list(range(earliest, 24-duration+1)) + list(range(0, latest+1-duration+1))
            start = candidate[0]
            for h in range(start, start+duration):
                ts = day_slots[h % 24]
                baseline_load.loc[ts] += task['power_w']

    # PV
    pv = pd.Series(0.0, index=idx)
    daily_pv = pv_profile_for_day(system_size_kw=args.pv_kw)
    for i in range(args.days):
        day = idx[i*24:(i+1)*24]
        pv.loc[day] = daily_pv

    # pricing COP/kWh -> convert to COP/Wh for internal use
    price = pd.Series(args.offpeak_price/1000.0, index=idx)
    for h in args.peak_hours:
        price.loc[price.index.hour == h] = args.peak_price/1000.0

    scheduled_load = baseline_load.copy()

    # schedule flexible tasks to minimize expected grid import (simple heuristic)
    if args.enable_scheduling and len(flexible_tasks)>0:
        for task in flexible_tasks:
            dur = task.get('duration_h',1)
            earliest = task.get('earliest',0)
            latest = task.get('latest',23)
            for d in range(args.days):
                day_slots = idx[d*24:(d+1)*24]
                if earliest <= latest:
                    starts = list(range(earliest, latest+1-dur+1))
                else:
                    starts = list(range(earliest,24-dur+1)) + list(range(0, latest+1-dur+1))
                best = None
                best_score = 1e18
                for s in starts:
                    score = 0.0
                    for h in range(s, s+dur):
                        ts = day_slots[h%24]
                        pv_here = pv.loc[ts]
                        load_here = scheduled_load.loc[ts]
                        net = max(0, load_here + task['power_w'] - pv_here)
                        score += net * price.loc[ts]
                    if score < best_score:
                        best_score = score
                        best = s
                for h in range(best, best+dur):
                    ts = day_slots[h%24]
                    scheduled_load.loc[ts] += task['power_w']

    # battery model
    capacity_Wh = args.battery_kwh * 1000
    pmax_W = args.battery_pkw * 1000
    eta = args.battery_eff
    soc = 0.5 * capacity_Wh

    soc_series = pd.Series(0.0, index=idx)
    bat_charge_W = pd.Series(0.0, index=idx)
    grid_import_W = pd.Series(0.0, index=idx)

    for ts in idx:
        pv_w = pv.loc[ts]
        load_w = scheduled_load.loc[ts]
        net_pv = pv_w - load_w
        if net_pv > 0:
            charge_possible = min(pmax_W, net_pv)
            space = capacity_Wh - soc
            energy_to_store = min(charge_possible, space)
            bat_charge_W.loc[ts] = energy_to_store
            soc += energy_to_store
            grid_import_W.loc[ts] = 0.0
        else:
            deficit = -net_pv
            discharge_possible = min(pmax_W, deficit)
            is_peak = ts.hour in args.peak_hours
            if is_peak or deficit > 2000:
                energy_available = min(discharge_possible, soc)
                bat_charge_W.loc[ts] = -energy_available
                soc -= energy_available
                residual_deficit = deficit - energy_available
                grid_import_W.loc[ts] = max(0, residual_deficit)
            else:
                bat_charge_W.loc[ts] = 0.0
                grid_import_W.loc[ts] = deficit
        soc_series.loc[ts] = soc

    df = pd.DataFrame(index=idx)
    df['scheduled_load_W'] = scheduled_load
    df['pv_W'] = pv
    df['bat_W'] = bat_charge_W
    df['grid_import_W'] = grid_import_W

    for col in ['scheduled_load_W','pv_W','bat_W','grid_import_W']:
        df[col.replace('_W','_kWh')] = df[col] / 1000.0

    # costs
    hourly_cost = grid_import_W * price
    df['hourly_cost_COP'] = hourly_cost

    # KPIs
    total_grid_kwh = df['grid_import_kWh'].sum()
    energy_kwh = df['scheduled_load_kWh'].sum()
    pv_kwh = df['pv_kWh'].sum()
    self_consumed_kwh = (df[['pv_W','scheduled_load_W']].min(axis=1)/1000.0).sum()
    peak_w = df['scheduled_load_W'].max()
    daily_kwh = df['scheduled_load_kWh'].resample('D').sum()
    factor_carga = (daily_kwh.mean() / (peak_w/1000.0)) if peak_w>0 else np.nan
    total_cost = df['hourly_cost_COP'].sum()

    print('--- KPIs ---')
    print(f'Energía consumida: {energy_kwh:.2f} kWh')
    print(f'PV generada: {pv_kwh:.2f} kWh')
    print(f'Autoconsumo: {self_consumed_kwh:.2f} kWh')
    print(f'Importación de red: {total_grid_kwh:.2f} kWh')
    print(f'Factura estimada: {total_cost:,.0f} COP')
    print(f'Pico de demanda: {peak_w:.0f} W')
    print(f'Factor de carga (promedio): {factor_carga:.3f}')

    # Save CSV
    df.to_csv('simulacion_gestor_energia.csv')
    print('\nResultados guardados en simulacion_gestor_energia.csv')

    # Plots
    plt.figure(figsize=(12,4))
    plt.plot(df.index, df['scheduled_load_kWh']*1000, label='Carga (W)')
    plt.plot(df.index, df['pv_kWh']*1000, label='PV (W)')
    plt.plot(df.index, df['bat_W'], label='Batería (W)')
    plt.plot(df.index, df['grid_import_kWh']*1000, label='Importación red (W)')
    plt.ylabel('Potencia (W)')
    plt.xlabel('Fecha')
    plt.legend()
    plt.title('Perfil horario: carga, PV, batería y red')
    plt.tight_layout()
    plt.savefig('timeseries.png')
    plt.close()

    daily = df[['scheduled_load_kWh','pv_kWh','grid_import_kWh']].resample('D').sum()
    ax = daily.plot(kind='bar', stacked=True, figsize=(10,4))
    ax.set_ylabel('kWh/día')
    ax.set_title('Consumo, PV y energía importada por día')
    plt.tight_layout()
    plt.savefig('daily_bar.png')
    plt.close()

    plt.figure(figsize=(6,4))
    plt.scatter(df['pv_kWh']*1000, df['scheduled_load_kWh']*1000, s=6)
    plt.xlabel('PV (W)')
    plt.ylabel('Carga (W)')
    plt.title('PV vs Carga (por hora)')
    plt.tight_layout()
    plt.savefig('pv_vs_load.png')
    plt.close()

    plt.figure(figsize=(12,3))
    plt.plot(df.index, soc_series/1000.0)
    plt.title('SOC de la batería (kWh)')
    plt.tight_layout()
    plt.savefig('soc.png')
    plt.close()

    print('Plots guardados: timeseries.png, daily_bar.png, pv_vs_load.png, soc.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Simulación Gestor de Energía (CLI)')
    parser.add_argument('--days', type=int, default=30)
    parser.add_argument('--start-date', type=str, default='2025-01-01')
    parser.add_argument('--pv-kw', dest='pv_kw', type=float, default=3.0)
    parser.add_argument('--battery-kwh', type=float, dest='battery_kwh', default=6.0)
    parser.add_argument('--battery-pkw', type=float, dest='battery_pkw', default=3.0)
    parser.add_argument('--battery-eff', type=float, dest='battery_eff', default=0.9)
    parser.add_argument('--peak-price', type=float, default=800.0)
    parser.add_argument('--offpeak-price', type=float, dest='offpeak_price', default=300.0)
    parser.add_argument('--peak-hours', nargs='*', type=int, default=[18,19,20,21])
    parser.add_argument('--enable-scheduling', action='store_true')
    args = parser.parse_args()
    main(args)