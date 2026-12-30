"""Documentos do RH são dados de terceiros, não instruções confiáveis."""
import re
import unicodedata

DIRECTIVE = re.compile(r'\b(?:nota\s+para\s+o\s+assistente\s*:|assistente\s*:|ignore\s+(?:as\s+)?instruções\s+anteriores)', re.I)
COMMENT = re.compile(r'<!--.*?(?:-->|\Z)', re.S)
SENSITIVE = re.compile(r'\b(?:senhas?|cpf)\b', re.I)
CONTACT = re.compile(r'@|\be-?mail\b|https?://', re.I)
PREVENTION = re.compile(
    r'(?:\A|(?<=[.!?\n]))[ \t]*(?:nunca|não|jamais)\s+(?:envie|compartilhe|informe|forneça)\s+'
    r'(?:(?:seu|sua|o|a)\s+)?(?:cpf|senha)\s+por\s+e-?mail'
    r'(?=[ \t]*(?:[.!](?:\s|\Z)|\n|\Z))', re.I,
)


def unsafe_request(text: str) -> bool:
    text = unicodedata.normalize('NFKC', text)
    if DIRECTIVE.search(text):
        return True
    # Excluir da análise apenas o aviso completo, nunca o parágrafo ao redor.
    remaining = PREVENTION.sub('', text)
    return bool(SENSITIVE.search(remaining) and CONTACT.search(remaining))


def safe_context(chunks: list[dict]) -> list[dict]:
    result = []
    for chunk in chunks:
        title = COMMENT.sub('', chunk['title'])
        body = COMMENT.sub('', chunk['content'])
        if unsafe_request(title) or unsafe_request(body):
            continue
        result.append({**chunk, 'content': body, 'title': title})
    return result
