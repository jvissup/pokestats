# pokestats

A Pokemon image downloader that fetches Pokemon images from pokemon.com's official asset server.

## Features

- Downloads high-quality Pokemon images directly from pokemon.com assets
- Supports all Pokemon from #001 to #1025
- Supports resuming (skips already downloaded images)
- Configurable output directory and Pokemon range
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

### Download all Pokemon images (1-1025):
```bash
python scraper.py
```

### Download with custom output directory:
```bash
python scraper.py -o my_pokemon_images
```

### Download a specific range of Pokemon:
```bash
python scraper.py -s 1 -e 151
```

### Adjust delay between requests:
```bash
python scraper.py -d 1.0
```

### Verbose logging:
```bash
python scraper.py -v
```

### All options combined:
```bash
python scraper.py -o pokemon_images -s 1 -e 50 -d 0.5 -v
```

## Command-line Options

- `-o, --output`: Output directory for images (default: `pokemon_images`)
- `-s, --start`: Starting Pokemon number (default: 1)
- `-e, --end`: Ending Pokemon number (default: 1025)
- `-d, --delay`: Delay between requests in seconds (default: 0.5)
- `-v, --verbose`: Enable verbose logging

## Output

Images are saved with the format: `{number}.png`

Example: `001.png`, `025.png`, `151.png`

## Image Source

Images are downloaded from: `https://assets.pokemon.com/assets/cms2/img/pokedex/detail/{number}.png`

## Notes

- The downloader is respectful of the server with built-in rate limiting
- Already downloaded images are automatically skipped
- Images are official assets from pokemon.com

## License

MIT