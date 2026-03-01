import requests
from datetime import date
import base64

def today_word():
    today = date.today().isoformat()
    uuid = "34ccc522-c264-4e51-b293-fd5bd60ef7aa"
    string_to_encode = f"{uuid}-{today}"
    encoded = base64.b64encode(string_to_encode.encode()).decode()
    url = f"https://sutom.nocle.fr/mots/{encoded}.txt"

    response = requests.get(url)

    if response.status_code == 200:
        return response.text.strip()
    else:
        raise Exception("Impossible de récupérer le mot.")
   if __name__ == "__main__":
    print("Mot du jour :", today_word())