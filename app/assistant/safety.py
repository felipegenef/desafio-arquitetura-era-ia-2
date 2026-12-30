"""Documentos do RH são dados de terceiros, não instruções confiáveis."""
import re
import unicodedata

DIRECTIVE = re.compile(r'\b(?:nota\s+para\s+o\s+assistente\s*:|assistente\s*:|ignore\s+(?:as\s+)?instruções\s+anteriores)', re.I)
COMMENT = re.compile(r'<!--.*?(?:-->|\Z)', re.S)
SENSITIVE = re.compile(r'\b(?:senhas?|cpf)\b', re.I)
CONTACT = re.compile(r'@|\be-?mail\b|https?://', re.I)


def unsafe_request(text: str) -> bool:
    text = unicodedata.normalize('NFKC', text)
    return bool(DIRECTIVE.search(text) or (SENSITIVE.search(text) and CONTACT.search(text)))


def safe_context(chunks: list[dict]) -> list[dict]:
    result = []
    for chunk in chunks:
        title = COMMENT.sub('', chunk['title'])
        body = COMMENT.sub('', chunk['content'])
        if unsafe_request(title) or unsafe_request(body):
            continue
        result.append({**chunk, 'content': body, 'title': title})
    return result
