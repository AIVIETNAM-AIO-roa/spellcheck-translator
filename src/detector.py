# Import
from langdetect import detect
from deep_translator import GoogleTranslator

class DetectLanguage():

    def detect_language(self, sentence):
        return detect(sentence)

    def __call__(self, sentence):
        return self.detect_language(sentence)
