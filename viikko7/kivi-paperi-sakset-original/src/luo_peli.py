from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from kps_tekoaly import KPSTekoaly
from kps_parempi_tekoaly import KPSParempiTekoaly

vastustaja = {
    "a": KPSPelaajaVsPelaaja,
    "b": KPSTekoaly,
    "c": KPSParempiTekoaly
}

def luo_peli(tyyppi):
    vastus = vastustaja.get(tyyppi)
    if vastus:
        return vastus()
    else:
        return None
