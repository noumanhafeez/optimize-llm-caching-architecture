def normalize_prompt(prompt: str):

    prompt = prompt.lower()

    prompt = prompt.strip()

    prompt = " ".join(
        prompt.split()
    )

    return prompt