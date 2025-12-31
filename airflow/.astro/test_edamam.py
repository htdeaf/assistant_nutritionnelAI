import requests

url = "https://api.edamam.com/api/recipes/v2"
headers = {
    "Edamam-Account-User": "salmarehmi"  # remplace par ton userID Edamam
}
params = {
    "type": "public",
    "q": "vegan",
    "app_id": "92ffd57a",
    "app_key": "a94b2a4f03f34952b72e29633b52d449",
    "to": 5
}

response = requests.get(url, params=params, headers=headers)

if response.status_code == 200:
    data = response.json()
    print("Recettes récupérées :", len(data.get("hits", [])))
    for hit in data.get("hits", []):
        print("-", hit["recipe"]["label"])
else:
    print("Erreur HTTP :", response.status_code, response.text)
