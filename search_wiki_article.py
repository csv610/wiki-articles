"""
WikiArticles - A Python tool to fetch Wikipedia articles.

This module provides a simple interface to retrieve Wikipedia articles
in multiple languages with support for summaries, sections, and links.

Example:
    Basic usage from command line:
    $ python search_wiki_article.py "Python"
    $ python search_wiki_article.py "Gato" es

    Programmatic usage:
    >>> config = Config(language='en')
    >>> wiki = WikiArticles(config=config)
    >>> article = wiki.get_full_article("Python")
"""

from typing import Optional, Dict, Any, Callable
import sys
import logging

import requests
import wikipediaapi

logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

__all__ = ["Config", "WikiArticles"]


class Config:
    """
    Configuration class for Wikipedia API settings.
    """

    def __init__(self, language: str = 'en') -> None:
        """
        Initialize configuration.

        Args:
            language: Language code (default: 'en')
        """
        self.language: str = language

    def set_language(self, language: str) -> None:
        """Set language code."""
        self.language = language

    def to_dict(self) -> Dict[str, str]:
        """Return configuration as dictionary."""
        return {
            'language': self.language
        }

    def __repr__(self) -> str:
        return f"Config(language='{self.language}')"


class WikiArticles:
    """
    A class to interact with Wikipedia articles using the wikipediaapi library.
    """

    USER_AGENT: str = 'WikiArticles/1.0 (https://github.com/csv610/wiki-articles)'
    DEFAULT_LINKS_LIMIT: int = 20

    def __init__(self, config: Optional[Config] = None) -> None:
        """
        Initialize WikiArticles with configuration.

        Args:
            config: Config object (if None, uses default configuration)
        """
        self.config: Config = config or Config()
        self.wiki: wikipediaapi.Wikipedia = wikipediaapi.Wikipedia(
            user_agent=self.USER_AGENT,
            language=self.config.language
        )

    def _get_page_result(
        self, title: str, extract: Callable[[Any], Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Load a page and extract data, reporting missing pages and request errors."""
        try:
            page = self.wiki.page(title)
            if not page.exists():
                return {"error": f"Page '{title}' does not exist"}
            return extract(page)
        except requests.exceptions.RequestException as e:
            logger.error("Network error fetching page '%s': %s", title, e)
            return {"error": f"Network error fetching page '{title}': {e}"}

    def get_full_article(self, title: str) -> Dict[str, Any]:
        """
        Get complete Wikipedia article content.

        Args:
            title: Article title

        Returns:
            Dictionary with full article information or error message
        """
        def extract(page: Any) -> Dict[str, Any]:
            sections_list = page.sections if page.sections is not None else []
            return {
                'title': page.title,
                'url': page.fullurl,
                'summary': page.summary,
                'full_text': page.text,
                'categories': [cat.title for cat in page.categories.values()],
                'links': list(page.links.keys())[:self.DEFAULT_LINKS_LIMIT],
                'sections': [section.title for section in sections_list]
            }

        return self._get_page_result(title, extract)

    def get_summary(self, title: str) -> Dict[str, Any]:
        """
        Get only the summary of an article.

        Args:
            title: Article title

        Returns:
            Summary text or error message
        """
        return self._get_page_result(
            title, lambda page: {'title': page.title, 'summary': page.summary}
        )

    def get_sections(self, title: str) -> Dict[str, Any]:
        """
        Get all sections of an article.

        Args:
            title: Article title

        Returns:
            List of section titles or error message
        """
        def extract(page: Any) -> Dict[str, Any]:
            sections_list = page.sections if page.sections is not None else []
            return {
                'title': page.title,
                'sections': [section.title for section in sections_list]
            }

        return self._get_page_result(title, extract)

    def get_links(self, title: str, limit: Optional[int] = None) -> Dict[str, Any]:
        """
        Get links from an article.

        Args:
            title: Article title
            limit: Maximum number of links to return (None for all)

        Returns:
            List of links or error message
        """
        def extract(page: Any) -> Dict[str, Any]:
            all_links = list(page.links.keys())
            total_links = len(all_links)
            links = all_links[:limit] if limit is not None else all_links
            return {
                'title': page.title,
                'links': links,
                'total_links': total_links
            }

        return self._get_page_result(title, extract)

    def set_language(self, language: str) -> None:
        """
        Change the language for Wikipedia queries.

        Args:
            language: Language code
        """
        self.config.set_language(language)
        self.wiki = wikipediaapi.Wikipedia(
            user_agent=self.USER_AGENT,
            language=self.config.language
        )


def main():
    """Command-line entry point for fetching Wikipedia articles."""
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print("Usage: python search_wiki_article.py <article_title> [language]")
        print("")
        print("Fetch a Wikipedia article and display its contents.")
        print("")
        print("Arguments:")
        print("  article_title   Title of the Wikipedia article")
        print("  language        Language code (default: en)")
        print("")
        print("Examples:")
        print("  python search_wiki_article.py Python")
        print("  python search_wiki_article.py Gato es")
        sys.exit(1 if len(sys.argv) < 2 else 0)

    article_title = sys.argv[1]
    language = sys.argv[2] if len(sys.argv) > 2 else 'en'

    config = Config(language=language)
    wiki = WikiArticles(config=config)

    print(f"Configuration: {config}")
    article = wiki.get_full_article(article_title)

    if 'error' in article:
        print(f"Error: {article['error']}")
        sys.exit(1)

    print(f"Title: {article['title']}")
    print(f"URL: {article['url']}")
    print("\n--- FULL ARTICLE ---")
    print(article['full_text'])
    print("\n--- METADATA ---")
    print(f"Total characters: {len(article['full_text'])}")
    print(f"Sections: {', '.join(article['sections'][:5])}...")


if __name__ == "__main__":
    main()
