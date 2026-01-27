#!/usr/bin/env python3
"""
Pokemon Image Scraper for pokemon.com

This script scrapes Pokemon images from the official Pokemon website (pokemon.com).
It downloads images for all Pokemon and saves them to a local directory.
"""

import os
import re
import sys
import time
import logging
import requests
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from pathlib import Path


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PokemonImageScraper:
    """Scraper for Pokemon images from pokemon.com"""
    
    def __init__(self, output_dir: str = "pokemon_images"):
        """
        Initialize the scraper.
        
        Args:
            output_dir: Directory to save downloaded images
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.base_url = "https://www.pokemon.com"
        self.pokedex_url = f"{self.base_url}/us/pokedex"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def get_pokemon_list(self) -> List[Dict[str, str]]:
        """
        Fetch the list of all Pokemon from the Pokedex.
        
        Returns:
            List of dictionaries containing Pokemon data (name, number, url)
        """
        logger.info("Fetching Pokemon list from Pokedex...")
        pokemon_list = []
        
        try:
            response = self.session.get(self.pokedex_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Pokemon.com pokedex structure - adjust selectors as needed
            # This is a common pattern, but may need adjustment based on actual site structure
            pokemon_elements = soup.select('.pokedex-pokemon-link') or \
                             soup.select('[data-pokemon-id]') or \
                             soup.select('.pokemon-item')
            
            if not pokemon_elements:
                logger.warning("No Pokemon found with standard selectors, trying alternative approach...")
                # Try to find Pokemon entries by examining all links
                pokemon_elements = soup.find_all('a', href=re.compile(r'/pokedex/\d+'))
            
            for element in pokemon_elements:
                try:
                    # Extract Pokemon number and name
                    pokemon_url = element.get('href', '')
                    if '/pokedex/' in pokemon_url:
                        # Extract number from URL
                        match = re.search(r'/pokedex/(\d+)', pokemon_url)
                        if match:
                            number = match.group(1)
                            name = element.get_text(strip=True) or f"pokemon_{number}"
                            
                            pokemon_data = {
                                'number': number,
                                'name': name,
                                'url': pokemon_url if pokemon_url.startswith('http') else f"{self.base_url}{pokemon_url}"
                            }
                            pokemon_list.append(pokemon_data)
                except Exception as e:
                    logger.debug(f"Error parsing Pokemon element: {e}")
                    continue
            
            # If we still have no Pokemon, generate a list based on known Pokemon count
            if not pokemon_list:
                logger.warning("Could not parse Pokemon list from HTML, using fallback approach...")
                # As of 2024, there are over 1000 Pokemon
                for i in range(1, 1011):
                    pokemon_list.append({
                        'number': str(i).zfill(3),
                        'name': f'pokemon_{i}',
                        'url': f'{self.pokedex_url}/{i}'
                    })
            
            logger.info(f"Found {len(pokemon_list)} Pokemon")
            return pokemon_list
            
        except Exception as e:
            logger.warning(f"Could not fetch Pokemon list from website: {e}")
            logger.info("Using fallback: generating Pokemon list based on known count...")
            # As of 2024, there are over 1000 Pokemon
            for i in range(1, 1011):
                pokemon_list.append({
                    'number': str(i).zfill(3),
                    'name': f'pokemon_{i}',
                    'url': f'{self.pokedex_url}/{i}'
                })
            logger.info(f"Generated list of {len(pokemon_list)} Pokemon")
            return pokemon_list
    
    def get_pokemon_image_url(self, pokemon_url: str, pokemon_number: str) -> Optional[str]:
        """
        Extract the image URL from a Pokemon's detail page.
        
        Args:
            pokemon_url: URL to the Pokemon's detail page
            pokemon_number: Pokemon number (for fallback)
            
        Returns:
            Image URL or None if not found
        """
        try:
            response = self.session.get(pokemon_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Try different selectors to find the main Pokemon image
            image_selectors = [
                '.profile-image img',
                '.pokemon-image img',
                'img[alt*="Pokemon"]',
                'img[alt*="pokemon"]',
                '.pokedex-pokemon-img',
                'img.pokemon-img'
            ]
            
            for selector in image_selectors:
                img = soup.select_one(selector)
                if img and img.get('src'):
                    return img['src']
            
            # Try finding any image with pokemon in the URL
            all_images = soup.find_all('img')
            for img in all_images:
                src = img.get('src', '')
                if 'pokemon' in src.lower() and pokemon_number in src:
                    return src
            
            # Fallback to official Pokemon assets
            # Pokemon.com often hosts images at predictable URLs
            return f"https://assets.pokemon.com/assets/cms2/img/pokedex/detail/{pokemon_number}.png"
            
        except Exception as e:
            logger.debug(f"Error getting image URL from {pokemon_url}: {e}")
            # Return fallback URL
            return f"https://assets.pokemon.com/assets/cms2/img/pokedex/detail/{pokemon_number}.png"
    
    def download_image(self, image_url: str, filename: str) -> bool:
        """
        Download an image from URL and save to file.
        
        Args:
            image_url: URL of the image
            filename: Local filename to save the image
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure the URL is absolute
            if not image_url.startswith('http'):
                image_url = f"{self.base_url}{image_url}"
            
            response = self.session.get(image_url, timeout=30, stream=True)
            response.raise_for_status()
            
            filepath = self.output_dir / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.debug(f"Downloaded: {filename}")
            return True
            
        except Exception as e:
            logger.debug(f"Error downloading {image_url}: {e}")
            return False
    
    def scrape_all(self, limit: Optional[int] = None, delay: float = 0.5):
        """
        Scrape images for all Pokemon.
        
        Args:
            limit: Maximum number of Pokemon to scrape (None for all)
            delay: Delay between requests in seconds (be respectful!)
        """
        logger.info("Starting Pokemon image scraper...")
        
        pokemon_list = self.get_pokemon_list()
        
        if limit:
            pokemon_list = pokemon_list[:limit]
        
        total = len(pokemon_list)
        success_count = 0
        failed = []
        
        for idx, pokemon in enumerate(pokemon_list, 1):
            number = pokemon['number']
            name = pokemon['name']
            
            # Create filename
            filename = f"{number}_{name.lower().replace(' ', '_')}.png"
            filepath = self.output_dir / filename
            
            # Skip if already downloaded
            if filepath.exists():
                logger.info(f"[{idx}/{total}] Skipping {name} (#{number}) - already exists")
                success_count += 1
                continue
            
            logger.info(f"[{idx}/{total}] Downloading {name} (#{number})...")
            
            # Get image URL
            image_url = self.get_pokemon_image_url(pokemon['url'], number)
            
            if image_url:
                # Download image
                if self.download_image(image_url, filename):
                    success_count += 1
                else:
                    failed.append(pokemon)
            else:
                logger.warning(f"Could not find image URL for {name}")
                failed.append(pokemon)
            
            # Respectful delay between requests
            if idx < total:
                time.sleep(delay)
        
        # Summary
        logger.info("=" * 50)
        logger.info(f"Scraping complete!")
        logger.info(f"Successfully downloaded: {success_count}/{total}")
        logger.info(f"Failed: {len(failed)}")
        if failed:
            logger.info(f"Failed Pokemon: {', '.join([p['name'] for p in failed[:10]])}")
        logger.info(f"Images saved to: {self.output_dir.absolute()}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Scrape Pokemon images from pokemon.com'
    )
    parser.add_argument(
        '-o', '--output',
        default='pokemon_images',
        help='Output directory for images (default: pokemon_images)'
    )
    parser.add_argument(
        '-l', '--limit',
        type=int,
        help='Limit number of Pokemon to scrape (for testing)'
    )
    parser.add_argument(
        '-d', '--delay',
        type=float,
        default=0.5,
        help='Delay between requests in seconds (default: 0.5)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    scraper = PokemonImageScraper(output_dir=args.output)
    scraper.scrape_all(limit=args.limit, delay=args.delay)


if __name__ == '__main__':
    main()
