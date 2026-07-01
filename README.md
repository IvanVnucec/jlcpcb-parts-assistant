# JLCPCB AI Agent

**Intelligent AI-powered assistant for searching JLCPCB components and importing them into KiCad.**

It uses an LLM (via OpenRouter) with carefully designed tools to perform **smart parametric searches** on JLCPCB’s catalog — significantly better than simple keyword searches.

https://github.com/user-attachments/assets/9a4fdb3d-c7d4-4110-834d-22e1bf9274c4

## Features

- Natural language interface to find electronic parts
- **One-command import** of symbol + footprint + 3D model directly into your KiCad project

## See Results For Some Prompts

<details>
<summary>Find a 100nF 0603 capacitor with at least 100k stock</summary>

```shell
OPENROUTER_API_KEY=sk-or-... OPENROUTER_MODEL=deepseek/deepseek-v4-flash python jlcpcb_parts_assistant.py Find a 100nF 0603 capacitor with at least 100k stock
```

```txt
Here are the best 100nF 0603 capacitors with ample stock (all well above 100k):

---

**YAGEO CC0603KRX7R9BB104**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 50V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C14663
- Stock: 20,914,843
- Price: $0.0118

**Samsung Electro-Mechanics CL10B104KB8NNNC**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 50V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C1591
- Stock: 6,927,667
- Price: $0.0235

**muRata GRM188R71H104KA93D**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 50V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C77055
- Stock: 1,700,455
- Price: $0.0196

**Samsung Electro-Mechanics CL10B104KC8NNNC**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 100V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C15725
- Stock: 1,648,547
- Price: $0.0219

**FOJAN FCC0603B104K500CT**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 50V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C5137636
- Stock: 1,194,283
- Price: $0.0177

**Samsung Electro-Mechanics CL10B104KO8NNNC**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 16V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C66501
- Stock: 1,008,390
- Price: $0.0072

**Samsung Electro-Mechanics CL10B104KA8NNNC**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 25V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C1590
- Stock: 991,288
- Price: $0.0132

**Walsin 0603B104K500CT**
- Capacitance: 100nF
- Package: 0603
- Voltage Rating: 50V
- Tolerance: ±10%
- Temperature Coefficient: X7R
- Link: https://jlcpcb.com/partdetail/C314282
- Stock: 645,705
- Price: $0.019

---

All of these are 100nF ±10% X7R in 0603 package, with stock levels far exceeding the 100k minimum. The cheapest option is the Samsung CL10B104KO8NNNC (16V) at $0.0072 with over 1M stock. The YAGEO CC0603KRX7R9BB104 has the highest stock (~21M) at a very competitive price of $0.0118.
```

</details>

<details>
<summary>Look for a 3.3V LDO in SOT-23-5 package</summary>

```shell
OPENROUTER_API_KEY=sk-or-... OPENROUTER_MODEL=deepseek/deepseek-v4-flash python jlcpcb_parts_assistant.py Look for a 3.3V LDO in SOT-23-5 package
```

```txt
Here are the best 3.3V fixed-output LDOs in SOT-23-5 package available at JLCPCB, sorted by stock:

---

**MICRONE ME6211C33M5G-N**
- Output Voltage: 3.3V Fixed
- Output Current: 500mA
- Dropout Voltage: 120mV @ 100mA
- Input Voltage Max: 6V
- Quiescent Current: 60uA
- PSRR: 70dB @ 1kHz
- Features: Enable, Over Current Protection, Short Circuit Protection
- Link: https://jlcpcb.com/partdetail/C82942
- Stock: 335,987
- Price: $0.0503

**UMW XC6219B332MR**
- Output Voltage: 3.3V Fixed
- Output Current: 300mA
- Dropout Voltage: 280mV @ 100mA
- Input Voltage Max: 7V
- Quiescent Current: 15uA
- PSRR: 40dB @ 1kHz
- Features: Enable, Over Current Protection, Short Circuit Protection
- Link: https://jlcpcb.com/partdetail/C347386
- Stock: 291,690
- Price: $0.0387

**TECH PUBLIC TPLP5907MFX-3.3**
- Output Voltage: 3.3V Fixed
- Output Current: 300mA
- Dropout Voltage: 200mV @ 300mA
- Input Voltage Max: 5.5V
- Quiescent Current: 2uA (ultra-low)
- PSRR: 75dB @ 1kHz
- Features: Enable, Over Current Protection, Over Temperature Protection
- Link: https://jlcpcb.com/partdetail/C5370990
- Stock: 263,394
- Price: $0.0978

**MaxLinear SPX3819M5-L-3-3/TR**
- Output Voltage: 3.3V Fixed
- Output Current: 500mA
- Dropout Voltage: 340mV @ 500mA
- Input Voltage Max: 16V
- Quiescent Current: 90uA
- PSRR: 70dB
- Features: Enable, Over Current Protection, Over Temperature Protection
- Link: https://jlcpcb.com/partdetail/C9055
- Stock: 161,283
- Price: $0.176

**ST STLQ015M33R**
- Output Voltage: 3.3V Fixed
- Output Current: 150mA
- Dropout Voltage: 112mV @ 150mA
- Input Voltage Max: 5.5V
- Quiescent Current: 1.4uA (ultra-low)
- PSRR: 40dB @ 1kHz
- Features: Over Current Protection
- Link: https://jlcpcb.com/partdetail/C136154
- Stock: 137,089
- Price: $0.4181

**MICRONE ME6215C33M5G**
- Output Voltage: 3.3V Fixed
- Output Current: 300mA
- Dropout Voltage: 160mV @ 100mA
- Input Voltage Max: 18V
- Quiescent Current: 6uA
- Features: Enable, Over Current Protection, Short Circuit Protection
- Link: https://jlcpcb.com/partdetail/C84119
- Stock: 114,894
- Price: $0.09

**MSKSEMI RT9013-33GB-MS**
- Output Voltage: 3.3V Fixed
- Output Current: 500mA
- Dropout Voltage: 100mV @ 100mA
- Input Voltage Max: 5.5V
- Quiescent Current: 60uA
- PSRR: 75dB @ 1kHz
- Features: Enable, Over Current Protection, Short Circuit Protection
- Link: https://jlcpcb.com/partdetail/C7434207
- Stock: 111,568
- Price: $0.0583

**TI LP2985-33DBVR**
- Output Voltage: 3.3V Fixed
- Output Current: 150mA
- Dropout Voltage: 575mV @ 150mA
- Input Voltage Max: 16V
- Quiescent Current: 850uA
- PSRR: 45dB @ 1kHz
- Features: Enable, Over Current Protection, Over Temperature Protection, Short Circuit Protection
- Link: https://jlcpcb.com/partdetail/C95414
- Stock: 108,292
- Price: $0.2853

**DIODES AP2112K-3.3TRG1**
- Output Voltage: 3.3V Fixed
- Output Current: 600mA
- Dropout Voltage: 250mV @ 600mA
- Input Voltage Max: 6V
- Quiescent Current: 55uA
- PSRR: 65dB @ 1kHz
- Features: Enable, Over Current Protection, Thermal Shutdown
- Link: https://jlcpcb.com/partdetail/C51118
- Stock: 61,983
- Price: $0.1556

**TI TPS7A2033PDBVR**
- Output Voltage: 3.3V Fixed
- Output Current: 300mA
- Dropout Voltage: 140mV @ 300mA
- Input Voltage Max: 6V
- Quiescent Current: 8.5uA
- PSRR: 65dB @ 100kHz
- Features: Enable, Over Current Protection
- Link: https://jlcpcb.com/partdetail/C2862740
- Stock: 55,617
- Price: $0.1927

**Megain MG6226T5-33**
- Output Voltage: 3.3V Fixed
- Output Current: 300mA
- Dropout Voltage: 500mV @ 300mA
- Input Voltage Max: 5.5V
- Quiescent Current: 500nA (ultra-low)
- PSRR: 45dB @ 1kHz
- Features: Over Current Protection, Short Circuit Protection, Thermal Shutdown
- Link: https://jlcpcb.com/partdetail/C42411005
- Stock: 41,969
- Price: $0.0235

**BL BL9161G-33BARN**
- Output Voltage: 3.3V Fixed
- Output Current: 300mA
- Dropout Voltage: 205mV @ 300mA
- Input Voltage Max: 6V
- Quiescent Current: 110uA
- PSRR: 75dB @ 217Hz
- Features: Over Current Protection, Over Temperature Protection
- Link: https://jlcpcb.com/partdetail/C2902574
- Stock: 41,699
- Price: $0.0391
```

</details>

<details>
<summary>What are good alternatives to LM358?</summary>

```shell
OPENROUTER_API_KEY=sk-or-... OPENROUTER_MODEL=deepseek/deepseek-v4-flash python jlcpcb_parts_assistant.py What are good alternatives to LM358?
```

```txt
The LM358 is a classic dual general-purpose op-amp. Here are several good alternatives available on JLCPCB, grouped by use case:

---

**Pin-Compatible Drop-in Replacements (Same-function, SOIC-8/DIP-8):**

**TI LM2904DR** - Industrial temp range version
- Supply: 3V~32V
- Bandwidth: 700kHz
- Slew Rate: 0.3V/us
- Channels: 2
- Temp Range: -40°C~+125°C
- Package: SOIC-8
- Link: https://jlcpcb.com/partdetail/C7934
- Stock: 87772
- Price: $0.0765

**onsemi LM2904DR2G** - Industrial temp alternative
- Supply: 3V~32V
- Bandwidth: 700kHz (typical)
- Offset Voltage: 2mV
- Temp Range: -40°C~+105°C
- Package: SOIC-8
- Link: https://jlcpcb.com/partdetail/C18229
- Stock: 298420
- Price: $0.0659

---

**Low-Voltage / Rail-to-Rail Alternatives:**

**TI LMV358IDR** - Low voltage, rail-to-rail output
- Supply: 2.7V~5.5V
- Bandwidth: 1MHz
- Slew Rate: 1V/us
- Features: Rail-to-Rail Output
- Package: SOIC-8
- Link: https://jlcpcb.com/partdetail/C63813
- Stock: 53756
- Price: $0.1761

**3PEAK LMV358B-SR** - Low voltage, rail-to-rail I/O, low cost
- Supply: 2.5V~5.5V
- Bandwidth: 1MHz
- Features: Rail-to-Rail Input & Output
- Package: SOIC-8
- Link: https://jlcpcb.com/partdetail/C248569
- Stock: 55935
- Price: $0.0816

**Gainsil LMV358-SR** - Budget friendly rail-to-rail I/O
- Supply: 2.1V~5.5V
- Bandwidth: 1MHz
- Features: Rail-to-Rail Input & Output
- Package: SOP-8
- Link: https://jlcpcb.com/partdetail/C362274
- Stock: 56704
- Price: $0.1163

---

**Higher Performance Alternatives (better specs):**

**TI NE5532DR** - Lower noise, higher bandwidth
- Supply: Up to ±15V (30V)
- Bandwidth: 10MHz
- Slew Rate: 9V/us
- Noise: 5nV/√Hz
- Package: SOIC-8
- Link: https://jlcpcb.com/partdetail/C7426
- Stock: 90728
- Price: $0.105

**UTC TL072G** - JFET input, very high input impedance
- Supply: Up to ±18V (36V)
- Bandwidth: 4MHz
- Slew Rate: 10V/us
- Input Bias: 200pA (very low)
- Package: SOP-8
- Link: https://jlcpcb.com/partdetail/C108153
- Stock: 3093
- Price: $0.188

---

**Ultra-Low Power / Precision Alternative:**

**MICROCHIP MCP6002T-I/SN** - Rail-to-rail I/O, very popular
- Supply: 1.8V~6V
- Bandwidth: 1MHz
- Quiescent Current: 100uA/ch
- Features: Rail-to-Rail Input & Output
- Package: SOIC-8
- Link: https://jlcpcb.com/partdetail/C7377
- Stock: 239590
- Price: $0.2765

---

**Summary / Quick Reference:**
- **LM2904** = drop-in, wider temperature range (best direct replacement)
- **LMV358** = for 3.3V/5V low-voltage designs with rail-to-rail
- **NE5532** = better audio performance (lower noise, higher speed)
- **TL072** = JFET input (high impedance, low bias current)
- **MCP6002** = rail-to-rail I/O, low power, great for battery gear

Do you have a specific application in mind? I can help narrow down which alternative fits best.
```

</details>

## Requirements

- Python 3.10+
- OpenRouter API key

## Usage

**Direct prompting:**

```bash
OPENROUTER_API_KEY=sk-or-... OPENROUTER_MODEL=deepseek/deepseek-v4-flash python jlcpcb_parts_assistant.py 0603 4k7 1% resistor
```

**Import PART directly into KiCad:**

```bash
python jlcpcb_parts_assistant.py \
  --kicad-project-file /path/to/your/project.kicad_pro \
  --symbols-lib symbols.kicad_sym \
  --footprints-lib footprints.pretty \
  "Import C123456 into my project"
```

## Command Line Options

```bash
OPENROUTER_API_KEY=[...] OPENROUTER_MODEL=[...] python jlcpcb_parts_assistant.py [prompt] \
  [--kicad-project-file PATH] \
  [--symbols-lib PATH] \
  [--footprints-lib PATH]
```

## How It Works

The agent follows a smart strategy when searching for parts:

1. **Parametric search first** (recommended)
   - Detect correct category
   - Detect correct subcategory
   - Get available filter parameters
   - Apply the most relevant filters
   - Search with filters + sort by stock (by default)

2. **Keyword fallback** (only when needed)
   - Analyzes real part descriptions from JLCPCB
   - Constructs precise keywords that match JLCPCB’s naming style

3. **Clean presentation**
   - One part per block
   - Key properties only (Value, Package, Tolerance, etc.)
   - Always shows: Link → Stock → Price
