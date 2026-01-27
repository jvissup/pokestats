# Pokémon Display Sync

This repository includes a synchronized display system for the Pokémon stats game.

## Files

- **pokestat_pick_browser_game (3).html** - Main game interface with full stats and controls
- **pokemon_display.html** - Display-only view showing just the Pokemon name and image

## How It Works

The two HTML files communicate using the [BroadcastChannel API](https://developer.mozilla.org/en-US/docs/Web/API/Broadcast_Channel_API), allowing real-time synchronization between tabs/windows.

### Setup

1. Open both HTML files in separate browser tabs or windows:
   - `pokestat_pick_browser_game (3).html` - Game controller
   - `pokemon_display.html` - Public display

2. Start playing the game in the main window

3. The display window will automatically update to show each Pokemon as it appears in the game

## Image Loading

Both files now support local Pokemon images with automatic fallback:

1. **Local images** (if available): Loads from `pokemon_images/{number}.png`
2. **CDN fallback**: If local image not found, automatically loads from pokemon.com

### Downloading Pokemon Images

To use local images, run the scraper:

```bash
# Download all Pokemon images (1-1025)
python scraper.py

# Download specific range
python scraper.py -s 1 -e 151

# Custom output directory
python scraper.py -o my_images
```

Images are saved as `001.png`, `002.png`, etc. in the `pokemon_images/` directory.

## Features

### Main Game (pokestat_pick_browser_game (3).html)
- Full game controls and stat selection
- Player tracking and scoring
- Game history logging
- EV calculations and pricing
- Broadcasts Pokemon updates to display window

### Display Window (pokemon_display.html)
- Clean, minimalist design
- Large Pokemon image (300x300px)
- Pokemon name in large text
- Pokédex number
- Smooth fade-in animations
- Fullscreen-friendly layout

## Browser Compatibility

Both files use the BroadcastChannel API which is supported in:
- Chrome/Edge 54+
- Firefox 38+
- Safari 15.4+
- Opera 41+

## Usage Tips

- Open the display window on a second monitor or projector for public viewing
- The display window requires no interaction - it updates automatically
- Both windows must be from the same origin (same domain/protocol)
- Works across tabs, windows, and even iframes on the same origin
