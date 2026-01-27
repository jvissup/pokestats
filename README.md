# pokestats

A Pokemon image scraper that downloads Pokemon images from pokemon.com.

## Features

- Scrapes Pokemon images from the official Pokemon website
- Downloads high-quality images for all Pokemon
- Supports resuming (skips already downloaded images)
- Configurable output directory
- Rate limiting to be respectful to the server
- Comprehensive error handling and logging

## Installation

1. Clone this repository:
```bash
git clone https://github.com/jvissup/pokestats.git
cd pokestats
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic usage (scrape all Pokemon):
```bash
python scraper.py
```

### Scrape with custom output directory:
```bash
python scraper.py -o my_pokemon_images
```

### Test with limited number of Pokemon:
```bash
python scraper.py -l 10
```

### Adjust delay between requests:
```bash
python scraper.py -d 1.0
```

### Verbose logging:
```bash
python scraper.py -v
```

### All options:
```bash
python scraper.py -o pokemon_images -l 50 -d 0.5 -v
```

## Command-line Options

- `-o, --output`: Output directory for images (default: `pokemon_images`)
- `-l, --limit`: Limit number of Pokemon to scrape (useful for testing)
- `-d, --delay`: Delay between requests in seconds (default: 0.5)
- `-v, --verbose`: Enable verbose logging

## Output

Images are saved in the format: `{number}_{name}.png`

Example: `001_bulbasaur.png`, `025_pikachu.png`

## Notes

- The scraper is respectful of the server with built-in rate limiting
- Already downloaded images are automatically skipped
- Images are sourced from pokemon.com's official assets

## License

MIT