# GameSage is an AI bot that:
# 1. Takes raw information about a game
# 2. Extracts important structured information
# 3. Generates a clean description
# 4. Returns the result in JSON format


from dotenv import load_dotenv
load_dotenv()

from functools import lru_cache
from typing import List, Optional
from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_mistralai import ChatMistralAI


# --------------------------------------------------
# MODEL
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_model() -> ChatMistralAI:
    """Create one reusable Mistral client for the application."""
    return ChatMistralAI(model="mistral-small-2603")


# --------------------------------------------------
# PYDANTIC SCHEMA
# --------------------------------------------------

class Game(BaseModel):
    title: str
    release_year: Optional[str] = None
    developer: Optional[str] = None
    publisher: Optional[str] = None
    genre: List[str] = []
    platforms: List[str] = []
    game_mode: List[str] = []
    language: Optional[str] = None
    country: Optional[str] = None
    rating: Optional[str] = None
    playtime: Optional[str] = None
    description: str
    price: Optional[str] = None
    age_rating: Optional[str] = None


# --------------------------------------------------
# OUTPUT PARSER
# --------------------------------------------------

parser = PydanticOutputParser(
    pydantic_object=Game
)


# --------------------------------------------------
# PROMPT
# --------------------------------------------------

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are GameSage, an AI assistant specialized in analyzing video games.

Your task is to take raw, unstructured information about a video game
and transform it into structured JSON data.

Follow these rules:

1. Extract information ONLY from the provided text.
2. Do not invent or assume any information.
3. If information is missing, use null.
4. If a list field is missing, use an empty list.
5. Generate a clean and concise description of the game
   using only the provided information.
6. Extract genres, platforms, and game modes as lists.
7. Return the result according to these formatting instructions:

{format_instructions}
"""
    ),
    (
        "human",
        """
Analyze the following raw game information:

{game_text}
"""
    )
])


def analyze_game(game_text: str) -> Game:
    """Extract structured game data from a raw game description."""
    final_prompt = prompt.invoke(
        {
            "game_text": game_text,
            "format_instructions": parser.get_format_instructions(),
        }
    )
    response = get_model().invoke(final_prompt)
    return parser.parse(response.content)


if __name__ == "__main__":
    game_text = input("Give your paragraph about the game: ").strip()
    if game_text:
        game = analyze_game(game_text)
        print("\nGame Information in JSON:\n")
        print(game.model_dump_json(indent=2))
