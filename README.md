# Brankár - Futsal

Jednoduchá hra v PyGame, kde hráč ovláda brankára a chytá padajúce lopty. Projekt je určený pre krúžok / hobby programovanie.

## Stiahnuť hru

**Windows inštalátor:**  
[Stiahnuť Goalkeeper Setup](https://github.com/damianjanuch/damianjanuch---personal-web/releases/download/v1.0.0/goalkeeper.exe)

> Vyžaduje Windows. Po inštalácii spusti Goalkeeper.exe.  

## Popis hry

Hráč ovláda brankára na spodku ihriska a snaží sa chytiť čo najviac lôpt, ktoré padajú zhora. Lopty majú rôzne typy:

- **Biela** – normálna (1 bod)
- **Oranžová** – rýchlejšia (1 bod)
- **Zlatá** – 3 body
- **Tyrkysová** – power-up, brankár sa na chvíľu zväčší (1 bod)

Hra má časový limit podľa zvolenej úrovne. Na konci sa zobrazí počet bodov, počet chytených lôpt a úspešnosť v percentách.

## Požiadavky

- Python 3.8 alebo novší
- Knižnica **pygame**

Inštalácia pygame (ak ešte nie je nainštalovaná):

```bash
pip install pygame
```

## Ako spustiť hru

1. Ulož kód do súboru, napr. `brankar.py`
2. (Voliteľné) Ak chceš zvuky, vytvor priečinok `projekt/sound/` a vlož doň súbory:
   - `catch.wav`
   - `gold.wav`
   - `powerup.wav`
   - `bounce.wav`
   - `whistle.wav`
   - `end.wav`
   
   Ak zvuky chýbajú, hra beží normálne bez nich.
3. Spusti:

```bash
python brankar.py
```

## Ovládanie

### Menu
| Klávesa | Akcia                  |
|---------|------------------------|
| M       | Prepnúť Single / Multi |
| C       | Zmeniť farbu brankára  |
| L       | Zmeniť úroveň          |
| ENTER   | Spustiť hru            |
| ESC     | Ukončiť program        |

### Počas hry
| Režim         | Ovládanie          |
|---------------|--------------------|
| Singleplayer  | Šípky doľava/doprava |
| Multiplayer   | Ľavý hráč: A / D (WASD) <br> Pravý hráč: šípky |

| Klávesa | Akcia                  |
|---------|------------------------|
| ESC     | Ukončiť program        |
| R       | Po skončení hry – návrat do menu |

## Úrovne

| Úroveň   | Max. lôpt naraz | Rýchlosť lôpt | Čas   |
|----------|------------------|---------------|-------|
| Ľahká    | 1                | pomalšia      | 60 s  |
| Stredná  | 1                | stredná       | 50 s  |
| Ťažká    | 2                | rýchlejšia    | 45 s  |
| Expert   | 2                | najrýchlejšia | 40 s  |

## Mechaniky

- **Power-up (tyrkysová lopta)**: Brankár sa na 5 sekúnd (300 snímok) zväčší na 160 % svojej šírky.
- **Skóre**: Body sa počítajú podľa typu lopty (zlatá = 3, ostatné = 1).
- **Počet chytených lôpt**: Samostatné počítadlo – koľko lôpt brankár skutočne chytil (bez ohľadu na body).
- **Úspešnosť**: Počet chytených lôpt / celkový počet vypustených lôpt × 100 %.
- Lopty sa odrážajú od bočných stien a od hornej hranice ihriska.
- Ak lopta prejde pod brankára, je stratená.

## Štruktúra kódu (stručne)

```
brankar.py
├── Konštanty a farby
├── Načítanie zvukov
├── class Goalkeeper     – pohyb, kreslenie, power-up, skóre a caught
├── class Ball           – pohyb, typy lôpt, kolízie so stenami
├── draw_field()         – kreslenie ihriska
├── draw_menu()          – menu
├── draw_end_screen()    – koncová obrazovka
└── main()               – hlavná herná slučka
```

### Hlavné triedy

- **Goalkeeper**
  - `score` – body
  - `caught` – počet chytených lôpt
  - `activate_big()` – aktivácia power-upu

- **Ball**
  - `type` – "normal", "gold", "power", "fast"
  - `update()` – pohyb a odrazy
  - `get_rect()` – na detekciu kolízie s brankárom

## Možné vylepšenia (nápady)

- Ukladanie najvyššieho skóre do súboru
- Možnosť vybrať farbu aj pre druhého hráča v multiplayeri
- Čistenie neaktívnych lôpt zo zoznamu (pri dlhších hrách)
- Viac vizuálnych efektov pri chytení
- Pauza v hre