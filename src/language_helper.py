def convert_to_iso639(language_code: str) -> str:
    # As there are not many exceptions, I have chosen to hardcode rather than a more robust solution for this example.
    match language_code:
        case "cn":
            return "zh"
        case "sh":
            return "hbs"
        case _:
            return language_code