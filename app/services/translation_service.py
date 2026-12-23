from deep_translator import GoogleTranslator
from google import genai
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class TranslationService:
    """Handles text translation using Google Translate with Gemini fallback"""

    def __init__(self):
        self._gemini_client = None

    def _get_gemini_client(self):
        if self._gemini_client is None and settings.GEMINI_API_KEY:
            self._gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
        return self._gemini_client

    def _translate_with_gemini(self, text: str, target_lang: str) -> str:
        client = self._get_gemini_client()
        if not client:
            return text
        prompt = (
            f"Translate the following medical text accurately from English into {target_lang}. "
            f"Return only the translated text with no extra commentary.\n\n{text}"
        )
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
        )
        translated = (response.text or "").strip()
        return translated or text
    
    def translate_text(self, text: str, target_lang: str) -> str:
        """
        Translates text from English to the target language.
        Falls back to Gemini if Google Translate rate-limits or fails,
        and finally returns the original text if both fail.
        """
        if not text or not target_lang or target_lang.lower().strip() == 'english':
            return text
            
        # Comprehensive mapping to handle various ways users might type language names
        ISO_MAP = {
            'hindi': 'hi', 'marathi': 'mr', 'bengali': 'bn', 'tamil': 'ta', 
            'telugu': 'te', 'kannada': 'kn', 'gujarati': 'gu', 'punjabi': 'pa',
            'malayalam': 'ml', 'spanish': 'es', 'french': 'fr', 'german': 'de',
            'chinese': 'zh-CN', 'japanese': 'ja', 'korean': 'ko', 'russian': 'ru'
        }
        
        lang_lower = target_lang.lower().strip()
        target_code = ISO_MAP.get(lang_lower, lang_lower)

        try:
            logger.info(f"Translating text to '{target_lang}' (code: {target_code})...")
            translator = GoogleTranslator(source='en', target=target_code)
            translated = translator.translate(text)
            if translated:
                return translated
        except Exception as e:
            logger.warning(f"GoogleTranslator failed for '{target_lang}' ({target_code}): {str(e)}. Trying Gemini fallback...")

        try:
            return self._translate_with_gemini(text, target_lang)
        except Exception as e:
            logger.error(f"Gemini translation fallback failed for '{target_lang}': {str(e)}")
            return text

translation_service = TranslationService()
