# 🎬 Jellyfin (DomHouse)

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![version](https://img.shields.io/badge/version-v1.1.1-blue.svg)](https://github.com/SalvatoreITA/Jellyfin-DomHouse/releases)
[![license](https://img.shields.io/badge/license-Apache_2.0-yellow.svg)](LICENSE)
[![maintainer](https://img.shields.io/badge/maintainer-Salvatore_Lentini_--_DomHouse.it-green.svg)](https://www.domhouse.it)

## 📖 Descrizione

Versione personalizzata dell'integrazione **Jellyfin** di Home Assistant, con **entità che non cambiano più nome**.

L'integrazione ufficiale lega ogni `media_player` alla **sessione** di Jellyfin, che può cambiare quando il client si ricollega. Il risultato sono entità sempre nuove (`_2`, `_3`…), dispositivi doppi e automazioni che smettono di funzionare. Qui ogni client è riconosciuto dal **nome del dispositivo**: un dispositivo, una entità, sempre la stessa.

**Indice:** [Caratteristiche](#caratteristiche) · [Requisiti](#requisiti) · [Installazione](#installazione) · [Dall'integrazione ufficiale](#passaggio) · [Entità](#entita) · [Card](#card) · [Problemi comuni](#problemi) · [Tornare all'ufficiale](#ritorno)

<a id="caratteristiche"></a>

## ✨ Caratteristiche

- **Entità stabili**: restano le stesse anche se il client si ricollega, si aggiorna o cambia il suo ID interno.
- **Niente dispositivi doppi**: ad esempio la stessa Fire TV che compare due volte dopo un aggiornamento dell'app.
- **Comandi alla sessione giusta**: play, pausa, volume e telecomando vanno sempre alla sessione attuale.
- **Più sessioni sullo stesso dispositivo**: viene mostrata quella in riproduzione, altrimenti la più recente.
- **Pulizia automatica** delle vecchie entità, una volta sola, al primo avvio.
- **Tutto il resto come l'originale**: libreria multimediale, sensore dei client attivi, telecomando e azioni.

<a id="requisiti"></a>

## 📋 Requisiti

- Home Assistant **2026.11** o successivo.
- Un server **Jellyfin** raggiungibile da Home Assistant.

<a id="installazione"></a>

## 📦 Installazione

> ⚠️ Se usi già l'integrazione ufficiale, leggi prima [cosa succede al primo avvio](#passaggio).

### Opzione A — HACS (consigliata)

1. In HACS apri il menu **⋮ → Repository personalizzati**.
2. Incolla `https://github.com/SalvatoreITA/Jellyfin-DomHouse`, tipo **Integrazione**, poi **Aggiungi**.
3. Cerca **Jellyfin (DomHouse)**, installalo e **riavvia** Home Assistant.

### Opzione B — Manuale

1. Copia la cartella `custom_components/jellyfin/` dentro `config/custom_components/`.
2. **Riavvia** Home Assistant.

Se non avevi ancora Jellyfin, vai in **Impostazioni → Dispositivi e servizi → Aggiungi integrazione**, cerca **Jellyfin** e inserisci indirizzo del server, nome utente e password.

<a id="passaggio"></a>

## 🔁 Passaggio dall'integrazione ufficiale

Questo componente **prende il posto** di quello ufficiale: la configurazione resta e non devi reinserire nulla.

Al primo avvio vengono **eliminate una volta sola** le vecchie entità `media_player` e `remote` di Jellyfin con i relativi dispositivi, poi vengono ricreate pulite, una per dispositivo. Il server e il sensore dei client attivi non vengono toccati.

> ⚠️ Nomi, aree ed etichette che avevi dato alle vecchie entità vanno reimpostati. Controlla anche le automazioni e le card che usavano entità con `_2` o `_3`.

Un client compare in Home Assistant quando è collegato a Jellyfin: se ne manca uno, apri l'app su quel dispositivo.

<a id="entita"></a>

## 📊 Entità create

| Entità | Cosa indica |
| ----- | ----- |
| `media_player.<dispositivo>` | Una per ogni client: stato, titolo, copertina, avanzamento e comandi. |
| `remote.<dispositivo>` | Telecomando, per i client che lo supportano. |
| `sensor.<server>_…` | Numero di client che stanno riproducendo. |

<a id="card"></a>

## 🎨 Card Lovelace

Per vedere cosa è in riproduzione e comandarlo dalla plancia c'è la **[DomHouse Jellyfin Card](https://github.com/SalvatoreITA/domhouse-jellyfin-card)**.

<a id="problemi"></a>

## 🔧 Problemi comuni

- **Due dispositivi diventano uno solo**: hanno lo stesso nome, ad esempio due PC che si chiamano entrambi *Chrome*. In Jellyfin vai in **Dashboard → Dispositivi** e rinominane uno con la matita.
- **Ho rinominato un dispositivo in Jellyfin e c'è un'entità nuova**: è normale, il nome è ciò che lo identifica. Elimina il vecchio dispositivo da Home Assistant.
- **Sto guardando un film ma il client risulta inattivo**: controlla in Jellyfin, tra i dispositivi attivi, che il film compaia. Se nell'app hai scelto un lettore esterno, Jellyfin può non sapere cosa stai guardando.
- **"We found a custom integration jellyfin…"** nel log: è l'avviso normale di Home Assistant per tutti i custom component.

<a id="ritorno"></a>

## ↩️ Tornare all'integrazione ufficiale

Disinstalla da HACS, oppure elimina `config/custom_components/jellyfin/`, e riavvia. La configurazione resta, ma le entità tornano legate alla sessione. Finché usi questa versione, gli aggiornamenti dell'integrazione ufficiale non vengono applicati.

## ☕ Supporta il Progetto

Ogni piccolo supporto fa un'enorme differenza: mi aiuta a mantenere vivo l'entusiasmo e mi stimola a creare e condividere nuove soluzioni per la community. Grazie di cuore per il tuo aiuto! 🚀

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/salvatore_dh)

## 📄 Licenza

Deriva dall'integrazione Jellyfin di [Home Assistant](https://github.com/home-assistant/core) ed è distribuito con la stessa licenza, [Apache 2.0](LICENSE). Le modifiche sono elencate in [NOTICE](NOTICE). Progetto non affiliato a Jellyfin o a Home Assistant.

## ❤️ Crediti
Sviluppato da [Salvatore Lentini - DomHouse.it](https://www.domhouse.it)
