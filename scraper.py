#!/usr/bin/env python3
"""
Pokemon Image Scraper for pokemon.com

This script downloads Pokemon images from the official Pokemon assets server.
It downloads images for all Pokemon (1-1025) from the known asset URLs.
"""

import os
import sys
import time
import logging
import requests
from typing import Optional
from pathlib import Path


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PokemonImageScraper:
    """Scraper for Pokemon images from pokemon.com assets"""
    
    def __init__(self, output_dir: str = "pokemon_images"):
        """
        Initialize the scraper.
        
        Args:
            output_dir: Directory to save downloaded images
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.base_image_url = "https://assets.pokemon.com/assets/cms2/img/pokedex/detail"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
    def get_pokemon_image_url(self, pokemon_number: int) -> str:
        """
        Get the image URL for a Pokemon by its number.
        
        Args:
            pokemon_number: Pokemon number (1-1025)
            
        Returns:
            Image URL
        """
        # Format number as 3-digit string with leading zeros
        number_str = str(pokemon_number).zfill(3)
        return f"{self.base_image_url}/{number_str}.png"
    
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
            response = self.session.get(image_url, timeout=15, stream=True)
            response.raise_for_status()
            
            filepath = self.output_dir / filename
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.debug(f"Downloaded: {filename}")
            return True
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.debug(f"Image not found (404): {image_url}")
            else:
                logger.debug(f"HTTP error downloading {image_url}: {e}")
            return False
        except Exception as e:
            logger.debug(f"Error downloading {image_url}: {e}")
            return False
    
    def scrape_all(self, start: int = 1, end: int = 1025, delay: float = 0.5):
        """
        Scrape images for all Pokemon.
        
        Args:
            start: Starting Pokemon number (default: 1)
            end: Ending Pokemon number (default: 1025)
            delay: Delay between requests in seconds (be respectful!)
        """
        logger.info("Starting Pokemon image scraper...")
        logger.info(f"Downloading Pokemon #{start} to #{end}")
        
        total = end - start + 1
        success_count = 0
        failed = []
        
        for pokemon_number in range(start, end + 1):
            idx = pokemon_number - start + 1
            
            # Format number as 3-digit string with leading zeros
            number_str = str(pokemon_number).zfill(3)
            filename = f"{number_str}.png"
            filepath = self.output_dir / filename
            
            # Skip if already downloaded
            if filepath.exists():
                logger.info(f"[{idx}/{total}] Skipping Pokemon #{number_str} - already exists")
                success_count += 1
                continue
            
            logger.info(f"[{idx}/{total}] Downloading Pokemon #{number_str}...")
            
            # Get image URL and download
            image_url = self.get_pokemon_image_url(pokemon_number)
            
            if self.download_image(image_url, filename):
                success_count += 1
            else:
                failed.append(pokemon_number)
            
            # Respectful delay between requests
            if idx < total:
                time.sleep(delay)
        
        # Summary
        logger.info("=" * 50)
        logger.info(f"Scraping complete!")
        logger.info(f"Successfully downloaded: {success_count}/{total}")
        logger.info(f"Failed: {len(failed)}")
        if failed:
            logger.info(f"Failed Pokemon numbers: {', '.join([str(n).zfill(3) for n in failed[:20]])}")
            if len(failed) > 20:
                logger.info(f"  ... and {len(failed) - 20} more")
        logger.info(f"Images saved to: {self.output_dir.absolute()}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Download Pokemon images from pokemon.com assets'
    )
    parser.add_argument(
        '-o', '--output',
        default='pokemon_images',
        help='Output directory for images (default: pokemon_images)'
    )
    parser.add_argument(
        '-s', '--start',
        type=int,
        default=1,
        help='Starting Pokemon number (default: 1)'
    )
    parser.add_argument(
        '-e', '--end',
        type=int,
        default=1025,
        help='Ending Pokemon number (default: 1025)'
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
        logging.getLogger().setLevel(logging.DEBUG)
    
    scraper = PokemonImageScraper(output_dir=args.output)
    scraper.scrape_all(start=args.start, end=args.end, delay=args.delay)


if __name__ == '__main__':
    main()
