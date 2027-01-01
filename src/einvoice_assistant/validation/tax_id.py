def is_valid_vkn(value: str) -> bool:
    if len(value) != 10 or not (value.isascii() and value.isdigit()):
        return False

    digits = [int(char) for char in value]
    total = 0

    for index, digit in enumerate(digits[:9]):
        shifted = (digit + 9 - index) % 10

        product = shifted * 2 ** (9 - index) % 9

        if shifted != 0 and product == 0:
            product = 9
        total += product

    return (10 - total % 10) % 10 == digits[9]


def is_valid_tckn(value: str) -> bool:
    if len(value) != 11 or not (value.isascii() and value.isdigit()):
        return False
    if value[0] == "0":
        return False

    digits = [int(char) for char in value]

    odd_sum = 0
    even_sum = 0

    for index, digit in enumerate(digits[:9]):
        if index % 2 == 0:
            odd_sum += digit
        else:
            even_sum += digit

    if (odd_sum * 7 - even_sum) % 10 != digits[9]:
        return False

    return sum(digits[:10]) % 10 == digits[10]


def is_valid_tax_id(value: str) -> bool:
    return is_valid_vkn(value) or is_valid_tckn(value)
