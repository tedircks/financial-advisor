import os
from typing import Dict, List, Optional
from google import genai
from google.genai import types

class SearchService:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if self.api_key:
             self.client = genai.Client(api_key=self.api_key)
        else:
             self.client = None

    def search(self, query: str) -> Dict:
        """
        Perform a Google Search and return a summary with sources.
        """
        if not self.client:
            return {"error": "GOOGLE_API_KEY not set"}
            
        try:
            # Use Gemini with Google Search grounding
            response = self.client.models.generate_content(
                model="gemini-2.0-flash",
                contents=f"Search for and summarize: {query}",
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                )
            )
            
            # Extract grounding metadata if available
            result = {
                "answer": response.text,
                "sources": []
            }
            
            # Try to extract sources from grounding metadata
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    metadata = candidate.grounding_metadata
                    if hasattr(metadata, 'grounding_chunks') and metadata.grounding_chunks:
                        for chunk in metadata.grounding_chunks[:3]:  # Top 3 sources
                            if hasattr(chunk, 'web') and chunk.web:
                                result["sources"].append({
                                    "title": getattr(chunk.web, 'title', 'Unknown'),
                                    "url": getattr(chunk.web, 'uri', '')
                                })
            
            return result
            
        except Exception as e:
            return {"error": str(e), "suggestion": "Try rephrasing your search query"}
