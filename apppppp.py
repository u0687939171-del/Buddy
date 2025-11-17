import streamlit as st
import requests
import datetime
import re
import wikipedia
import random
import string
import os

# =================================================================
# 🔑 CHIAVI API E CONFIGURAZIONI (INSERISCI LE TUE CHIAVI QUI!)
# =================================================================
# ⚠️ IMPORTANTE: SOSTITUISCI I SEGNAPOSTO CON LE TUE CHIAVI REALI ⚠️

# 1. Meteo Reale (OpenWeatherMap - KEY RICHIESTA)
METEO_API_KEY = "34a2b5e52bd64d93d37e87e5b56a073a"
BASE_METEO_URL = "http://api.openweathermap.org/data/2.5/weather"

# 2. Conversione Valuta (ExchangeRate-API - KEY RICHIESTA)
VALUTA_API_KEY = "6762343963cacaec29e15c03" 
BASE_VALUTA_URL = f"https://v6.exchangerate-api.com/v6/{VALUTA_API_KEY}/latest/"

# 3. Dizionario e Tesauro (Merriam-Webster - KEY RICHIESTA)
MERRIAM_WEBSTER_KEY = "b1980894-65ab-4d7e-be4c-5d4f2b92e067" 
DIZIONARIO_URL = f"https://www.dictionaryapi.com/api/v3/references/collegiate/json/"

# 4. ANSA/Notizie (GNews API - KEY RICHIESTA)
GNEWS_API_KEY = "99a7fe7cbfa85f9403d1639011dc457b" 
GNEWS_URL = "https://gnews.io/api/v4/search"

# 5. Fusi Orari (WorldTimeAPI - NO KEY)
WORLD_TIME_URL = "http://worldtimeapi.org/api/timezone/"

# Configurazioni e Variabili Globali
try:
    wikipedia.set_lang("it")
except Exception:
    pass

lista_personale = []
numero_segreto = None
tentativi_rimasti = 0


# =================================================================
# 🌐 FUNZIONI API (Logica Esterna e Connessioni Web)
# =================================================================

def ottieni_meteo_reale(citta):
    """Recupera le previsioni meteo attuali per una città specifica (OpenWeatherMap)."""
    
    if METEO_API_KEY == "34a2b5e52bd64d93d37e87e5b56a073a":
        return "⚠️ CHIAVE MANCANTE: Inserisci la chiave API di OpenWeatherMap per il meteo."
        
    parametri = {
        'q': citta, 'appid': METEO_API_KEY, 'units': 'metric', 'lang': 'it'
    }
    
    try:
        risposta = requests.get(BASE_METEO_URL, params=parametri)
        risposta.raise_for_status() 
        dati = risposta.json()
        
        if dati.get('cod') != 200:
            return f"❌ Impossibile trovare i dati meteo per '{citta}'. Verifica l'ortografia."

        temperatura = dati['main']['temp']
        descrizione = dati['weather'][0]['description']
        umidita = dati['main']['humidity']
        vento_velocita = dati['wind']['speed']
        
        return (
            f"🌦️ **Meteo a {citta.title()}:**\n\n"
            f"- **Temperatura:** {temperatura:.1f}°C\n"
            f"- **Condizioni:** {descrizione.title()}\n"
            f"- **Umidità:** {umidita}%\n"
            f"- **Vento:** {vento_velocita} m/s"
        )

    except requests.exceptions.RequestException:
        return "Errore di connessione al servizio meteo."
    except Exception:
        return f"Si è verificato un errore durante il recupero meteo per {citta}."

def converti_valuta(valore_str, da_valuta, a_valuta):
    """Converte una valuta in un'altra tramite ExchangeRate-API."""
    try:
        valore = float(valore_str)
        da_valuta = da_valuta.upper()
        a_valuta = a_valuta.upper()
    except ValueError:
        return "Devi specificare un valore numerico valido."
        
    if VALUTA_API_KEY == "6762343963cacaec29e15c03":
        return "⚠️ CHIAVE MANCANTE: Inserisci la chiave API di ExchangeRate-API per la conversione valuta."
        
    try:
        url = BASE_VALUTA_URL + da_valuta
        risposta = requests.get(url)
        risposta.raise_for_status()
        dati = risposta.json()
        
        if dati.get('result') == 'error' or a_valuta not in dati['conversion_rates']:
             return f"Errore valuta. Verifica la chiave e i codici (es. USD, EUR)."

        tasso = dati['conversion_rates'][a_valuta]
        risultato = valore * tasso
        
        return f"**{valore:.2f} {da_valuta}** equivalgono a **{risultato:.2f} {a_valuta}** (Tasso: {tasso:.4f})"

    except requests.exceptions.RequestException:
        return "Errore di connessione al servizio di cambio valuta."

def cerca_definizione(parola):
    """Cerca la definizione di una parola (in Inglese) tramite Merriam-Webster."""
    
    if MERRIAM_WEBSTER_KEY == "b1980894-65ab-4d7e-be4c-5d4f2b92e067":
        return "⚠️ CHIAVE MANCANTE: Inserisci la chiave API di Merriam-Webster per usare il dizionario."
    
    parola = parola.strip().lower()
    url = DIZIONARIO_URL + parola + "?key=" + MERRIAM_WEBSTER_KEY
    
    try:
        risposta = requests.get(url)
        risposta.raise_for_status()
        dati = risposta.json()
        
        if not dati or (isinstance(dati[0], str) and dati[0] != parola):
            suggerimenti = ", ".join(dati[:5]) if isinstance(dati, list) else "Nessuno."
            return f"❌ **Parola non trovata.** Suggerimenti: {suggerimenti}"

        definizione_raw = dati[0].get('shortdef', ['Definizione non disponibile.'])[0]
        tipo_parola = dati[0].get('fl', 'sconosciuto')
        definizione_pulita = re.sub(r'\{.*?\}', '', definizione_raw).strip()

        return f"📖 **{parola.title()}** *({tipo_parola})*:\n\n> {definizione_pulita}"

    except requests.exceptions.RequestException:
        return "Errore di connessione al servizio dizionario."

def ottieni_ora_mondiale(citta_o_zona):
    """Restituisce l'ora corrente per una specifica zona (WorldTimeAPI - NO KEY)."""
    
    mappa_zone = {
        'tokyo': 'Asia/Tokyo', 'new york': 'America/New_York',
        'londra': 'Europe/London', 'roma': 'Europe/Rome', 
        'sydney': 'Australia/Sydney', 'dubai': 'Asia/Dubai',
    }
    
    input_norm = citta_o_zona.strip().lower()
    zona = mappa_zone.get(input_norm, input_norm.replace(" ", "_")) 
    url = WORLD_TIME_URL + zona
    
    try:
        risposta = requests.get(url)
        risposta.raise_for_status()
        dati = risposta.json()
        
        if 'error' in dati:
             return f"⚠️ Errore: Zona o città '{citta_o_zona.title()}' non riconosciuta. Prova 'Europe/London'."

        ora_attuale_utc = dati['datetime']
        fuso_orario = dati['timezone']
        
        ora_locale_dt = datetime.datetime.fromisoformat(ora_attuale_utc)
        solo_data = ora_locale_dt.strftime('%d/%m/%Y')
        solo_ora = ora_locale_dt.strftime('%H:%M:%S')
        
        return f"⏰ L'ora attuale a **{fuso_orario.split('/')[-1].replace('_', ' ')}** ({fuso_orario}) è:\n\n### **{solo_ora}** ({solo_data})"

    except requests.exceptions.RequestException:
        return f"Errore di rete o zona '{citta_o_zona.title()}' non trovata."

def cerca_elemento_chimico(nome_o_simbolo):
    """Cerca informazioni su un elemento chimico (Simple Periodic Table API - NO KEY)."""
    
    all_elements_url = "https://neelpatel05.dev/api/element-finder/all"
    
    try:
        risposta = requests.get(all_elements_url)
        risposta.raise_for_status()
        elementi = risposta.json()
        
        nome_o_simbolo_norm = nome_o_simbolo.strip().lower()
        
        elemento_trovato = next((
            e for e in elementi if e['name'].lower() == nome_o_simbolo_norm or 
                                   e['symbol'].lower() == nome_o_simbolo_norm
        ), None)
        
        if elemento_trovato:
            nome = elemento_trovato['name']
            simbolo = elemento_trovato['symbol']
            numero_atomico = elemento_trovato['atomicNumber']
            peso_atomico = elemento_trovato['atomicMass']
            
            return (
                f"⚛️ **{nome}** ({simbolo}):\n\n"
                f"- **Numero Atomico:** {numero_atomico}\n"
                f"- **Massa Atomica:** {peso_atomico} u\n"
                f"- **Punto di Fusione:** {elemento_trovato.get('meltingPoint', 'N/D')} K"
            )
        else:
            return f"❌ Elemento chimico *{nome_o_simbolo.title()}* non trovato nel database."

    except requests.exceptions.RequestException:
        return "Errore di connessione al servizio elementi chimici."

def ottieni_notizie_ansa(query="Italia"):
    """Cerca le ultime notizie ANSA o le principali notizie italiane tramite GNews API."""
    
    if GNEWS_API_KEY == "99a7fe7cbfa85f9403d1639011dc457b":
        return "⚠️ CHIAVE MANCANTE: Devi inserire la tua chiave API di GNews per cercare notizie (ANSA)."

    full_query = f"{query} ANSA"
    
    parametri = {
        'q': full_query, 'lang': 'it', 'country': 'it', 'max': 5, 'apikey': GNEWS_API_KEY
    }
    
    try:
        risposta = requests.get(GNEWS_URL, params=parametri)
        risposta.raise_for_status()
        dati = risposta.json()
        
        articoli = dati.get('articles', [])
        
        if not articoli:
            return f"Non ho trovato notizie ANSA recenti per la query: *{query}*."

        risultato_md = f"📰 **Ultime notizie da fonti Italiane (cercando ANSA) per '{query}'**:\n\n"
        
        for i, articolo in enumerate(articoli):
            titolo = articolo['title']
            fonte = articolo['source']['name']
            url = articolo['url']
            
            risultato_md += f"{i+1}. **{titolo}** (Fonte: {fonte})\n"
            risultato_md += f"[Leggi l'articolo qui]({url})\n\n"
            
        return risultato_md

    except requests.exceptions.RequestException:
        return "Errore di connessione al servizio notizie."
    except Exception as e:
        return f"Si è verificato un errore: {e}"


# =================================================================
# ⚙️ FUNZIONI DI UTILITY E LOGICA INTERNA
# =================================================================

def cerca_wikipedia(query):
    """Cerca un riassunto su Wikipedia in italiano."""
    try:
        riassunto = wikipedia.summary(query, sentences=2, auto_suggest=False)
        pagina = wikipedia.page(query, auto_suggest=False)
        return f"**{pagina.title}**\n\n{riassunto}\n\n[Leggi di più qui: {pagina.url}]"
    except wikipedia.exceptions.PageError:
        return f"Non ho trovato una pagina esatta per '{query}'."
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Ci sono molte opzioni per '{query}'. Opzioni: {e.options[:3]}"
    except Exception:
        return "Si è verificato un errore durante la ricerca su Wikipedia."

def genera_password(lunghezza=12):
    """Genera una password casuale."""
    caratteri = string.ascii_letters + string.digits + string.punctuation
    password = [random.choice(c) for c in [string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation]]
    password += random.choices(caratteri, k=lunghezza - len(password))
    random.shuffle(password)
    return "".join(password)

def ottieni_ora():
    return f"Sono le **{datetime.datetime.now().strftime('%H:%M:%S')}**."

def ottieni_data():
    return f"Oggi è **{datetime.date.today().strftime('%A, %d %B %Y')}**."

def calcola_espressione(espressione):
    try:
        risultato = eval(espressione)
        return f"Il risultato di **{espressione}** è: **{risultato}**"
    except (SyntaxError, NameError, TypeError):
        return "Errore nel calcolo. Usa solo numeri e operatori (+, -, *, /)."
    except ZeroDivisionError:
        return "Errore: Divisione per zero non consentita."

def gestisci_lista(azione, elemento=None):
    global lista_personale
    
    if azione == "aggiungi" and elemento:
        lista_personale.append(elemento)
        return f"Ho aggiunto **{elemento}** alla tua lista."
    elif azione == "mostra":
        if not lista_personale: return "La tua lista è vuota."
        output = "Ecco i tuoi elementi:\n"
        for i, item in enumerate(lista_personale, 1): output += f"{i}. {item}\n"
        return output
    elif azione == "rimuovi":
        try:
            indice = int(elemento) - 1
            if 0 <= indice < len(lista_personale):
                elemento_rimosso = lista_personale.pop(indice)
                return f"Ho rimosso **{elemento_rimosso}** dalla tua lista."
            else:
                return "Numero non valido."
        except ValueError:
            return "Per rimuovere, devi specificare il numero (es. 'rimuovi 2')."
    return "Azione lista non riconosciuta."

def inizia_gioco():
    global numero_segreto, tentativi_rimasti
    numero_segreto = random.randint(1, 100)
    tentativi_rimasti = 7
    return f"Ok! Ho scelto un numero tra **1 e 100**. Hai **{tentativi_rimasti}** tentativi. Prova a indovinare!"

def gioca(tentativo_str):
    global numero_segreto, tentativi_rimasti
    if numero_segreto is None: return "Il gioco non è attivo. Usa 'gioca' per iniziare."
    try: tentativo = int(tentativo_str)
    except ValueError: return "Inserisci un numero valido."
    
    tentativi_rimasti -= 1
    if tentativo == numero_segreto:
        risposta = f"🎉 **HAI INDOVINATO!** Il numero era {numero_segreto}."
        numero_segreto = None
        return risposta
    elif tentativi_rimasti == 0:
        risposta = f"❌ **Hai finito i tentativi!** Il numero segreto era {numero_segreto}."
        numero_segreto = None
        return risposta
    elif tentativo < numero_segreto:
        return f"Il tuo numero è troppo **basso**! Ti restano {tentativi_rimasti} tentativi."
    else:
        return f"Il tuo numero è troppo **alto**! Ti restano {tentativi_rimasti} tentativi."


# =================================================================
# 🚀 FUNZIONE PRINCIPALE DI DISPATCHER (Smistamento Comandi)
# =================================================================

def assistente_multiuso(input_utente):
    global numero_segreto
    domanda = input_utente.lower().strip()
    
    # 0. Gioco
    if numero_segreto is not None and domanda.isdigit(): return gioca(domanda)
    if "gioca" in domanda or "indovina numero" in domanda: return inizia_gioco()
    
    # --- API Avanzate ---
    
    # Meteo
    if "meteo" in domanda or "previsioni" in domanda:
        parole = domanda.split()
        citta = [p for p in parole if len(p) > 2 and p not in ['il', 'di', 'a', 'per']]
        citta_query = " ".join(citta) if citta else "Roma" 
        return ottieni_meteo_reale(citta_query)

    # Fusi Orari
    match_ora = re.search(r"che ora è a (.+)|fuso orario di (.+)|dimmi l'ora a (.+)", domanda)
    if match_ora:
        citta_o_zona = match_ora.group(1) or match_ora.group(2) or match_ora.group(3)
        return ottieni_ora_mondiale(citta_o_zona.strip())

    # Dizionario
    match_def = re.search(r"(cos'è|cosa significa|definizione di|significato di) (.+)", domanda)
    if match_def:
        parola = match_def.group(2).strip().replace("?", "")
        risultato = cerca_definizione(parola)
        return f"{risultato}\n\n*(Nota: Il dizionario di Merriam-Webster è in lingua inglese.)*"
        
    # Elementi Chimici
    match_chimica = re.search(r"(elemento|chimico|simbolo|atomico) (.*)", domanda)
    if match_chimica:
        query = match_chimica.group(2).strip().replace("il ", "").replace("l'", "").replace("di ", "")
        if len(query) > 0: return cerca_elemento_chimico(query)
    
    # ANSA/Notizie
    if "notizie ansa" in domanda or "ultime notizie" in domanda:
        query_notizie = domanda.replace("notizie ansa", "").replace("ultime notizie", "").strip()
        query_notizie = query_notizie if query_notizie else "Italia"
        return ottieni_notizie_ansa(query_notizie)
    
    # Conversione Valuta
    match_valuta = re.search(r'converti\s+([\d\.]+)\s+([a-z]{3})\s+in\s+([a-z]{3})', domanda)
    if match_valuta:
        valore, da_valuta, a_valuta = match_valuta.groups()
        return converti_valuta(valore, da_valuta, a_valuta)
        
    # --- Funzionalità Base ---
    
    # Liste
    if "aggiungi a lista" in domanda:
        elemento = domanda.split("aggiungi a lista", 1)[1].strip()
        return gestisci_lista("aggiungi", elemento) if elemento else "Cosa dovrei aggiungere?"
    elif "mostra lista" in domanda:
        return gestisci_lista("mostra")
    elif "rimuovi" in domanda and domanda.split()[-1].isdigit():
        return gestisci_lista("rimuovi", domanda.split()[-1])
    
    # Tempo/Utility
    elif "che ore sono" in domanda or "ora attuale" in domanda:
        return ottieni_ora()
    elif "che giorno è" in domanda or "che data è" in domanda:
        return ottieni_data()
    elif "password" in domanda or "crea chiave" in domanda:
        return f"Ecco una password sicura: **{genera_password()}**"
    
    # Wikipedia/Calcoli
    elif "cerca" in domanda or "dimmi di" in domanda:
        query = domanda.split("cerca", 1)[1].strip() if "cerca" in domanda else domanda.split("dimmi di", 1)[1].strip()
        return cerca_wikipedia(query) if query else "Cosa dovrei cercare?"
            
    elif any(op in domanda for op in ['+', '-', '*', '/', 'calcola', 'quanto fa']):
        espressione = domanda.split("calcola", 1)[1].strip().replace(' ', '')
        return calcola_espressione(espressione)

    elif "aiuto" in domanda or "comandi" in domanda:
        return (
            "Ecco i comandi principali:\n"
            "* **Meteo:** 'meteo Roma'\n"
            "* **Notizie:** 'notizie ansa' / 'ultime notizie calcio'\n"
            "* **Fusi Orari:** 'che ora è a tokyo'\n"
            "* **Dizionario (ENG):** 'cosa significa universe'\n"
            "* **Chimica:** 'elemento oro' / 'simbolo C'\n"
            "* **Valuta:** 'converti 50 eur in usd'\n"
            "* **Ricerca/Info:** 'cerca la luna', 'che ore sono', 'crea password'\n"
            "* **Liste/Gioco:** 'aggiungi a lista latte', 'mostra lista', 'gioca'"
        )

    else:
        return "Non ho capito. Prova con 'aiuto' per vedere tutti i comandi che posso eseguire."

# =================================================================
# 💻 INTERFACCIA STREAMLIT (Per l'uso da Web App/Telefono)
# =================================================================

def main():
    st.set_page_config(page_title="Assistente Multi-API", layout="wide")
    st.title("🤖 Assistente Interattivo Multi-API")
    st.markdown("Chiedimi il meteo, l'ora, definizioni, dati chimici o notizie!")

    # Inizializza la cronologia della chat
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Visualizza i messaggi precedenti
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Gestione dell'input dell'utente
    if user_prompt := st.chat_input("Scrivi qui la tua domanda..."):
        
        # 1. Aggiungi il messaggio utente alla cronologia
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        # 2. Ottieni la risposta dall'assistente
        try:
            risposta_assistente = assistente_multiuso(user_prompt)
        except Exception as e:
            risposta_assistente = f"Si è verificato un errore critico durante l'esecuzione: {e}"

        # 3. Visualizza la risposta e aggiungila alla cronologia
        with st.chat_message("assistant"):
            st.markdown(risposta_assistente)
            st.session_state.messages.append({"role": "assistant", "content": risposta_assistente})

# Esegui l'applicazione Streamlit
if __name__ == "__main__":
    main()