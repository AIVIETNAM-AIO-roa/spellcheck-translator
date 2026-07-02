# Import
from langdetect import detect
from deep_translator import GoogleTranslator
from langcodes import Language
class DetectLanguage():
    def detect_language(self, sentence):
        return detect(sentence)

    def __call__(self, lang):
        return Language.get(lang).display_name(language = 'en')
