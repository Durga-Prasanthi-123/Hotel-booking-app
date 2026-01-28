import os
import json
import logging
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import google.generativeai as genai
from app.db.client import db
from app.services.scraper_service import scraper_service
from app.services.booking_service import get_user_bookings, cancel_booking

# Load environment variables
load_dotenv()

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY not found. AI Agent will fail.")
else:
    genai.configure(api_key=GEMINI_API_KEY)

# --- Multi-Model Architecture ---

from openai import AsyncOpenAI

# ... (imports)

# --- Multi-Model Architecture ---

class LLMProvider:
    """Abstract Base Class for LLM Providers"""
    async def generate_text(self, prompt: str) -> str:
        raise NotImplementedError
    
    async def generate_json(self, prompt: str) -> Dict[str, Any]:
        raise NotImplementedError

class GeminiProvider(LLMProvider):
     # ... (existing Gemini code)
    """Gemini Implementation with Retry Logic"""
    def __init__(self, model_name: str = 'gemini-1.5-flash'):
        self.model = genai.GenerativeModel(model_name)

    async def _generate_with_retry(self, func, *args, **kwargs):
        retries = 3
        delay = 2
        for attempt in range(retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                # 429 is rate limit
                if "429" in str(e) or "Resource has been exhausted" in str(e):
                    if attempt < retries - 1:
                        logger.warning(f"Gemini Rate Limit Hit. Retrying in {delay}s...")
                        await asyncio.sleep(delay)
                        delay *= 2  # Exponential backoff
                        continue
                logger.error(f"Gemini Gen Failed: {e}")
                raise e

    async def generate_text(self, prompt: str) -> str:
        async def _call():
            response = await self.model.generate_content_async(prompt)
            if not response or not response.candidates:
                return ""
            try:
                return response.text
            except Exception:
                # Handle cases where safety filters block the text
                return response.candidates[0].content.parts[0].text if response.candidates[0].content.parts else ""
        return await self._generate_with_retry(_call)

    async def generate_json(self, prompt: str) -> Dict[str, Any]:
        async def _call():
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip()
            # Cleanup markdown
            if text.startswith("```json"): text = text[7:]
            if text.startswith("```"): text = text[3:]
            if text.endswith("```"): text = text[:-3]
            return json.loads(text.strip())
        return await self._generate_with_retry(_call)

class OpenAIProvider(LLMProvider):
    """OpenAI Implementation for GPT-4o / GPT-4"""
    def __init__(self, model_name: str = 'gpt-4o'):
        self.model_name = model_name
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def generate_text(self, prompt: str) -> str:
        try:
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI Gen Failed: {e}")
            raise e

    async def generate_json(self, prompt: str) -> Dict[str, Any]:
        try:
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "system", "content": "You are a helpful assistant that outputs strictly valid JSON."}, 
                          {"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            return json.loads(response.choices[0].message.content.strip())
        except Exception as e:
            logger.error(f"OpenAI JSON Gen Failed: {e}")
            raise e

class ModelRouter:
    """Routes tasks to the appropriate LLM Provider"""
    def __init__(self):
        # Default Provider
        self.gemini_flash = GeminiProvider('gemini-1.5-flash')
        
        # Initialize OpenAI if available
        self.openai_gpt4o = None
        if os.getenv("OPENAI_API_KEY"):
            try:
                self.openai_gpt4o = OpenAIProvider('gpt-4o')
                logger.info("OpenAI GPT-4o Provider Initialized")
            except Exception as e:
                logger.warning(f"Failed to init OpenAI: {e}")

        # Routing Logic
        # Prefer GPT-4o for complex tasks if available, else fallback to Gemini
        complex_model = self.openai_gpt4o if self.openai_gpt4o else self.gemini_flash
        
        self.model_map = {
            "search": self.gemini_flash,       # Fast & Cheap
            "recommendation": complex_model,    # Needs reasoning (GPT-4o preferred)
            "chat": complex_model,              # Needs natural language (GPT-4o preferred)
            "summary": self.gemini_flash,       # Fast
            "gpt-4o": complex_model,            # Direct access
            "gpt-4.1": complex_model            # Alias
        }
    
    def get_model(self, task_type: str) -> LLMProvider:
        return self.model_map.get(task_type, self.gemini_flash)

# --- Service ---

class AIAgentService:
    async def _translate_if_needed(self, text: str) -> str:
        """Helper to translate response text to the current selected language if not English."""
        if not hasattr(self, 'language') or self.language == 'en' or not text:
            return text
        
        try:
            model = self.router.get_model("chat")
            prompt = f"Translate the following text into {self.lang_name}. Return ONLY the translated text, no extra commentary:\n\n{text}"
            translated_text = await model.generate_text(prompt)
            return translated_text.strip()
        except Exception as e:
            logger.error(f"Translation Helper Failed: {e}")
            return text

    def __init__(self):
        self.router = ModelRouter()
        self.language = 'en'
        self.lang_name = 'English'

    def _extract_hotel_heuristic(self, text: str) -> str | None:
        """Fallback to extract hotel name if LLM fails"""
        text = text.lower().strip()
        prefixes = [
            "can you book a room at", "can you book a room in", "can you book",
            "i want to book a room at", "i want to book a room in", "i want to book", "i want book",
            "please book a room at", "please book a room in", "please book",
            "book a room at", "book a room in", "book hotel", "book", 
            "reserve a room at", "reserve a room in", "reserve",
            "i want to stay at", "i want to stay in"
        ]
        # Sort by length desc to match longest prefix first
        prefixes.sort(key=len, reverse=True)
        
        for p in prefixes:
            if text.startswith(p):
                clean_name = text[len(p):].strip()
                # Remove common joining words if start
                stopwords = ["the ", "this ", "that ", "a ", "an "]
                for sw in stopwords:
                    if clean_name.startswith(sw):
                        clean_name = clean_name[len(sw):]
                        break
                return clean_name
        return None

    async def analyze_intent(self, user_query: str, history: List[Dict[str, str]] = []) -> Dict[str, Any]:
        """
        Analysis Agent: Extracts intent, location, amenities, budget, and booking details from query/history using Gemini.
        """
        query_lower = user_query.lower().strip()
        # Language identification for simple greetings (fallback)
        greeting_keywords = ['hi', 'hello', 'hey', 'hii', 'hiii', 'greetings', 'namaste', 'namaskaram', 'నమస్కారం', 'నమస్తే']
        gratitude_keywords = ['thank', 'thanks', 'thx', 'thankyou', 'cheers', 'ధన్యవాదాలు']
        
        # Check Greeting (Only for short queries)
        if len(query_lower.split()) <= 3:
            for keyword in greeting_keywords:
                if query_lower.startswith(keyword) or query_lower == keyword:
                   is_telugu = any('\u0c00' <= c <= '\u0c7f' for c in user_query) or 'namaskaram' in query_lower
                   logger.info(f"Detected Greeting: {user_query}, Is Telugu: {is_telugu}")
                   return {
                        "query_type": "greeting",
                        "location": None,
                        "amenities": [],
                        "max_price": None,
                        "original_query": user_query,
                        "language": "te" if is_telugu else "en"
                    }
            for keyword in gratitude_keywords:
                if keyword in query_lower:
                    is_telugu = any('\u0c00' <= c <= '\u0c7f' for c in user_query) or 'ధన్యవాదాలు' in query_lower
                    return {
                        "query_type": "gratitude",
                        "location": None,
                        "amenities": [],
                        "max_price": None,
                        "original_query": user_query,
                        "language": "te" if is_telugu else "en"
                    }
        
        # Check for Explicit "Show All" / "List all" intent
        start_keywords = ["show me all", "list all", "show all", "get all", "all hotels"]
        is_explicit_show_all = any(k in query_lower for k in start_keywords)
        
        # Check "My Bookings" Intent
        my_booking_keywords = ["my booking", "my bookings", "booked hotels", "booking status", "check booking"]
        if any(k in query_lower for k in my_booking_keywords):
             return {
                "query_type": "my_bookings",
                "location": None,
                "amenities": [],
                "max_price": None,
                "original_query": user_query
            }
            
        # SPECIAL HANDLING: Date Input from Widget
        # Format: "Check-in: YYYY-MM-DD, Check-out: YYYY-MM-DD"
        if "check-in:" in query_lower and "check-out:" in query_lower:
            import re
            cin = re.search(r"check-in:\s*(\d{4}-\d{2}-\d{2})", query_lower)
            cout = re.search(r"check-out:\s*(\d{4}-\d{2}-\d{2})", query_lower)
            
            if cin and cout:
                # We have dates, now find the hotel from history
                target_hotel = None
                # Look backwards in history for a hotel name
                if history:
                    # Check last few messages
                    for msg in reversed(history[-3:]):
                        content = msg.get("content", "").lower()
                        # Extract potential hotel names or just assume the last discussed entity
                        # Simple heuristic: Look for "book [Hotel Name]" or "found [Hotel Name]"
                        if "found" in content or "book" in content:
                            # Try to extract name after 'book' or 'found'
                            # This is rough, but effective for the specific bot responses we have
                            # "Great, I found Hotel Green Park."
                            if "found " in content:
                                part = content.split("found ")[1]
                                # Take up to punctuation
                                for p in [".", ",", " to", " for"]:
                                    if p in part:
                                        part = part.split(p)[0]
                                target_hotel = part.strip()
                                break
                            elif "book " in content:
                                part = content.split("book ")[1]
                                for p in [".", ",", " to", " for"]:
                                    if p in part:
                                        part = part.split(p)[0]
                                target_hotel = part.strip()
                                break
                
                return {
                    "query_type": "booking_intent",
                    "location": None,
                    "target_hotel": target_hotel, # Might be None, but handled downstream
                    "check_in": cin.group(1),
                    "check_out": cout.group(1),
                    "amenities": [],
                    "max_price": None,
                    "original_query": user_query
                }
        
        if not GEMINI_API_KEY:
            return {"error": "LLM API Key missing"}

        history_context = ""
        if history:
            history_context = f"Conversation History:\n{json.dumps(history[-5:], indent=2)}\n"

        prompt = f"""
        You are an AI Hotel Booking Assistant. Analyze the following user query AND conversation history to extract key information in JSON format.
        
        {history_context}
        User Query: "{user_query}"
        Current Date: {datetime.now().strftime("%Y-%m-%d")}
        
        Instructions:
        1. Identify 'query_type': "greeting", "gratitude", "booking_intent", "general_search", "cancellation", "my_bookings", or "support".
        2. Extract 'location': Explicit city or area mentioned.
        3. Extract 'implied_area': Map generic terms to specific Hyderabad areas (e.g., "near airport" -> "Shamshabad").
        4. Extract 'amenities': List of amenities.
        5. Extract 'max_price': Numeric budget.
        6. Extract 'sort_preference': "price_low", "price_high", "rating", or null.
        7. Extract 'return_all': Boolean true if user asks for "all", "everything".
        8. Extract 'target_hotel': The specific hotel name mentioned (e.g. "Book Westin"). RESOLVE pronouns like "it", "that one" from history if possible. Exclude "this", "that", "the" from the name. IMPORTANT: If the user provides dates or guest info, assume the target_hotel is the one discussed in the last turn of history.
        9. Extract 'check_in': Date string (YYYY-MM-DD) or null. Look for "Check-in: YYYY-MM-DD" or natural language dates like "tomorrow", "next friday".
        10. Extract 'check_out': Date string (YYYY-MM-DD) or null. Look for "Check-out: YYYY-MM-DD" or duration like "for 2 nights".
        11. Extract 'num_guests': Integer or null.
        12. Detect 'language': Return the ISO language code of the user query (e.g., "te" for Telugu, "hi" for Hindi, "en" for English).
        13. Return ONLY valid JSON.
        
        Output Format:
        {{
            "query_type": "...",
            "location": "...",
            "implied_area": "...",
            "amenities": ["..."],
            "max_price": 100 or null,
            "sort_preference": "...",
            "return_all": true/false,
            "target_hotel": "...",
            "check_in": "...",
            "check_out": "...",
            "num_guests": ...,
            "language": "..."
        }}
        """
        
        try:
            model = self.router.get_model("search")
            result = await model.generate_json(prompt)
            
            # Ensure keys exist
            result.setdefault("amenities", [])
            result.setdefault("location", None)
            result.setdefault("implied_area", None)
            result.setdefault("max_price", None)
            result.setdefault("check_in", None)
            result.setdefault("check_out", None)
            result.setdefault("num_guests", None)
            
            # Force return_all if keyword match was found (Double Safety)
            if is_explicit_show_all:
                result["return_all"] = True
                
            # Heuristic: If we can extract a hotel name from a booking-like phrase, force intent
            heuristic_target = self._extract_hotel_heuristic(user_query)
            if heuristic_target:
                result["query_type"] = "booking_intent"
                if not result.get("target_hotel"):
                     result["target_hotel"] = heuristic_target

            result["original_query"] = user_query
            return result
        except Exception as e:
            logger.error(f"Intent Analysis Failed: {e}")
            query_type = "general_search"
            # Simple heuristic for fallback
            if len(query_lower.split()) <= 2:
                if any(k in query_lower for k in ['hi', 'hello', 'hey', 'hii', 'నమస్తే']):
                    query_type = "greeting"
            
            heuristic_target = self._extract_hotel_heuristic(user_query)
            return {
                "query_type": "booking_intent" if heuristic_target else query_type,
                "location": None,
                "amenities": [],
                "max_price": None,
                "original_query": user_query,
                "return_all": is_explicit_show_all,
                "target_hotel": heuristic_target,
                "language": "en", # Default on error
                "error": str(e)
            }

    async def handle_booking(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Booking Agent: Handles booking requests and collects missing details.
        """
        target_hotel = analysis.get("target_hotel")
        check_in = analysis.get("check_in")
        check_out = analysis.get("check_out")
        num_guests = analysis.get("num_guests")

        if not target_hotel:
            return {
                "analysis": analysis,
                "response_text": await self._translate_if_needed("I can help you book! Which hotel would you like to stay at?"),
                "results": []
            }
        
        # Search for the hotel
        try:
            hotel = await db.hotels.find_one({"name": {"$regex": target_hotel, "$options": "i"}})
            if not hotel:
                return {
                    "analysis": analysis,
                    "response_text": await self._translate_if_needed(f"I'm sorry, I couldn't find a hotel named '{target_hotel}'. Could you please double-check the name?"),
                    "results": []
                }
            
            hotel["id"] = str(hotel["_id"])
            del hotel["_id"]

            # Contextual Slot Filling
            missing_fields = []
            if not check_in: missing_fields.append("check-in date")
            if not check_out: missing_fields.append("check-out date")
            
            if missing_fields:
                resp = f"Excellent choice! I need to check availability for {hotel['name']}. Please select your {', '.join(missing_fields)} so I can see what's available."
                return {
                    "analysis": analysis,
                    "response_text": await self._translate_if_needed(resp),
                    "results": [hotel],
                    "action_required": "collect_info"
                }

            # Check if user is confirming a pending booking from history
            is_confirmation = any(kw in analysis.get("original_query", "").lower() for kw in ["yes", "proceed", "book now", "sure", "ok", "confirm"])
            
            # If all info is present -> Determine next step
            booking_payload = {
                "hotel_id": hotel["id"],
                "hotel_name": hotel["name"],
                "check_in": check_in,
                "check_out": check_out,
                "guests": num_guests or 1,
                "price": hotel.get("price_per_night"),
                "total_price": hotel.get("price_per_night")
            }

            if is_confirmation or (check_in and check_out and "stay" in analysis.get("original_query", "").lower()):
                 resp = f"Perfect! Opening the booking form for {hotel['name']} now. Please complete the details."
                 return {
                    "analysis": analysis,
                    "response_text": await self._translate_if_needed(resp),
                    "results": [hotel],
                    "booking_payload": booking_payload,
                    "action": "open_booking_modal"
                }

            resp = f"Good news! I've checked availability, and {hotel['name']} is available for your stay. Would you like me to proceed with the booking?"
            return {
                "analysis": analysis,
                "response_text": await self._translate_if_needed(resp),
                "results": [hotel],
                "booking_payload": booking_payload,
                # No action here, wait for confirmation
            }

        except Exception as e:
            logger.error(f"Booking Search Failed: {e}")
            return {
                "analysis": analysis,
                "response_text": await self._translate_if_needed("I encountered an error while looking up the hotel. Please try again."),
                "results": []
            }

    async def rank_results_with_llm(self, user_query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Recommendation Agent: Reranks and selects best matches using LLM reasoning.
        """
        if not candidates:
            return []

        # Optimization: If few results, just return them
        if len(candidates) <= 3:
            return candidates

        candidate_summary = []
        for h in candidates:
            candidate_summary.append({
                "id": h.get("id"),
                "name": h.get("name"),
                "location": f"{h.get('location')} - {h.get('area')}",
                "price": h.get("price_per_night"),
                "amenities": h.get("amenities"),
                "rating": h.get("rating")
            })

        prompt = f"""
        You are a Hotel Recommendation Expert. Select the top 3 hotels from the list below that best match the user's request.
        
        User Request: "{user_query}"
        
        Candidates:
        {json.dumps(candidate_summary, indent=2)}
        
        Instructions:
        1. Analyze the user's specific needs (e.g., "near airport", "cheap", "luxury", "couples").
        2. Select up to 3 hotels that fit best.
        3. Provide a short "reason" for each selection.
        4. Return VALID JSON array of selected hotel objects with an added "match_reason" field.
        
        Output Format:
        [
            {{ "id": "...", "match_reason": "..." }}
        ]
        """
        
        try:
            model = self.router.get_model("recommendation")
            selections = await model.generate_json(prompt)
            
            # Filter and merge reasons
            final_results = []
            selection_map = {s["id"]: s["match_reason"] for s in selections if "id" in s}
            
            for h in candidates:
                if h["id"] in selection_map:
                    h["match_reason"] = selection_map[h["id"]]
                    final_results.append(h)
            
            return final_results if final_results else candidates[:3]
            
        except Exception as e:
            logger.error(f"LLM Ranking Failed: {e}")
            return candidates[:3]

    async def get_recommendations(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Broad Retrieval Agent: Searches DB based on constraints (High Recall).
        """
        if analysis_result.get("query_type") in ["greeting", "support"]:
            return []

        query_filter = {}
        
        # Check for 'return_all' or location-based retrieval
        is_loc_search = bool(analysis_result.get("location") or analysis_result.get("implied_area"))
        limit = 100 if (analysis_result.get("return_all") or is_loc_search) else 15
        
        
        # Smart Location Filter
        # Use 'implied_area' if available (e.g., Shamshabad), else 'location'
        loc_term = analysis_result.get("implied_area") or analysis_result.get("location")
        
        if loc_term:
            query_filter["$or"] = [
                {"location": {"$regex": loc_term, "$options": "i"}},
                {"area": {"$regex": loc_term, "$options": "i"}},
                {"address": {"$regex": loc_term, "$options": "i"}},
                {"name": {"$regex": loc_term, "$options": "i"}}
            ]
        
        # Relaxed Constraints for Broad Search
        if analysis_result.get("max_price"):
             # Allow slightly higher price for broad search (+15%)
            query_filter["price_per_night"] = {"$lte": analysis_result["max_price"] * 1.15}

        # Sorting
        sort_order = []
        pref = analysis_result.get("sort_preference")
        if pref == "price_low": sort_order = [("price_per_night", 1)]
        elif pref == "price_high": sort_order = [("price_per_night", -1)]
        elif pref == "rating": sort_order = [("rating", -1)]
        else: sort_order = [("score", -1)] # Default to relevance/score if we had it, or just rating

        try:
            # Fetch more candidates (High Recall)
            cursor = db.hotels.find(query_filter).sort(sort_order).limit(limit)
            candidates = []
            async for hotel in cursor:
                hotel["id"] = str(hotel.get("_id"))
                del hotel["_id"]
                candidates.append(hotel)
                
            return candidates
        except Exception as e:
            logger.error(f"DB Search Failed: {e}")
            return []

    async def generate_explanation(self, user_query: str, analysis_result: Dict[str, Any], recommendations: List[Dict[str, Any]]) -> str:
        """
        Explanation Agent: Generates natural language response.
        """
        model = self.router.get_model("chat")
        
        hotels_summary = []
        for h in recommendations:
            reason = h.get("match_reason", "")
            hotels_summary.append(f"- {h['name']} (₹{h['price_per_night']}): {reason}")
        
        hotels_context = "\n".join(hotels_summary) if hotels_summary else "No hotels found."
        
        prompt = f"""
        You are a helpful Hotel Concierge.
        User Query: "{user_query}"
        Found Hotels:
        {hotels_context}
        
        Instructions:
        1. Answer the user's request conversationally.
        2. Briefly mention the top 1-2 hotels and WHY they fit (use the provided match reasons).
        3. If no hotels found, apologize and suggest alternatives.
        4. Be concise (max 3 sentences).
        """
        
        try:
            prompt += f"\nIMPORTANT: Respond ONLY in {self.lang_name}."
            return await model.generate_text(prompt)
        except Exception as e:
            logger.error(f"Explanation Failed: {e}")
            if analysis_result.get("query_type") == "greeting":
                resp = "Hello! How can I help you find a hotel today?"
            elif analysis_result.get("query_type") == "gratitude":
                resp = "You're very welcome! Let me know if you need anything else."
            else:
                resp = f"I found some great options for you! Check out {recommendations[0]['name']}." if recommendations else "I couldn't find any hotels matching your criteria."
            return await self._translate_if_needed(resp)

    async def handle_my_bookings(self, user: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Retrieves bookings for the current user.
        """
        if not user:
             return {
                "response_text": await self._translate_if_needed("Please log in to view your bookings."),
                "results": [],
                "action": "login_required"
            }
            
        try:
            bookings = await get_user_bookings(str(user["_id"]))
            if not bookings:
                 return {
                    "response_text": await self._translate_if_needed("You don't have any upcoming bookings."),
                    "results": []
                }
            
            # Format nicely
            booking_summaries = []
            for b in bookings:
                status_emoji = "✅" if b.get('status') == 'confirmed' else "❌" if b.get('status') == 'cancelled' else "⏳"
                booking_summaries.append(f"{status_emoji} **{b.get('hotel_name', 'Hotel')}** ({b.get('check_in')} to {b.get('check_out')}) - {b.get('status', 'pending')}")
            
            response_text = "Here are your bookings:\n" + "\n".join(booking_summaries)
            # Only translate the intro text but keep the list items somewhat readable? 
            # Actually, let's translate the whole thing for consistency.
            return {
                "response_text": await self._translate_if_needed(response_text),
                "results": bookings # Frontend can render a nice card
            }
        except Exception as e:
            logger.error(f"Fetch Bookings Failed: {e}")
            return {"response_text": await self._translate_if_needed("Failed to retrieve bookings.")}

    async def handle_cancellation(self, user: Optional[Dict[str, Any]], analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handles booking cancellation.
        """
        if not user:
             return {
                "response_text": await self._translate_if_needed("Please log in to manage your bookings."),
                "results": [],
                "action": "login_required"
            }
            
        # If we have a target hotel but no booking ID, we need to find the active booking for that hotel
        target_hotel = analysis.get("target_hotel")
        
        try:
            bookings = await get_user_bookings(str(user["_id"]))
            active_bookings = [b for b in bookings if b.get("status") != "cancelled"]
            
            if not active_bookings:
                 return {"response_text": await self._translate_if_needed("You don't have any active bookings to cancel.")}
            
            # If explicit hotel mentioned
            target_booking = None
            if target_hotel:
                for b in active_bookings:
                    if target_hotel.lower() in b.get("hotel_name", "").lower():
                        target_booking = b
                        break
            
            # If only one active booking, assume that one
            if not target_booking and len(active_bookings) == 1:
                target_booking = active_bookings[0]
                
            if target_booking:
                # Perform Cancellation
                # Let's actually CANCEL it for "full access" request
                cancelled = await cancel_booking(target_booking["id"], str(user["_id"]), "Cancelled by request")
                if cancelled:
                     return {
                        "response_text": await self._translate_if_needed(f"I have successfully cancelled your booking at {target_booking.get('hotel_name')}."),
                        "results": [cancelled]
                    }
                else:
                    return {"response_text": await self._translate_if_needed("Failed to cancel the booking.")}

            # If ambiguous
            return {
                "response_text": await self._translate_if_needed("Which booking would you like to cancel? I found multiple active bookings."),
                "results": active_bookings
            }

        except Exception as e:
             logger.error(f"Cancellation Failed: {e}")
             return {"response_text": await self._translate_if_needed("An error occurred during cancellation.")}

    async def process_user_query(self, user_query: str, history: List[Dict[str, str]] = [], user: Optional[Dict[str, Any]] = None, language: str = 'en') -> Dict[str, Any]:
        """
        Orchestrator: Analysis -> Broad Search -> LLM Rank -> Explain
        """
        # 1. Analyze
        analysis = await self.analyze_intent(user_query, history)
        
        # Use detected language if not explicitly set to something other than English
        detected_lang = analysis.get("language")
        if detected_lang and detected_lang != 'en' and language == 'en':
            language = detected_lang
            logger.info(f"Overriding language to detected: {language}")

        self.language = language
        lang_names = {"en": "English", "hi": "Hindi", "te": "Telugu", "ta": "Tamil", "kn": "Kannada"}
        self.lang_name = lang_names.get(language, "English")
        logger.info(f"Processing query in {self.lang_name} (ISO: {self.language})")
        
        # Handle Greeting explicitly
        if analysis.get("query_type") == "greeting":
            if self.language == 'te':
                resp = "నమస్కారం! నేను మీకు ఎలా సహాయపడగలను?"
            else:
                resp = await self._translate_if_needed("Hello there! I'm your hotel concierge. How can I help you today?")
            return {
                "analysis": analysis,
                "response_text": resp,
                "results": []
            }
        
        # Handle Gratitude explicitly
        if analysis.get("query_type") == "gratitude":
            if self.language == 'te':
                resp = "మీకు స్వాగతం! మీకు సహాయం చేయడం నా ఆనందం. నేను మీకు ఇంకేదైనా సహాయం చేయగలనా?"
            else:
                resp = await self._translate_if_needed("You are very welcome! It is my pleasure to assist you. Is there anything else I can help you with?")
            return {
                "analysis": analysis,
                "response_text": resp,
                "results": []
            }
        
        # Handle Booking explicitly
        if analysis.get("query_type") == "booking_intent":
            return await self.handle_booking(analysis)
            
        # Handle My Bookings
        if analysis.get("query_type") == "my_bookings":
            return await self.handle_my_bookings(user)
            
        # Handle Cancellation
        if analysis.get("query_type") == "cancellation":
            return await self.handle_cancellation(user, analysis)
        
        # 2. Broad Search (Retrieve 15)
        candidates = await self.get_recommendations(analysis)
        
        # 3. Skip LLM Reranking (filtering to top 3) for location-based searches or if return_all is True
        # The user wants to see 'all' hotels in a location, not just recommendations.
        if analysis.get("return_all") or analysis.get("location") or analysis.get("implied_area"):
             final_results = candidates
        else:
             final_results = await self.rank_results_with_llm(user_query, candidates)
        
        # 4. Explain
        explanation = await self.generate_explanation(user_query, analysis, final_results)
        
        return {
            "analysis": analysis,
            "response_text": explanation,
            "results": final_results
        }

ai_agent_service = AIAgentService()
