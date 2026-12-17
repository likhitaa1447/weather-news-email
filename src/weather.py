
import json
import re
from groq import Groq


def extract_json(text):
    text = text.strip()

    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)

        if not match:
            raise ValueError("Invalid JSON response from Groq")

        return json.loads(match.group())


def fetch_weather(api_key, location, model="openai/gpt-oss-120b"):
    prompt = f"""
    Retrieve the latest available weather information for:

    Location: {location}

    Return ONLY valid JSON.

    Do not provide advice, recommendations, greetings,
    explanations or conversational sentences.

    Use this exact structure:

    {{
        "location": "{location}",
        "observed_at": "",
        "condition": "",
        "temperature_c": null,
        "feels_like_c": null,
        "humidity_percent": null,
        "wind_kmh": null,
        "precipitation_mm": null,
        "rain_probability_percent": null,
        "source": ""
    }}

    Rules:
    - Do not invent weather values.
    - Use null if information is unavailable.
    - Include units through the field names.
    - Use current verified weather information.
    """

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a factual weather data formatter."},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
        tool_choice="required",
        tools=[{"type": "browser_search"}],
    )
    content = response.choices[0].message.content

    weather = extract_json(content)

    if not weather.get("location") or not weather.get("condition"):
        raise ValueError("Incomplete weather response")

    return weather
