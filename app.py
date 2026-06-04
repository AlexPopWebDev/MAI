from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="Motor Calcul 16PF MAI")

# Permite aplicației Android să comunice liber cu serverul
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TestInput(BaseModel):
    raspunsuri: Dict[str, int]

# Toate cele 13 răspunsuri corecte pentru întrebările de logică (Factorul B)
GRILA_CORECTA_B = {
    28: 2, 53: 2, 54: 2, 77: 3, 78: 2, 102: 3, 
    103: 1, 127: 3, 128: 2, 152: 1, 153: 3, 177: 1, 178: 1
}

# Maparea oficială a celor 187 de întrebări pe factori primari
FACTORI_CATTELL = {
    "A": {"nume": "Căldură sufletească", "directe": [3, 26, 27, 51, 52, 76, 101, 151], "inverse": [126, 176]},
    "B": {"nume": "Inteligență / Logică", "logice": [28, 53, 54, 77, 78, 102, 103, 127, 128, 152, 153, 177, 178]},
    "C": {"nume": "Stabilitate Emoțională", "directe": [4, 5, 29, 30, 55, 79, 80, 104, 129, 154], "inverse": [155, 180]},
    "E": {"nume": "Dominanță / Ascendență", "directe": [6, 7, 31, 32, 56, 57, 81, 106, 131, 156], "inverse": [132, 181]},
    "F": {"nume": "Vivacitate / Expansivitate", "directe": [8, 33, 58, 82, 83, 107, 108, 133, 158], "inverse": [157, 182]},
    "G": {"nume": "Conștiinciozitate", "directe": [9, 34, 59, 84, 109, 134, 159, 160, 184, 185], "inverse": [110]},
    "H": {"nume": "Curaj Social", "directe": [10, 35, 36, 60, 61, 85, 86, 111, 135, 161], "inverse": [136, 186]},
    "I": {"nume": "Sensibilitate Emoțională", "directe": [11, 12, 37, 62, 87, 112, 137, 162], "inverse": [138, 163]},
    "L": {"nume": "Vigilență / Suspiciune", "directe": [13, 38, 63, 64, 88, 89, 113, 114, 139, 164], "inverse": [140]},
    "M": {"nume": "Imaginație / Boem", "directe": [14, 15, 39, 40, 65, 90, 91, 115, 116, 141, 165, 166], "inverse": []},
    "N": {"nume": "Perspicacitate / Subtilitate", "directe": [16, 17, 41, 42, 66, 92, 117, 142], "inverse": [67, 167]},
    "O": {"nume": "Anxietate / Insecuritate", "directe": [18, 19, 43, 44, 68, 69, 93, 94, 118, 119, 143, 144, 168, 169], "inverse": []},
    "Q1": {"nume": "Deschidere spre Schimbare", "directe": [20, 21, 45, 46, 70, 95, 120, 145, 170], "inverse": [47, 71, 171]},
    "Q2": {"nume": "Independență Personală", "directe": [22, 48, 72, 73, 96, 97, 121, 122, 146, 147, 172], "inverse": [23, 123]},
    "Q3": {"nume": "Controlul de Sine / Disciplină", "directe": [24, 49, 74, 98, 99, 124, 148, 149, 173, 174, 187], "inverse": [25, 125, 175]},
    "Q4": {"nume": "Tensiune Ergică / Stres", "directe": [50, 75, 100, 130, 150, 183], "inverse": []}
}

@app.post("/calculeaza")
def calculeaza_profil(data: TestInput):
    resp = data.raspunsuri
    rezultate_finale = {}
    
    # 1. Calcul Indicator de Validitate "?"
    numar_neutre = sum(1 for v in resp.values() if v == 2)
    
    # 2. Iterare prin cei 16 factori
    for factor, cfg in FACTORI_CATTELL.items():
        scor_brut = 0
        
        if factor == "B":
            for q in cfg["logice"]:
                if resp.get(str(q)) == GRILA_CORECTA_B.get(q):
                    scor_brut += 1
            rezultate_finale[factor] = {"nume": cfg["nume"], "scor": scor_brut}
            continue

        for q in cfg.get("directe", []):
            val = resp.get(str(q))
            if val == 1: scor_brut += 2
            elif val == 2: scor_brut += 1
            
        for q in cfg.get("inverse", []):
            val = resp.get(str(q))
            if val == 3: scor_brut += 2
            elif val == 2: scor_brut += 1
            
        rezultate_finale[factor] = {"nume": cfg["nume"], "scor": scor_brut}

    # Stabilirea stării de concordanță MAI pe baza numărului de răspunsuri neutre
    if numar_neutre > 25:
        status = "RESPINS (Inapt - Profil Neconcordant)"
    elif rezultate_finale["B"]["scor"] < 5:
        status = "RESPINS (Inapt - Scor Cognitiv sub pragul minim)"
    else:
        status = "APT (Profil Valid pentru Evaluare)"

    return {
        "validitate_neutre": numar_neutre,
        "status_concordanta": status,
        "factori": rezultate_finale
    }
