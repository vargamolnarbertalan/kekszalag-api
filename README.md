
# Kékszalag API Parser

A Python application for fetching and processing sailing race data from multiple APIs, including weather information and race results.

**Author:** Varga-Molnár Bertalan  
**Version:** 1.0.0

## Features

- **Real-time Data Fetching**: Continuously fetches sailing race data from multiple APIs
- **Weather Integration**: Scrapes weather data from met.hu for Lake Balaton
- **Data Processing**: Joins and processes data from different sources
- **Ticker Generation**: Creates formatted ticker text for race results
- **Configurable**: Runtime configuration updates without restart
- **Robust Error Handling**: Comprehensive logging and error recovery
- **Graceful Shutdown**: Proper signal handling for clean exits

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or download the repository
2. Install dependencies:

   **Windows:**
   ```cmd
   install.bat
   ```
   
   **Linux/macOS:**
   ```bash
   pip install -r requirements.txt
   python -m playwright install --with-deps
   ```

## Usage

### Running the Application

#### From Source

**Windows:**
```cmd
run.bat
```

**Linux/macOS:**
```bash
python main.py
```

#### From Executable
Download the latest release, extract the zip file, and run `kekszalagApi.exe`.

### Output Files

The application generates the following output files:

- `kekszalag_data.json` - Complete sailing race data
- `weather.json` - Weather data from met.hu
- `ticker.txt` - Formatted race results for display
- `logs/kekszalag.log` - Application logs

## Configuration

Configure the application by editing `config.json`:

```json
{
  "url1": "https://api.track.hunsail.hu/tabella",
  "url2": "https://vihar.hunsail.hu:444/api/hunsail/getverseny/9786/gpstrack",
  "url3": "https://www.met.hu/idojaras/tavaink/balaton/mert_adatok/main.php",
  "sleep": 6,
  "payload": {
    "start": 0,
    "limit": 10000
  }
}
```

### Configuration Parameters

- **url1**: Main Kékszalag API endpoint URL
- **url2**: Vihar API endpoint for bow number data
- **url3**: met.hu weather data table URL for Lake Balaton
- **sleep**: Polling interval in seconds
- **payload**: HTTP POST request body for url1 (include API keys like limit or search)

### Runtime Configuration Updates

Configuration changes take effect immediately without restarting the application. The program will continue with the last valid configuration if the config file is corrupted or missing.

## Development

### Project Structure

```
kékszalag/
├── src/                    # Source code
│   ├── __init__.py
│   ├── main.py            # Main application
│   ├── config.py          # Configuration management
│   ├── api_client.py      # API client and data processing
│   ├── weather_scraper.py # Weather data scraping
│   └── logger.py          # Logging configuration
├── main.py                # Entry point
├── config.json            # Configuration file
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

### Code Quality

The project includes development dependencies for code quality:

- **black**: Code formatting
- **flake8**: Linting
- **mypy**: Type checking
- **pytest**: Testing

**Windows:**
```cmd
format.bat    # Format code
lint.bat      # Run linting
test.bat      # Run tests
build.bat     # Build executable
```

**Linux/macOS:**
```bash
black src/                    # Format code
flake8 src/                   # Run linting
pytest tests/ -v             # Run tests
pyinstaller kekszalagApi.spec # Build executable
```

### Building Executable

**Windows:**
```cmd
build.bat
```

**Linux/macOS:**
```bash
pyinstaller kekszalagApi.spec
```

## Data Processing

The application:

1. Fetches race data from the primary API
2. Retrieves additional boat information from the secondary API
3. Scrapes weather data from met.hu
4. Joins and processes all data sources
5. Generates formatted output files

### Excel Integration

The included `kekszalagApiParser.xlsm` file can be used to:
- Filter data before API queries
- Process and format data in Excel
- Display results with custom formatting

Ensure that data field keys match the expressions in the Excel workbook's "transp" sheet.

## Error Handling

The application includes comprehensive error handling:

- **API Failures**: Automatic retry with exponential backoff
- **Configuration Errors**: Fallback to last valid configuration
- **Network Issues**: Graceful degradation and logging
- **Data Processing**: Validation and error recovery

## Logging

Logs are written to both console and file (`logs/kekszalag.log`) with configurable levels:
- DEBUG: Detailed debugging information
- INFO: General application flow
- WARNING: Non-critical issues
- ERROR: Error conditions
- CRITICAL: Serious problems

## License

This software is proprietary and not open source. Use, distribution, or modification of this software is only permitted with the prior written consent of the author and payment of applicable fees.

A license must be purchased to use this software.

For licensing questions, please contact: [vargamolnarb@gmail.com]

Unauthorized use is strictly prohibited and may result in legal consequences.

## Hungarian Documentation (Magyar)

### Futtatás
A legújabb release letöltése és a *.zip* kicsomagolása. Ezután futtatni kell a `kekszalagApi.exe` alkalmazást. A lekérdezés eredménye a `kekszalag_data.json` és `weather.json` fájlban lesz. Ezt kell excelben vagy vMixben, esetleg más feliratozó szoftverben megnyitni.

### Konfigurálás
A `config.json` fájlban lehet beállítani, hogy a következő lekérdezés mit tartalmazzon.
- url1: Fő Kékszalag API végpont teljes útvonala
- url2: Vihar API kiegészítő a bow numberhez teljes útvonala
- url3: met.hu Balaton mért adat táblázat útvonala.
- sleep: egész szám, másodpercben az az intervallum amilyen gyakran a lekérdezés megtörténjen
- payload: a HTTP POST metódus body-ja az url1 lekérdezéséhez (ezen belül az API saját kulcsait kell megadni pl limit vagy search)

### Megjegyzés
- Ha a `config.json` fájl hibás vagy nem található, akkor az alapértelmezett vagy az utolsó beállított lekérdezéssel fut tovább a program.
- A program nem formáz, csak az API lekérdezést végzi.