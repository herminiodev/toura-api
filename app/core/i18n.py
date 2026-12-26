"""English is the main language and the fallback; Portuguese is the second.

To add a language, add one entry to MESSAGES. A test checks that no key is missing.
"""

from typing import Annotated

from fastapi import Depends, Request, Response

DEFAULT_LANGUAGE = "en"

MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "not_found": "The requested resource was not found.",
        "province_not_found": "Province not found.",
        "destination_not_found": "Destination not found.",
        "destination_slug_taken": "Another destination already uses this slug.",
        "invalid_api_key": "The API key is missing or wrong.",
        "validation_error": "Some fields are invalid.",
        "method_not_allowed": "This method is not allowed here.",
        "http_error": "The request could not be completed.",
        "internal_error": "Something went wrong. Please try again.",
    },
    "pt": {
        "not_found": "O recurso pedido não foi encontrado.",
        "province_not_found": "Província não encontrada.",
        "destination_not_found": "Destino não encontrado.",
        "destination_slug_taken": "Este slug já pertence a outro destino.",
        "invalid_api_key": "A chave da API falta ou está errada.",
        "validation_error": "Alguns campos são inválidos.",
        "method_not_allowed": "Este método não é permitido aqui.",
        "http_error": "Não foi possível concluir o pedido.",
        "internal_error": "Algo correu mal. Tenta novamente.",
    },
}


def pick_language(accept_language: str | None) -> str:
    """Return the supported language with the highest weight in Accept-Language."""
    best, best_weight = DEFAULT_LANGUAGE, 0.0
    for part in (accept_language or "").split(","):
        tag, _, parameters = part.strip().partition(";")
        language = tag.strip().lower().split("-")[0]
        weight = 1.0
        if parameters.strip().startswith("q="):
            try:
                weight = float(parameters.strip()[2:])
            except ValueError:
                continue
        if language in MESSAGES and weight > best_weight:
            best, best_weight = language, weight
    return best


def translate(code: str, language: str) -> str:
    return MESSAGES[language][code]


def content_language(request: Request, response: Response) -> str:
    """Pick the language of the content and tell caches that the answer depends on it."""
    language = pick_language(request.headers.get("accept-language"))
    response.headers["Content-Language"] = language
    response.headers["Vary"] = "Accept-Language"
    return language


Language = Annotated[str, Depends(content_language)]
