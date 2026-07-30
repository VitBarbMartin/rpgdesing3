"""Utilitários do chat e da rolagem de dados."""

import random
import re


def roll_dice_expression(expression: str):
    """Interpreta e rola expressões como 1d20, d20, 2d6+3 e 4d8-1."""

    match = re.fullmatch(r"(?:(\d+)\s*)?d\s*(\d+)(?:\s*([+-])\s*(\d+))?", expression.replace(" ", ""), re.IGNORECASE)
    if not match:
        return None

    quantity = int(match.group(1) or 1)
    sides = int(match.group(2))
    modifier_sign = match.group(3) or "+"
    modifier_value = int(match.group(4) or 0)
    modifier = modifier_value if modifier_sign == "+" else -modifier_value

    if quantity < 1 or quantity > 100:
        return None
    if sides < 2 or sides > 1000:
        return None

    results = [random.randint(1, sides) for _ in range(quantity)]
    total = sum(results) + modifier

    return {
        "quantity": quantity,
        "sides": sides,
        "modifier": modifier,
        "results": results,
        "total": total,
    }


def format_roll_result(roll_result: dict) -> str:
    """Formata o resultado da rolagem para exibição no chat."""

    message = f"Rolou {roll_result['quantity']}d{roll_result['sides']}"
    if roll_result["modifier"]:
        message += f"{roll_result['modifier']:+d}"
    message += f": {roll_result['results']} = {roll_result['total']}"
    return message


def initialize_character_kit(character) -> None:
    """
    Inicializa o kit de personagem se for nível 1.
    
    Args:
        character: Instância de Character
    """
    if character.level == 1 and not character.has_starting_kit:
        character.apply_starting_kit()
