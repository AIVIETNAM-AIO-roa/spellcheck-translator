
    # spell = SpellChecker()

    # # find those words that may be misspelled
    # misspelled = spell.unknown(['something', 'is', 'hapenning', 'here'])

    # for word in misspelled:
    #     # Get the one `most likely` answer
    #     print(spell.correction(word))

    #     # Get a list of `likely` options
    #     print(spell.candidates(word))
from typing import List

from nltk.tokenize import WordPunctTokenizer
from nltk.tokenize.treebank import TreebankWordDetokenizer
from spellchecker import SpellChecker


class SpellCorrection:
    def __init__(self):
        self.spell = SpellChecker()

    def word_punct_tokenize(self, text: str = None):
        if text is None:
            return []
        return WordPunctTokenizer().tokenize(text)

    def fix_typos(self, tokens: List[str]):
        corrected_tokens = []
        for token in tokens:
            if token.isalpha() and len(token) > 1:
                corrected = self.spell.correction(token)
                corrected_tokens.append(corrected if corrected is not None else token)
            else:
                corrected_tokens.append(token)
        return corrected_tokens
    
    def detokenize(self, tokens):
        detoken = TreebankWordDetokenizer()
        return detoken.detokenize(tokens)


    def languages(self):
        return ["en", "english"]
