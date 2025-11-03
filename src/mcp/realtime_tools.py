"""
Real-time tools for the Agentic Research Hub
Adds capabilities for time, weather, news, sports, etc.
"""

import httpx
import asyncio
from datetime import datetime
import pytz
from typing import Dict, Any

class RealTimeTools:
    """Collection of real-time data tools"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def get_current_time(self, timezone: str = "Asia/Kolkata") -> Dict[str, Any]:
        """
        Get current time for a specific timezone
        
        Args:
            timezone: Timezone name (default: Asia/Kolkata for India)
            
        Returns:
            Dict with current time information
        """
        try:
            # Get current time in specified timezone
            tz = pytz.timezone(timezone)
            current_time = datetime.now(tz)
            
            return {
                "success": True,
                "timezone": timezone,
                "current_time": current_time.strftime("%I:%M:%S %p"),
                "current_date": current_time.strftime("%B %d, %Y"),
                "day_of_week": current_time.strftime("%A"),
                "iso_format": current_time.isoformat(),
                "timestamp": current_time.timestamp()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_cricket_score(self, api_key: str = None) -> Dict[str, Any]:
        """
        Get live cricket scores
        
        Note: This requires a cricket API key (e.g., from CricAPI or similar)
        For FREE option, can scrape Cricbuzz
        
        Args:
            api_key: Cricket API key (optional)
            
        Returns:
            Dict with cricket match information
        """
        try:
            # Option 1: Using free Cricbuzz API (unofficial)
            url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/recent"
            
            # For demo purposes, return a message about setup
            return {
                "success": False,
                "message": "Cricket API integration requires setup. Options:",
                "options": [
                    "1. Sign up for RapidAPI and get Cricbuzz API key",
                    "2. Use CricAPI (https://www.cricapi.com/) - FREE tier available",
                    "3. Scrape Cricbuzz website (requires web scraping)"
                ],
                "setup_instructions": "Add CRICKET_API_KEY to .env file"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_news_headlines(self, country: str = "in", category: str = "general") -> Dict[str, Any]:
        """
        Get latest news headlines
        
        Uses NewsAPI (requires free API key from newsapi.org)
        
        Args:
            country: Country code (default: 'in' for India)
            category: News category (general, business, technology, etc.)
            
        Returns:
            Dict with news headlines
        """
        try:
            # This would use NewsAPI - for demo, return setup message
            return {
                "success": False,
                "message": "News API integration requires setup",
                "setup_instructions": [
                    "1. Sign up at https://newsapi.org/ (FREE)",
                    "2. Get your API key",
                    "3. Add NEWS_API_KEY to .env file"
                ],
                "free_tier": "100 requests per day FREE"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_weather(self, city: str = "Mumbai", country: str = "IN") -> Dict[str, Any]:
        """
        Get current weather information
        
        Uses OpenWeatherMap API (requires free API key)
        
        Args:
            city: City name
            country: Country code
            
        Returns:
            Dict with weather information
        """
        try:
            return {
                "success": False,
                "message": "Weather API integration requires setup",
                "setup_instructions": [
                    "1. Sign up at https://openweathermap.org/ (FREE)",
                    "2. Get your API key",
                    "3. Add WEATHER_API_KEY to .env file"
                ],
                "free_tier": "1000 calls per day FREE"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def search_wikipedia(self, query: str) -> Dict[str, Any]:
        """
        Search Wikipedia for information
        
        Args:
            query: Search query
            
        Returns:
            Dict with Wikipedia summary
        """
        try:
            # Wikipedia API - no key required!
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query}"
            
            response = await self.client.get(url)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "title": data.get("title"),
                    "summary": data.get("extract"),
                    "url": data.get("content_urls", {}).get("desktop", {}).get("page"),
                    "thumbnail": data.get("thumbnail", {}).get("source") if "thumbnail" in data else None
                }
            else:
                return {
                    "success": False,
                    "error": f"Wikipedia returned status {response.status_code}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Example usage
async def test_realtime_tools():
    """Test the real-time tools"""
    tools = RealTimeTools()
    
    # Test current time
    print("=" * 60)
    print("CURRENT TIME IN INDIA:")
    time_result = await tools.get_current_time("Asia/Kolkata")
    if time_result["success"]:
        print(f"🕐 {time_result['current_time']}")
        print(f"📅 {time_result['current_date']}")
        print(f"📆 {time_result['day_of_week']}")
    
    # Test Wikipedia search
    print("\n" + "=" * 60)
    print("WIKIPEDIA SEARCH:")
    wiki_result = await tools.search_wikipedia("Artificial_intelligence")
    if wiki_result["success"]:
        print(f"📚 {wiki_result['title']}")
        print(f"📝 {wiki_result['summary'][:200]}...")
        print(f"🔗 {wiki_result['url']}")
    
    await tools.close()


if __name__ == "__main__":
    asyncio.run(test_realtime_tools())
