import json
import re
import urllib.parse
import urllib.request


_PT_CHARS = set("áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ")
_PT_WORDS = {
    "eu", "você", "voce", "não", "nao", "sim", "como", "onde", "quando",
    "porque", "por", "para", "com", "sem", "quero", "queria", "gostaria",
    "posso", "pode", "estou", "está", "esta", "tenho", "bom", "dia", "noite",
    "tarde", "obrigado", "obrigada", "olá", "ola", "oi", "tudo", "bem", "meu",
    "minha", "seu", "sua", "isso", "isto", "aqui", "ali", "fazer", "ir",
}

_INFORMAL_TO_FORMAL = [
    (r"\bI'm\b", "I am"),
    (r"\byou're\b", "you are"),
    (r"\bhe's\b", "he is"),
    (r"\bshe's\b", "she is"),
    (r"\bit's\b", "it is"),
    (r"\bwe're\b", "we are"),
    (r"\bthey're\b", "they are"),
    (r"\bcan't\b", "cannot"),
    (r"\bwon't\b", "will not"),
    (r"\bdon't\b", "do not"),
    (r"\bdoesn't\b", "does not"),
    (r"\bdidn't\b", "did not"),
    (r"\bwanna\b", "want to"),
    (r"\bgonna\b", "going to"),
    (r"\bgotta\b", "have to"),
    (r"\bhi\b", "hello"),
    (r"\bhey\b", "hello"),
    (r"\bthanks\b", "thank you"),
]

_FORMAL_TO_INFORMAL = [
    (r"\bI am\b", "I'm"),
    (r"\byou are\b", "you're"),
    (r"\bhe is\b", "he's"),
    (r"\bshe is\b", "she's"),
    (r"\bit is\b", "it's"),
    (r"\bwe are\b", "we're"),
    (r"\bthey are\b", "they're"),
    (r"\bcannot\b", "can't"),
    (r"\bwill not\b", "won't"),
    (r"\bdo not\b", "don't"),
    (r"\bdoes not\b", "doesn't"),
    (r"\bdid not\b", "didn't"),
    (r"\bwould like to\b", "want to"),
    (r"\bhello\b", "hey"),
    (r"\bthank you\b", "thanks"),
]


class TranslatorService:
    """Traduz frases de português para inglês e gera versões formal e informal."""

    def is_portuguese(self, text: str) -> bool:
        if any(ch in _PT_CHARS for ch in text):
            return True
        words = set(re.findall(r"[a-zA-ZÀ-ÿ]+", text.lower()))
        return len(words & _PT_WORDS) >= 1

    def translate_pt_to_en(self, text: str) -> str:
        query = urllib.parse.quote(text)
        url = (
            "https://translate.googleapis.com/translate_a/single"
            f"?client=gtx&sl=pt&tl=en&dt=t&q={query}"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return "".join(part[0] for part in data[0] if part[0]).strip()

    def to_formal_and_informal(self, en_text: str) -> tuple[str, str]:
        formal = en_text
        for pattern, repl in _INFORMAL_TO_FORMAL:
            formal = re.sub(pattern, repl, formal, flags=re.IGNORECASE)

        informal = en_text
        for pattern, repl in _FORMAL_TO_INFORMAL:
            informal = re.sub(pattern, repl, informal, flags=re.IGNORECASE)

        return formal, informal
