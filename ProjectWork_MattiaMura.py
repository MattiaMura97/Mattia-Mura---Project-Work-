import random
import math
 
# Definizione delle risorse condivise e dei loro limiti fisici giornalieri
capacita_macchine = {
    "lavaggio": 450,
    "frantoio": 250
}
 
resa_olio = 0.15
 
# Dizionario di configurazione: definisce priorità, macchinari condivisi e tempistiche
prodotti = {
    "pomodori": {"priorita": 1, "macchina": "lavaggio", "ore_per_kg": 0.03},
    "zucchine": {"priorita": 2, "macchina": "lavaggio", "ore_per_kg": 0.02},
    "olive": {"priorita": 3, "macchina": "frantoio", "ore_per_kg": 0.04}
}
 
def genera_raccolto():
    return {
        "pomodori": random.randint(350, 600),
        "zucchine": random.randint(200, 350),
        "olive": random.randint(300, 500)
    }
 
def formatta_ore(ore):
    ore_intere = int(ore)
    minuti = round((ore - ore_intere) * 60)
    if minuti == 60:
        ore_intere += 1
        minuti = 0
    return f"{ore_intere}h e {minuti}m"
 
def calcola_personale(ore_totali):
    if ore_totali == 0:
        return 0, 0
 
    # Calcolo base sui turni di massimo 8 ore
    dipendenti = math.ceil(ore_totali / 8)
    ore_turno = ore_totali / dipendenti
 
    # Ottimizzazione: evito di chiamare più operai se il turno è troppo breve,

    while dipendenti > 1 and ore_turno < 5 and (ore_totali / (dipendenti - 1)) <= 8:
        dipendenti -= 1
        ore_turno = ore_totali / dipendenti
 
    return dipendenti, ore_turno
 
def avvia_produzione(raccolto_iniziale):
    magazzino = raccolto_iniziale.copy()
    giorno = 0
    report = []
    totale_olio = 0
 
    # Il ciclo while simula lo scorrere dei giorni logistici finché c'è prodotto da lavorare
    while sum(magazzino.values()) > 0:
        giorno += 1
 
        # Ogni giorno le macchine tornano alla loro piena capacità
        capacita_rimasta = capacita_macchine.copy()
        fatto_oggi = {"pomodori": 0, "zucchine": 0, "olive": 0}
        ore_impiegate = 0
 
        # Ordino i prodotti in base all'urgenza 
        prod_ordinati = sorted(prodotti.keys(), key=lambda x: prodotti[x]["priorita"])
 
        for p in prod_ordinati:
            se_ci_sono = magazzino[p]
            if se_ci_sono == 0:
                continue
 
            macchina_usata = prodotti[p]["macchina"]
            ore_kg = prodotti[p]["ore_per_kg"]
 
            # Verifico quanta capacità ha ancora la macchina
            max_lavorabile = capacita_rimasta[macchina_usata]
            lavorati = min(se_ci_sono, max_lavorabile)
 
            if lavorati > 0:
                magazzino[p] -= lavorati
                fatto_oggi[p] = lavorati
                capacita_rimasta[macchina_usata] -= lavorati
                ore_impiegate += (lavorati * ore_kg)
 
        # Se una giornata passa senza lavorare nulla la capacità è insufficiente
        # e il magazzino non si svuoterebbe mai: interrompo e segnalo il blocco
        if sum(fatto_oggi.values()) == 0:
            print("Capacità dei macchinari insufficiente: produzione interrotta.\n")
            break
 
        olio_del_giorno = fatto_oggi["olive"] * resa_olio
        totale_olio += olio_del_giorno
 
        operai, ore_turno = calcola_personale(ore_impiegate)
 
        report.append({
            "giorno": giorno,
            "lavorato": fatto_oggi.copy(),
            "rimanenze": magazzino.copy(),
            "operai": operai,
            "turno": ore_turno,
            "olio_oggi": olio_del_giorno
        })
 
    return report, totale_olio
 
# Esecuzione del programma principale
print("Processo produttivo agricolo\n")
 
quantita = genera_raccolto()
print("Raccolto iniziale:")
for nome, kg in quantita.items():
    print(f"{nome.capitalize()}: {kg} kg")
print()
 
storico, olio_finale = avvia_produzione(quantita)
 
# Stampa a video dei risultati giornalieri
for giornata in storico:
    print(f"Giorno {giornata['giorno']}")
 
    for nome, kg in giornata['lavorato'].items():
        if kg > 0:
            print(f"Lavorati {kg} kg di {nome}")
 
    if giornata['olio_oggi'] > 0:
        print(f"Olio estratto: {round(giornata['olio_oggi'], 1)} kg")
 
    operai = giornata['operai']
    if operai == 1:
        print(f"Personale impiegato: 1 operaio con turno da {formatta_ore(giornata['turno'])}")
    else:
        print(f"Personale impiegato: {operai} operai con turni da {formatta_ore(giornata['turno'])}")
 
    da_fare = sum(giornata['rimanenze'].values())
    if da_fare > 0:
        print("Rimanenze da lavorare domani:")
        for nome, kg in giornata['rimanenze'].items():
            if kg > 0:
                print(f"{nome}: {kg} kg")
    else:
        print("Magazzino vuoto, tutte le lavorazioni sono finite.")
    print()
 
# Tempo di lavorazione complessivo dell'intero lotto, distinto per ogni tipologia di output
ore_prodotto = {"pomodori": 0, "zucchine": 0, "olive": 0}
giorni_prodotto = {"pomodori": 0, "zucchine": 0, "olive": 0}
 
for giornata in storico:
    for nome, kg in giornata['lavorato'].items():
        if kg > 0:
            ore_prodotto[nome] += kg * prodotti[nome]["ore_per_kg"]
            giorni_prodotto[nome] += 1
 
print("Tempo di produzione complessivo per tipologia di prodotto:")
for nome, ore in ore_prodotto.items():
    print(f"{nome.capitalize()}: {quantita[nome]} kg lavorati in {formatta_ore(ore)} su {giorni_prodotto[nome]} giornate")
print()
 
totale_fresco = quantita["pomodori"] + quantita["zucchine"]
ore_totali = sum(ore_prodotto.values())
 
print("Risultati finali:")
print(f"Giornate necessarie: {len(storico)}")
print(f"Ore di lavorazione totali: {formatta_ore(ore_totali)}")
print(f"Prodotto fresco pronto per la vendita: {totale_fresco} kg")
print(f"Olio totale prodotto: {round(olio_finale, 1)} kg")
 