import streamlit as st
import pandas as pd
import numpy as np
import folium
import matplotlib.pyplot as plt
import streamlit_folium as st_folium
from scipy.signal import butter,filtfilt


from math import radians, cos, sin, asin, sqrt
def haversine(lat1, lon1, lat2, lon2):
    # Muutetaan asteet radiaaneiksi
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine-kaava
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371  # Maan säde kilometreinä
    return c * r


st.title('Kävelymittauksen analyysi')

df = pd.read_csv('https://raw.githubusercontent.com/Niko95N/matfysProjekti/refs/heads/main/ProjektiData/Linear%20Acceleration.csv')
path = "https://raw.githubusercontent.com/Niko95N/matfysProjekti/refs/heads/main/ProjektiData/Location.csv"
df3 = pd.read_csv(path)

#Kokonaismatkan laskeminen
df3['distance_calc'] = np.zeros(len(df3))
for i in range(len(df3)-1):
    Lat1 = df3['Latitude (°)'] [i]
    Lon1 = df3['Longitude (°)'] [i]
    Lat2 = df3['Latitude (°)'] [i+1]
    Lon2 = df3['Longitude (°)'] [i+1]
    df3.loc[i+1, 'distance_calc'] = haversine(Lat1, Lon1, Lat2, Lon2)

kokonaismatka = df3['distance_calc'].sum()

#Kartta
start_lat = df3['Latitude (°)'].mean()
start_lon = df3['Longitude (°)'].mean()

map = folium.Map(location=[start_lat, start_lon], zoom_start=15)
df3 = df3.dropna(
    subset=['Latitude (°)', 'Longitude (°)']
)

folium.PolyLine(df3[['Latitude (°)', 'Longitude (°)']].values, color='blue').add_to(map)


#Suodatus
def butter_lowpass_filter(data, cutoff, fs, nyq, order):
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low')
    y = filtfilt(b, a, data)
    return y


T = np.max(df['Time (s)']) - np.min(df['Time (s)'])

time_diff = np.diff(df['Time (s)'])
f_s = 1 / np.median(time_diff)

nyq = f_s / 2

order = 3
cutoff = 1 / 0.4

acc = df['Linear Acceleration z (m/s^2)']

# Suodatetaan data
df['acc_filt'] = butter_lowpass_filter(acc, cutoff, f_s, nyq, order)

#Plotataan suodatettu data
fig, ax = plt.subplots(figsize=(14, 6))

ax.plot( df['Time (s)'], df['acc_filt'], label='Suodatettu Z-data')
ax.set_title('Z-akselin suodatettu kiihtyvyys')
ax.set_xlabel('Aika (s)')
ax.set_ylabel('Kiihtyvyys (m/s²)')
ax.set_xlim(0, 155,)
ax.grid()
ax.legend()

df['acc_diff'] = df['acc_filt'].diff() 
huiput = 0
n = len(df)
for i in range(n-1): 
    if df['acc_diff'].iloc[i]/df['acc_diff'].iloc[i+1] < 0:
        huiput = huiput + 1



s = df['Linear Acceleration z (m/s^2)']
t = df['Time (s)']


N = len(s)
time_interval = (np.max(t) - np.min(t)) #
dt =time_interval/(N-1) 
fourier = np.fft.fft(s,N)
psd = fourier*np.conj(fourier)/N
freq = np.fft.fftfreq(N,dt)
L = np.arange(1,np.floor(N/2),dtype = 'int')


#Plotataan tehospektri
fig1, ax = plt.subplots(figsize=(12, 4))

ax.plot(freq[L],psd[L].real)
ax.axis([0,10,0,14000])
ax.set_xlabel('Taajuus (Hz)')
ax.set_ylabel('Teho')
ax.set_title('Kävelymittauksen tehospektri')


f_max = freq[L][psd[L].real == np.max(psd[L].real)] 
T = 1/f_max 
askeleet = time_interval*f_max


#Kirjoitetaan tekstit
st.write('keskinopeus: ', round(df3['Velocity (m/s)'].mean(), 3), ' m/s')
st.write('Kokonaismatka:', round(kokonaismatka, 3), 'km')
st.write('Askelmäärä huippujen määrästä laskettuna on',int(huiput/2))
st.markdown(f"**Askelmäärä Fourier-analyysillä:** {np.round(askeleet)}")

askelpituus = kokonaismatka*1000/askeleet
st.markdown(f"**Askelpituus:** {np.round(askelpituus, 3)} m")

st.write('Askelpituuden laskemisessa käytettiin fourier-analyysin tulosta, mutta tulos heittää todella paljon. Johtuneeko lyhyestä matkasta vai mistä?')


#Suodatettu Z-akselin kuvaaja
st.title('Z-akselin suodatettu kuvaaja')
st.pyplot(fig)
plt.show()
fig, ax = plt.subplots(figsize=(14, 6))
#Tehospektri
st.title('Kävelymittauksen tehospektri')
st.pyplot(fig1)
fig1, ax = plt.subplots(figsize=(12, 4))
plt.show()
#Kartta
st.title('Kartta')
st_map = st_folium.folium_static(map, width=700, height=500)

st.write(df3.columns.tolist())
